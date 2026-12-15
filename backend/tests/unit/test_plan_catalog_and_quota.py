import uuid
from datetime import UTC, datetime, timedelta
from unittest.mock import AsyncMock, MagicMock, patch

import jwt
import pytest
from httpx import AsyncClient

from app.core.config import get_settings
from app.core.database import get_db
from app.core.exceptions import AppException
from app.main import app
from app.modules.admin.rbac import AdminContext
from app.modules.auth.models import User
from app.modules.catalog.models import PlanVersion, QuotaReservation
from app.modules.catalog.quota_ledger import (
    commit_quota_reservation,
    release_quota_reservation,
    reserve_ai_quota_idempotent,
)
from app.modules.catalog.service import DEFAULT_PLAN_CATALOG
from app.modules.subscription.models import Subscription


def _make_jwt(supabase_uid: str) -> str:
    settings = get_settings()
    now = datetime.now(UTC)
    return jwt.encode(
        {
            "sub": supabase_uid,
            "email": "admin@careeros.ai",
            "aal": "aal2",
            "iat": int(now.timestamp()),
            "exp": now + timedelta(hours=1),
        },
        settings.supabase_jwt_secret,
        algorithm=settings.jwt_algorithm,
    )


def _make_user(email: str) -> tuple[User, uuid.UUID]:
    supa_uid = uuid.uuid4()
    return (
        User(
            id=uuid.uuid4(),
            supabase_uid=supa_uid,
            email=email,
            full_name="Admin User",
            user_class="engineer",
            is_active=True,
        ),
        supa_uid,
    )


def test_cp_default_plan_catalog_preserves_exact_approved_prices() -> None:
    prices = {str(p["plan_code"]): int(p["price_vnd"]) for p in DEFAULT_PLAN_CATALOG}  # type: ignore[call-overload]
    durations = {str(p["plan_code"]): p["duration_days"] for p in DEFAULT_PLAN_CATALOG}
    assert prices == {
        "free": 0,
        "job_hunt_pass": 49000,
        "monthly_premium": 99000,
        "professional": 299000,
    }
    assert durations == {
        "free": None,
        "job_hunt_pass": 14,
        "monthly_premium": 30,
        "professional": 30,
    }


@pytest.mark.asyncio
async def test_cp_t04_paid_plan_without_duration_rejected_422(client: AsyncClient) -> None:
    admin, supa_uid = _make_user("product@careeros.ai")
    mock_db = MagicMock()
    app.dependency_overrides[get_db] = lambda: mock_db

    ctx = AdminContext(
        user=admin,
        roles=frozenset({"product_admin"}),
        permissions=frozenset({"plans:write"}),
    )
    with (
        patch(
            "app.modules.admin.rbac.AuthService.get_user_by_supabase_uid",
            AsyncMock(return_value=admin),
        ),
        patch("app.modules.admin.rbac.resolve_admin_context", AsyncMock(return_value=ctx)),
    ):
        resp = await client.post(
            "/api/v1/admin/plans",
            headers={"Authorization": f"Bearer {_make_jwt(str(supa_uid))}"},
            json={
                "plan_code": "starter_test",
                "name_vi": "Gói thử nghiệm",
                "name_en": "Starter Test",
                "billing_type": "one_time",
                "price_vnd": 79000,
                "change_reason": "Missing duration_days should fail validation",
            },
        )
        assert resp.status_code == 422


@pytest.mark.asyncio
async def test_cp_t05_maker_cannot_self_approve_plan_and_second_reviewer_succeeds(
    client: AsyncClient,
) -> None:
    maker, maker_uid = _make_user("maker@careeros.ai")
    checker, checker_uid = _make_user("checker@careeros.ai")
    now = datetime.now(UTC)

    pv = PlanVersion(
        id=uuid.uuid4(),
        plan_code="monthly_premium",
        version_number=2,
        status="pending_approval",
        name_vi="Gói Premium Tháng",
        name_en="Monthly Premium",
        billing_type="one_time",
        price_vnd=99000,
        currency="VND",
        duration_days=30,
        created_by=maker.id,
        submitted_by=maker.id,
        created_at=now,
        updated_at=now,
    )

    mock_db = MagicMock()
    mock_db.scalar = AsyncMock(return_value=pv)
    ent_res = MagicMock()
    ent_res.all = MagicMock(return_value=[])
    mock_db.scalars = AsyncMock(return_value=ent_res)
    mock_db.execute = AsyncMock()
    mock_db.add = MagicMock()
    mock_db.commit = AsyncMock()
    app.dependency_overrides[get_db] = lambda: mock_db

    maker_ctx = AdminContext(
        user=maker,
        roles=frozenset({"product_admin"}),
        permissions=frozenset({"plans:approve", "plans:publish"}),
    )
    with (
        patch(
            "app.modules.admin.rbac.AuthService.get_user_by_supabase_uid",
            AsyncMock(return_value=maker),
        ),
        patch("app.modules.admin.rbac.resolve_admin_context", AsyncMock(return_value=maker_ctx)),
    ):
        r_self = await client.post(
            f"/api/v1/admin/plans/{pv.id}/approve",
            headers={"Authorization": f"Bearer {_make_jwt(str(maker_uid))}"},
            json={"reason": "Self approval attempt"},
        )
        assert r_self.status_code == 403
        assert r_self.json()["error"]["code"] == "SELF_APPROVAL_FORBIDDEN"

    checker_ctx = AdminContext(
        user=checker,
        roles=frozenset({"super_admin"}),
        permissions=frozenset({"plans:approve", "plans:publish"}),
    )
    with (
        patch(
            "app.modules.admin.rbac.AuthService.get_user_by_supabase_uid",
            AsyncMock(return_value=checker),
        ),
        patch("app.modules.admin.rbac.resolve_admin_context", AsyncMock(return_value=checker_ctx)),
    ):
        r_ok = await client.post(
            f"/api/v1/admin/plans/{pv.id}/approve",
            headers={"Authorization": f"Bearer {_make_jwt(str(checker_uid))}"},
            json={"reason": "Reviewed and approved by second reviewer"},
        )
        assert r_ok.status_code == 200
        assert r_ok.json()["data"]["approved_by"] == str(checker.id)

        r_pub = await client.post(
            f"/api/v1/admin/plans/{pv.id}/publish",
            headers={"Authorization": f"Bearer {_make_jwt(str(checker_uid))}"},
            json={"reason": "Publish approved v2"},
        )
        assert r_pub.status_code == 200
        assert r_pub.json()["data"]["status"] == "published"


@pytest.mark.asyncio
async def test_cp_t06_published_plan_version_is_immutable(client: AsyncClient) -> None:
    admin, supa_uid = _make_user("product@careeros.ai")
    now = datetime.now(UTC)
    published_pv = PlanVersion(
        id=uuid.uuid4(),
        plan_code="monthly_premium",
        version_number=1,
        status="published",
        name_vi="Gói Premium Tháng",
        name_en="Monthly Premium",
        billing_type="one_time",
        price_vnd=99000,
        currency="VND",
        duration_days=30,
        created_at=now,
        updated_at=now,
    )
    mock_db = MagicMock()
    mock_db.scalar = AsyncMock(return_value=published_pv)
    app.dependency_overrides[get_db] = lambda: mock_db

    ctx = AdminContext(
        user=admin,
        roles=frozenset({"product_admin"}),
        permissions=frozenset({"plans:write"}),
    )
    with (
        patch(
            "app.modules.admin.rbac.AuthService.get_user_by_supabase_uid",
            AsyncMock(return_value=admin),
        ),
        patch("app.modules.admin.rbac.resolve_admin_context", AsyncMock(return_value=ctx)),
    ):
        resp = await client.patch(
            f"/api/v1/admin/plans/{published_pv.id}",
            headers={"Authorization": f"Bearer {_make_jwt(str(supa_uid))}"},
            json={"price_vnd": 149000, "change_reason": "Attempting to mutate live price"},
        )
        assert resp.status_code == 409
        assert resp.json()["error"]["code"] == "PLAN_VERSION_IMMUTABLE"


@pytest.mark.asyncio
async def test_cp_t07_quota_reservation_idempotent_replay_and_limit_guard() -> None:
    user_id = uuid.uuid4()
    sub = Subscription(
        id=uuid.uuid4(),
        user_id=user_id,
        plan="free",
        billing_tier="free",
        status="active",
        ai_quota_limit=5,
        bonus_ai_credits=0,
    )
    existing_res = QuotaReservation(
        id=uuid.uuid4(),
        user_id=user_id,
        idempotency_key="req-retry-001",
        feature="resume_ats_analysis",
        billing_month="2026-12",
        units=1,
        status="reserved",
    )

    # 1. Replaying same idempotency_key does NOT deduct again
    db_replay = MagicMock()
    db_replay.scalar = AsyncMock(return_value=existing_res)
    db_replay.add = MagicMock()
    db_replay.flush = AsyncMock()

    with patch("app.modules.catalog.quota_ledger.get_settings") as mock_cfg:
        mock_cfg.return_value.is_ai_quota_bypassed = False
        mock_cfg.return_value.free_monthly_ai_quota = 5
        res, replayed = await reserve_ai_quota_idempotent(
            db_replay, user_id, feature="resume_ats_analysis", idempotency_key="req-retry-001"
        )
        assert replayed is True
        assert res is existing_res
        db_replay.add.assert_not_called()

        # 2. When 3 succeeded + 2 in-flight reserved = 5/5, 6th concurrent call fails with 402
        db_full = MagicMock()
        db_full.scalar = AsyncMock(side_effect=[None, sub, 3, 2])
        with pytest.raises(AppException) as exc:
            await reserve_ai_quota_idempotent(
                db_full, user_id, feature="resume_ats_analysis", idempotency_key="req-burst-6"
            )
        assert exc.value.status_code == 402
        assert exc.value.code == "AI_QUOTA_EXCEEDED"

        # 3. Release and commit state transitions
        await release_quota_reservation(db_replay, existing_res)
        assert existing_res.status == "released"
        existing_res.status = "reserved"
        await commit_quota_reservation(db_replay, existing_res)
        assert existing_res.status == "committed"
