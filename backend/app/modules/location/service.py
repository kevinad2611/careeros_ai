"""Service layer for Vietnam 2-tier administrative divisions (34 provinces -> wards) & KCN."""

import asyncio
import math
import unicodedata
import uuid
from datetime import UTC, datetime
from decimal import Decimal
from typing import Any

from fastapi import status
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import AppException
from app.modules.admin.rbac import AdminContext, record_admin_audit
from app.modules.location.models import VnAdminProvince, VnAdminWard, VnIndustrialZone
from app.modules.location.seed_data import (
    VN_INDUSTRIAL_ZONES_SEED,
    VN_PROVINCES_34,
    VN_WARDS_SEED,
)


def _normalize_search(text: str) -> str:
    """Fold Vietnamese diacritics & case for effortless legacy/new administrative search."""
    decomposed = unicodedata.normalize("NFD", text.lower().strip())
    stripped = "".join(ch for ch in decomposed if unicodedata.category(ch) != "Mn")
    return stripped.replace("đ", "d")


def haversine_km(
    lat1: float | Decimal,
    lng1: float | Decimal,
    lat2: float | Decimal,
    lng2: float | Decimal,
) -> float:
    """Compute great-circle distance in km between two WGS84 coordinates."""
    r = 6371.0
    p1 = math.radians(float(lat1))
    p2 = math.radians(float(lat2))
    dp = math.radians(float(lat2) - float(lat1))
    dl = math.radians(float(lng2) - float(lng1))
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return round(2 * r * math.asin(min(1.0, math.sqrt(a))), 2)


class UpsertWardRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    code: str = Field(..., min_length=2, max_length=24)
    province_code: str = Field(..., min_length=2, max_length=16)
    name: str = Field(..., min_length=2, max_length=150)
    unit_type: str = Field(default="phuong", pattern=r"^(phuong|xa|dac_khu)$")
    legacy_names: list[str] = Field(default_factory=list)
    center_lat: Decimal | None = Field(default=None, ge=Decimal("-90"), le=Decimal("90"))
    center_lng: Decimal | None = Field(default=None, ge=Decimal("-180"), le=Decimal("180"))
    is_active: bool = True


class BulkImportWardsRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    items: list[UpsertWardRequest] = Field(..., min_length=1, max_length=4000)
    reason: str = Field(..., min_length=5, max_length=300)


class UpsertIndustrialZoneRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    code: str = Field(..., min_length=2, max_length=48)
    name: str = Field(..., min_length=2, max_length=180)
    province_code: str = Field(..., min_length=2, max_length=16)
    ward_code: str | None = Field(default=None, max_length=24)
    zone_type: str = Field(default="kcn", pattern=r"^(kcn|kcx|khu_cnc|cum_cn)$")
    center_lat: Decimal | None = Field(default=None, ge=Decimal("-90"), le=Decimal("90"))
    center_lng: Decimal | None = Field(default=None, ge=Decimal("-180"), le=Decimal("180"))
    is_active: bool = True


_SEED_LOCK = asyncio.Lock()


class LocationService:
    @staticmethod
    async def ensure_seeded(db: AsyncSession) -> None:
        """Idempotently & concurrency-safely seed 34 provinces, starter wards, and major KCN."""
        existing_provinces = await db.scalar(select(func.count(VnAdminProvince.code)))
        if existing_provinces and int(existing_provinces) >= 34:
            return

        async with _SEED_LOCK:
            existing_provinces = await db.scalar(select(func.count(VnAdminProvince.code)))
            if existing_provinces and int(existing_provinces) >= 34:
                return

            now = datetime.now(UTC)
            existing_p = set((await db.scalars(select(VnAdminProvince.code))).all())
            for item in VN_PROVINCES_34:
                if item["code"] not in existing_p:
                    db.add(VnAdminProvince(id=uuid.uuid4(), **item, created_at=now, updated_at=now))
            await db.flush()

            existing_w = set((await db.scalars(select(VnAdminWard.code))).all())
            for w in VN_WARDS_SEED:
                if w["code"] not in existing_w:
                    db.add(VnAdminWard(id=uuid.uuid4(), **w, created_at=now, updated_at=now))
            await db.flush()

            existing_iz = set((await db.scalars(select(VnIndustrialZone.code))).all())
            for iz in VN_INDUSTRIAL_ZONES_SEED:
                if iz["code"] not in existing_iz:
                    db.add(VnIndustrialZone(id=uuid.uuid4(), **iz, created_at=now, updated_at=now))
            await db.commit()

    @staticmethod
    async def list_provinces(
        db: AsyncSession,
        *,
        q: str | None = None,
    ) -> list[dict[str, Any]]:
        await LocationService.ensure_seeded(db)
        rows = list(
            (
                await db.scalars(
                    select(VnAdminProvince)
                    .where(VnAdminProvince.is_active.is_(True))
                    .order_by(VnAdminProvince.sort_order.asc(), VnAdminProvince.name.asc())
                )
            ).all()
        )
        needle = _normalize_search(q) if q else ""
        result: list[dict[str, Any]] = []
        for p in rows:
            if needle:
                haystack = " ".join([p.name, p.short_name, p.code, *(p.legacy_names or [])])
                if needle not in _normalize_search(haystack):
                    continue
            result.append(
                {
                    "code": p.code,
                    "name": p.name,
                    "short_name": p.short_name,
                    "unit_type": p.unit_type,
                    "region": p.region,
                    "legacy_names": list(p.legacy_names or []),
                    "center_lat": float(p.center_lat) if p.center_lat is not None else None,
                    "center_lng": float(p.center_lng) if p.center_lng is not None else None,
                }
            )
        return result

    @staticmethod
    async def list_wards(
        db: AsyncSession,
        *,
        province_code: str | None = None,
        q: str | None = None,
    ) -> list[dict[str, Any]]:
        await LocationService.ensure_seeded(db)
        stmt = select(VnAdminWard).where(VnAdminWard.is_active.is_(True))
        if province_code:
            stmt = stmt.where(VnAdminWard.province_code == province_code.strip())
        stmt = stmt.order_by(VnAdminWard.name.asc())
        rows = list((await db.scalars(stmt)).all())
        needle = _normalize_search(q) if q else ""
        result: list[dict[str, Any]] = []
        for w in rows:
            if needle:
                haystack = " ".join([w.name, w.code, *(w.legacy_names or [])])
                if needle not in _normalize_search(haystack):
                    continue
            result.append(
                {
                    "code": w.code,
                    "province_code": w.province_code,
                    "name": w.name,
                    "unit_type": w.unit_type,
                    "legacy_names": list(w.legacy_names or []),
                    "center_lat": float(w.center_lat) if w.center_lat is not None else None,
                    "center_lng": float(w.center_lng) if w.center_lng is not None else None,
                }
            )
        return result

    @staticmethod
    async def list_industrial_zones(
        db: AsyncSession,
        *,
        province_code: str | None = None,
        q: str | None = None,
    ) -> list[dict[str, Any]]:
        await LocationService.ensure_seeded(db)
        stmt = select(VnIndustrialZone).where(VnIndustrialZone.is_active.is_(True))
        if province_code:
            stmt = stmt.where(VnIndustrialZone.province_code == province_code.strip())
        stmt = stmt.order_by(VnIndustrialZone.name.asc())
        rows = list((await db.scalars(stmt)).all())
        needle = _normalize_search(q) if q else ""
        result: list[dict[str, Any]] = []
        for iz in rows:
            if needle and needle not in _normalize_search(f"{iz.name} {iz.code}"):
                continue
            result.append(
                {
                    "code": iz.code,
                    "name": iz.name,
                    "province_code": iz.province_code,
                    "ward_code": iz.ward_code,
                    "zone_type": iz.zone_type,
                    "center_lat": float(iz.center_lat) if iz.center_lat is not None else None,
                    "center_lng": float(iz.center_lng) if iz.center_lng is not None else None,
                }
            )
        return result

    @staticmethod
    async def format_address_summary(
        db: AsyncSession,
        *,
        province_code: str | None,
        ward_code: str | None,
        industrial_zone_code: str | None = None,
    ) -> str | None:
        """Build a clean display string (e.g. 'KCN Bàu Bàng · Xã Bàu Bàng, TP. Hồ Chí Minh')."""
        parts: list[str] = []
        if industrial_zone_code:
            iz = await db.scalar(
                select(VnIndustrialZone).where(VnIndustrialZone.code == industrial_zone_code)
            )
            if iz:
                parts.append(iz.name)
        if ward_code:
            ward = await db.scalar(select(VnAdminWard).where(VnAdminWard.code == ward_code))
            if ward:
                parts.append(ward.name)
        if province_code:
            prov = await db.scalar(
                select(VnAdminProvince).where(VnAdminProvince.code == province_code)
            )
            if prov:
                parts.append(prov.short_name)
        return ", ".join(parts)[:120] if parts else None

    @staticmethod
    async def get_admin_summary(db: AsyncSession) -> dict[str, Any]:
        await LocationService.ensure_seeded(db)
        provinces_count = int(await db.scalar(select(func.count(VnAdminProvince.code))) or 0)
        wards_count = int(await db.scalar(select(func.count(VnAdminWard.code))) or 0)
        zones_count = int(await db.scalar(select(func.count(VnIndustrialZone.code))) or 0)
        return {
            "provinces_count": provinces_count,
            "wards_count": wards_count,
            "industrial_zones_count": zones_count,
            "policy_effective_date": "2025-07-01",
            "resolution": (
                "Nghị quyết 202/2025/QH15 (Mô hình 2 cấp: 34 Tỉnh/Thành → Xã/Phường/Đặc khu)"
            ),
        }

    @staticmethod
    async def upsert_ward(
        db: AsyncSession,
        ctx: AdminContext,
        payload: UpsertWardRequest,
    ) -> dict[str, Any]:
        await LocationService.ensure_seeded(db)
        prov = await db.scalar(
            select(VnAdminProvince).where(VnAdminProvince.code == payload.province_code)
        )
        if prov is None:
            raise AppException(
                code="INVALID_PROVINCE_CODE",
                message=f"Province code '{payload.province_code}' does not exist.",
                status_code=status.HTTP_400_BAD_REQUEST,
            )
        now = datetime.now(UTC)
        existing = await db.scalar(
            select(VnAdminWard).where(VnAdminWard.code == payload.code.strip())
        )
        action = "locations.ward.updated" if existing else "locations.ward.created"
        if existing is None:
            existing = VnAdminWard(
                id=uuid.uuid4(),
                code=payload.code.strip(),
                province_code=payload.province_code.strip(),
                name=payload.name.strip(),
                unit_type=payload.unit_type,
                legacy_names=payload.legacy_names,
                center_lat=payload.center_lat,
                center_lng=payload.center_lng,
                is_active=payload.is_active,
                created_at=now,
                updated_at=now,
            )
            db.add(existing)
        else:
            existing.province_code = payload.province_code.strip()
            existing.name = payload.name.strip()
            existing.unit_type = payload.unit_type
            existing.legacy_names = payload.legacy_names
            existing.center_lat = payload.center_lat
            existing.center_lng = payload.center_lng
            existing.is_active = payload.is_active
            existing.updated_at = now

        await record_admin_audit(
            db,
            actor=ctx.user,
            actor_roles=sorted(ctx.roles),
            action=action,
            resource_type="vn_admin_ward",
            resource_id=existing.code,
            after={"province_code": existing.province_code, "name": existing.name},
            reason="Control Panel 2-tier ward master data update",
        )
        await db.commit()
        return {
            "code": existing.code,
            "province_code": existing.province_code,
            "name": existing.name,
            "unit_type": existing.unit_type,
            "legacy_names": list(existing.legacy_names or []),
        }

    @staticmethod
    async def upsert_industrial_zone(
        db: AsyncSession,
        ctx: AdminContext,
        payload: UpsertIndustrialZoneRequest,
    ) -> dict[str, Any]:
        await LocationService.ensure_seeded(db)
        prov = await db.scalar(
            select(VnAdminProvince).where(VnAdminProvince.code == payload.province_code)
        )
        if prov is None:
            raise AppException(
                code="INVALID_PROVINCE_CODE",
                message=f"Province code '{payload.province_code}' does not exist.",
                status_code=status.HTTP_400_BAD_REQUEST,
            )
        now = datetime.now(UTC)
        existing = await db.scalar(
            select(VnIndustrialZone).where(VnIndustrialZone.code == payload.code.strip())
        )
        action = "locations.kcn.updated" if existing else "locations.kcn.created"
        if existing is None:
            existing = VnIndustrialZone(
                id=uuid.uuid4(),
                code=payload.code.strip(),
                name=payload.name.strip(),
                province_code=payload.province_code.strip(),
                ward_code=payload.ward_code,
                zone_type=payload.zone_type,
                center_lat=payload.center_lat,
                center_lng=payload.center_lng,
                is_active=payload.is_active,
                created_at=now,
                updated_at=now,
            )
            db.add(existing)
        else:
            existing.name = payload.name.strip()
            existing.province_code = payload.province_code.strip()
            existing.ward_code = payload.ward_code
            existing.zone_type = payload.zone_type
            existing.center_lat = payload.center_lat
            existing.center_lng = payload.center_lng
            existing.is_active = payload.is_active
            existing.updated_at = now

        await record_admin_audit(
            db,
            actor=ctx.user,
            actor_roles=sorted(ctx.roles),
            action=action,
            resource_type="vn_industrial_zone",
            resource_id=existing.code,
            after={"province_code": existing.province_code, "name": existing.name},
            reason="Control Panel Industrial Zone master data update",
        )
        await db.commit()
        return {
            "code": existing.code,
            "name": existing.name,
            "province_code": existing.province_code,
            "ward_code": existing.ward_code,
            "zone_type": existing.zone_type,
        }

    @staticmethod
    async def bulk_import_wards(
        db: AsyncSession,
        ctx: AdminContext,
        payload: BulkImportWardsRequest,
    ) -> dict[str, Any]:
        await LocationService.ensure_seeded(db)
        valid_provinces = set((await db.scalars(select(VnAdminProvince.code))).all())
        now = datetime.now(UTC)
        inserted = 0
        updated = 0
        for item in payload.items:
            if item.province_code not in valid_provinces:
                continue
            row = await db.scalar(select(VnAdminWard).where(VnAdminWard.code == item.code.strip()))
            if row is None:
                db.add(
                    VnAdminWard(
                        id=uuid.uuid4(),
                        code=item.code.strip(),
                        province_code=item.province_code.strip(),
                        name=item.name.strip(),
                        unit_type=item.unit_type,
                        legacy_names=item.legacy_names,
                        center_lat=item.center_lat,
                        center_lng=item.center_lng,
                        is_active=item.is_active,
                        created_at=now,
                        updated_at=now,
                    )
                )
                inserted += 1
            else:
                row.province_code = item.province_code.strip()
                row.name = item.name.strip()
                row.unit_type = item.unit_type
                row.legacy_names = item.legacy_names
                row.center_lat = item.center_lat
                row.center_lng = item.center_lng
                row.is_active = item.is_active
                row.updated_at = now
                updated += 1

        await record_admin_audit(
            db,
            actor=ctx.user,
            actor_roles=sorted(ctx.roles),
            action="locations.wards.bulk_imported",
            resource_type="vn_admin_ward",
            resource_id="bulk",
            after={"inserted": inserted, "updated": updated},
            reason=payload.reason.strip(),
        )
        await db.commit()
        return {"inserted": inserted, "updated": updated}
