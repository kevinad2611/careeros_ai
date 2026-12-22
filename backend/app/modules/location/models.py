"""SQLAlchemy models for Vietnam 2-tier administrative units (202/2025/QH15) & KCN."""

from decimal import Decimal
from typing import Any

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    ForeignKey,
    Index,
    Numeric,
    SmallInteger,
    String,
    text,
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base, TimestampMixin, UUIDPrimaryKeyMixin


class VnAdminProvince(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """34 official Province/Municipality units of Vietnam (effective 01/07/2025)."""

    __tablename__ = "vn_admin_provinces"
    __table_args__ = (
        CheckConstraint(
            "unit_type IN ('thanh_pho_tw', 'tinh')",
            name="ck_vn_admin_provinces_unit_type",
        ),
        CheckConstraint(
            "region IN ('north', 'central', 'south')",
            name="ck_vn_admin_provinces_region",
        ),
        Index("idx_vn_admin_provinces_region_sort", "region", "sort_order"),
    )

    code: Mapped[str] = mapped_column(String(16), unique=True, nullable=False)
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    short_name: Mapped[str] = mapped_column(String(80), nullable=False)
    unit_type: Mapped[str] = mapped_column(String(24), nullable=False)
    region: Mapped[str] = mapped_column(String(16), nullable=False)
    legacy_names: Mapped[list[str]] = mapped_column(
        JSONB,
        nullable=False,
        default=list,
        server_default=text("'[]'::jsonb"),
    )
    center_lat: Mapped[Decimal | None] = mapped_column(Numeric(9, 6), nullable=True)
    center_lng: Mapped[Decimal | None] = mapped_column(Numeric(9, 6), nullable=True)
    is_active: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=True,
        server_default=text("true"),
    )
    sort_order: Mapped[int] = mapped_column(
        SmallInteger,
        nullable=False,
        default=0,
        server_default=text("0"),
    )


class VnAdminWard(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """Commune / Ward / Special Zone (Xã / Phường / Đặc khu) directly under Province (2-tier)."""

    __tablename__ = "vn_admin_wards"
    __table_args__ = (
        CheckConstraint(
            "unit_type IN ('phuong', 'xa', 'dac_khu')",
            name="ck_vn_admin_wards_unit_type",
        ),
        Index("idx_vn_admin_wards_province_active", "province_code", "is_active"),
    )

    code: Mapped[str] = mapped_column(String(24), unique=True, nullable=False)
    province_code: Mapped[str] = mapped_column(
        String(16),
        ForeignKey("vn_admin_provinces.code", ondelete="CASCADE"),
        nullable=False,
    )
    name: Mapped[str] = mapped_column(String(150), nullable=False)
    unit_type: Mapped[str] = mapped_column(String(16), nullable=False)
    legacy_names: Mapped[list[str]] = mapped_column(
        JSONB,
        nullable=False,
        default=list,
        server_default=text("'[]'::jsonb"),
    )
    center_lat: Mapped[Decimal | None] = mapped_column(Numeric(9, 6), nullable=True)
    center_lng: Mapped[Decimal | None] = mapped_column(Numeric(9, 6), nullable=True)
    is_active: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=True,
        server_default=text("true"),
    )


class VnIndustrialZone(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """Major Industrial Parks / Export Processing Zones / Hi-Tech Parks for local job matching."""

    __tablename__ = "vn_industrial_zones"
    __table_args__ = (
        CheckConstraint(
            "zone_type IN ('kcn', 'kcx', 'khu_cnc', 'cum_cn')",
            name="ck_vn_industrial_zones_type",
        ),
        Index("idx_vn_industrial_zones_province", "province_code", "is_active"),
    )

    code: Mapped[str] = mapped_column(String(48), unique=True, nullable=False)
    name: Mapped[str] = mapped_column(String(180), nullable=False)
    province_code: Mapped[str] = mapped_column(
        String(16),
        ForeignKey("vn_admin_provinces.code", ondelete="CASCADE"),
        nullable=False,
    )
    ward_code: Mapped[str | None] = mapped_column(
        String(24),
        ForeignKey("vn_admin_wards.code", ondelete="SET NULL"),
        nullable=True,
    )
    zone_type: Mapped[str] = mapped_column(
        String(16),
        nullable=False,
        default="kcn",
        server_default=text("'kcn'"),
    )
    metadata_json: Mapped[dict[str, Any]] = mapped_column(
        JSONB,
        nullable=False,
        default=dict,
        server_default=text("'{}'::jsonb"),
    )
    center_lat: Mapped[Decimal | None] = mapped_column(Numeric(9, 6), nullable=True)
    center_lng: Mapped[Decimal | None] = mapped_column(Numeric(9, 6), nullable=True)
    is_active: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=True,
        server_default=text("true"),
    )
