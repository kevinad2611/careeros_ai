"""Unit & Security tests for Phase 12 Stage 3: Employer KYC Gate & 3-Tier PII Disclosure."""

import uuid
from unittest.mock import AsyncMock, MagicMock

import pytest

from app.core.exceptions import AppException
from app.modules.auth.models import User
from app.modules.auth.schemas import UserClass, coerce_user_class
from app.modules.employer.billing_service import B2B_PLANS_SEED, EmployerBillingService
from app.modules.employer.gpkd_kyc import cross_match_gpkd, detect_gpkd_mime
from app.modules.employer.job_service import score_candidate_against_job
from app.modules.employer.models import (
    EmployerAccount,
    EmployerJobPosting,
    EmployerMember,
    EmployerWallet,
    InterviewInvitation,
)
from app.modules.employer.service import (
    EmployerService,
    UpdateInvitationOutcomeRequest,
    format_shift_info_vi,
    mask_candidate_name,
)
from app.modules.employer.tenant_rbac import (
    EMPLOYER_ROLE_PERMISSIONS,
    CreateEmployerTeamMemberRequest,
    EmployerAuthAndTeamService,
    EmployerContext,
    UpdateEmployerTeamMemberRequest,
    resolve_employer_context,
)


def test_mask_candidate_name_anonymizes_for_tier1_discovery() -> None:
    assert mask_candidate_name("Trần Mạnh Hùng") == "T. M. Hùng"
    assert mask_candidate_name("Nguyễn Văn A") == "N. V. A"
    assert mask_candidate_name("Hùng") == "Hùng"


async def test_unverified_employer_cannot_search_candidates() -> None:
    """Anti-scam KYC gate: pending/rejected employers must be blocked (403)."""
    owner = User(id=uuid.uuid4(), email="hr@factory.vn", full_name="HR", user_class="engineer")
    pending_emp = EmployerAccount(
        id=uuid.uuid4(),
        owner_user_id=owner.id,
        company_name="Công ty Chưa Duyệt",
        tax_code="0312345678",
        business_type="factory",
        contact_person="HR",
        contact_phone="0909000111",
        contact_email="hr@factory.vn",
        kyc_status="pending",
    )
    mock_db = MagicMock()
    mock_db.scalar = AsyncMock(return_value=pending_emp)

    with pytest.raises(AppException) as exc:
        await EmployerService.search_local_candidates(mock_db, owner)
    assert exc.value.code == "EMPLOYER_KYC_REQUIRED"
    assert exc.value.status_code == 403


async def test_pdpl_2026_rejection_immediately_revokes_contact_sharing() -> None:
    """When employer marks candidate as rejected, contact_shared must immediately flip to False."""
    owner = User(id=uuid.uuid4(), email="hr@factory.vn", full_name="HR", user_class="engineer")
    verified_emp = EmployerAccount(
        id=uuid.uuid4(),
        owner_user_id=owner.id,
        company_name="Công ty Đã Duyệt",
        tax_code="0312345678",
        business_type="factory",
        contact_person="HR",
        contact_phone="0909000111",
        contact_email="hr@factory.vn",
        kyc_status="verified",
    )
    inv = InterviewInvitation(
        id=uuid.uuid4(),
        employer_id=verified_emp.id,
        candidate_user_id=uuid.uuid4(),
        position_title="Công nhân đứng máy",
        salary_offer_text="10 - 12 triệu",
        interview_location="KCN Bàu Bàng",
        interview_time_text="09:00 Thứ Hai",
        status="accepted",
        contact_shared=True,
    )
    mock_db = MagicMock()
    mock_db.scalar = AsyncMock(side_effect=[verified_emp, inv])
    mock_db.commit = AsyncMock()

    res = await EmployerService.update_invitation_outcome(
        mock_db,
        owner,
        inv.id,
        UpdateInvitationOutcomeRequest(status="rejected"),
    )
    assert res["status"] == "rejected"
    assert res["contact_shared"] is False
    assert inv.contact_shared is False


def test_job_matching_engine_blocks_wrong_tier_and_scores_exact_match_high() -> None:
    """Matching engine must exclude wrong worker tier (strict) and score exact matches >= 90%."""
    job = EmployerJobPosting(
        id=uuid.uuid4(),
        employer_id=uuid.uuid4(),
        title="Công nhân vận hành máy & xe nâng",
        worker_tier="multi_skilled",
        position_level="Công nhân / Lao động trực tiếp",
        job_description="Vận hành dây chuyền và lái xe nâng trong kho KCN.",
        work_schedule_types=["day_shift", "overtime_ok"],
        statutory_benefits=["bhxh_bhyt_bhtn", "phep_nam_12_ngay"],
        extra_benefits=["bao_an_ca", "xe_dua_don"],
        salary_min_vnd=9_000_000,
        salary_max_vnd=13_000_000,
        salary_negotiable=False,
        required_skills=["van_hanh_may", "kho_van_boc_xep"],
        required_licenses=["xe_nang"],
        min_years_exp=1,
        max_distance_km=20,
        province_code="79",
        status="open",
    )

    # Wrong worker tier must be excluded when strict_tier=True
    wrong_tier = score_candidate_against_job(
        job=job,
        candidate_tier="formal_professional",
        candidate_shifts=["day_shift"],
        candidate_skills=["van_hanh_may"],
        candidate_licenses=["xe_nang"],
        candidate_years_exp=5,
        candidate_expected_salary=11_000_000,
        candidate_availability="immediate",
        distance_km=2.0,
        same_province=True,
        strict_tier=True,
    )
    assert wrong_tier is None

    # Out-of-radius candidate (> 20 km) must be excluded
    too_far = score_candidate_against_job(
        job=job,
        candidate_tier="multi_skilled",
        candidate_shifts=["day_shift"],
        candidate_skills=["van_hanh_may", "kho_van_boc_xep"],
        candidate_licenses=["xe_nang"],
        candidate_years_exp=3,
        candidate_expected_salary=11_000_000,
        candidate_availability="immediate",
        distance_km=42.5,
        same_province=True,
        strict_tier=True,
    )
    assert too_far is None

    # Exact match scores 100%
    exact = score_candidate_against_job(
        job=job,
        candidate_tier="multi_skilled",
        candidate_shifts=["day_shift", "overtime_ok"],
        candidate_skills=["van_hanh_may", "kho_van_boc_xep"],
        candidate_licenses=["xe_nang"],
        candidate_years_exp=3,
        candidate_expected_salary=11_000_000,
        candidate_availability="immediate",
        distance_km=3.2,
        same_province=True,
        strict_tier=True,
    )
    assert exact is not None
    assert exact["match_score"] == 100
    assert exact["missing_criteria"] == []


async def test_b2b_billing_enforces_402_when_credits_exhausted_and_deducts_atomically() -> None:
    """B2B plans cover all 7 billing models and strictly enforce 402 when 0 credits."""
    models = {p["billing_model"] for p in B2B_PLANS_SEED}
    assert models == {
        "per_post",
        "per_candidate_pack",
        "daily",
        "weekly",
        "monthly",
        "quarterly",
        "yearly",
    }

    emp_id = uuid.uuid4()
    empty_wallet = EmployerWallet(
        id=uuid.uuid4(),
        employer_id=emp_id,
        job_post_credits=0,
        candidate_credits=0,
    )
    mock_db = MagicMock()
    mock_db.scalar = AsyncMock(return_value=empty_wallet)

    with pytest.raises(AppException) as exc:
        await EmployerBillingService.require_and_consume_job_credit(mock_db, emp_id)
    assert exc.value.code == "EMPLOYER_CREDIT_REQUIRED"
    assert exc.value.status_code == 402

    # Funded wallet deducts exactly 1 credit
    funded_wallet = EmployerWallet(
        id=uuid.uuid4(),
        employer_id=emp_id,
        job_post_credits=3,
        candidate_credits=20,
    )
    mock_db.scalar = AsyncMock(return_value=funded_wallet)
    await EmployerBillingService.require_and_consume_job_credit(mock_db, emp_id)
    assert funded_wallet.job_post_credits == 2
    await EmployerBillingService.require_active_candidate_access(mock_db, emp_id, consume_one=True)
    assert funded_wallet.candidate_credits == 19


async def test_pure_candidate_is_blocked_from_employer_tenant_context() -> None:
    """Candidate accounts (no employer_members and no employer_accounts) must get 403."""
    candidate = User(
        id=uuid.uuid4(), email="worker@gmail.com", full_name="Lao Động", user_class="general_worker"
    )
    mock_db = MagicMock()
    mock_db.scalar = AsyncMock(side_effect=[None, None])

    with pytest.raises(AppException) as exc:
        await resolve_employer_context(mock_db, candidate)
    assert exc.value.code == "EMPLOYER_ACCESS_REQUIRED"
    assert exc.value.status_code == 403


async def test_cross_tenant_idor_and_privilege_escalation_guards() -> None:
    """Employer A cannot mutate Employer B's team; hr_admin cannot mint owner; no self-edit."""
    emp_a_id = uuid.uuid4()
    hr_user = User(id=uuid.uuid4(), email="hr@compA.vn", full_name="HR A", user_class="engineer")
    emp_a = EmployerAccount(
        id=emp_a_id,
        owner_user_id=uuid.uuid4(),
        company_name="Công ty A",
        tax_code="0311111111",
        business_type="factory",
        contact_person="HR A",
        contact_phone="0909111111",
        contact_email="hr@compA.vn",
        kyc_status="verified",
    )
    hr_member = EmployerMember(
        id=uuid.uuid4(),
        employer_id=emp_a_id,
        user_id=hr_user.id,
        role="hr_admin",
        is_active=True,
    )
    ctx_a = EmployerContext(
        user=hr_user,
        employer=emp_a,
        member=hr_member,
        role="hr_admin",
        permissions=EMPLOYER_ROLE_PERMISSIONS["hr_admin"],
    )

    mock_db = MagicMock()
    # 1. Privilege escalation: hr_admin trying to create an 'owner' -> 403
    with pytest.raises(AppException) as exc_priv:
        await EmployerAuthAndTeamService.create_team_member(
            mock_db,
            ctx_a,
            CreateEmployerTeamMemberRequest(
                email="fakeowner@compA.vn",
                password="Password123!",
                full_name="Fake Owner",
                role="owner",
            ),
        )
    assert exc_priv.value.code == "PRIVILEGE_ESCALATION_FORBIDDEN"
    assert exc_priv.value.status_code == 403

    # 2. Cross-tenant IDOR: member_id belongs to Employer B -> scoped query returns None -> 404
    mock_db.scalar = AsyncMock(return_value=None)
    with pytest.raises(AppException) as exc_idor:
        await EmployerAuthAndTeamService.update_team_member(
            mock_db,
            ctx_a,
            uuid.uuid4(),
            UpdateEmployerTeamMemberRequest(role="interviewer"),
        )
    assert exc_idor.value.code == "MEMBER_NOT_FOUND"
    assert exc_idor.value.status_code == 404

    # 3. Self-modification guard: cannot change own role or deactivate self -> 400
    mock_db.scalar = AsyncMock(return_value=hr_member)
    with pytest.raises(AppException) as exc_self:
        await EmployerAuthAndTeamService.update_team_member(
            mock_db,
            ctx_a,
            hr_member.id,
            UpdateEmployerTeamMemberRequest(is_active=False),
        )
    assert exc_self.value.code == "SELF_MODIFICATION_FORBIDDEN"
    assert exc_self.value.status_code == 400


def test_employer_hierarchical_rbac_permission_boundaries() -> None:
    """Verify strict least-privilege separation across the 5 company roles."""
    assert "team:manage" in EMPLOYER_ROLE_PERMISSIONS["owner"]
    assert "billing:manage" in EMPLOYER_ROLE_PERMISSIONS["owner"]

    assert "team:manage" in EMPLOYER_ROLE_PERMISSIONS["hr_admin"]
    assert "billing:manage" in EMPLOYER_ROLE_PERMISSIONS["hr_admin"]

    assert "jobs:write" in EMPLOYER_ROLE_PERMISSIONS["recruiter"]
    assert "invitations:send" in EMPLOYER_ROLE_PERMISSIONS["recruiter"]
    assert "billing:manage" not in EMPLOYER_ROLE_PERMISSIONS["recruiter"]
    assert "team:manage" not in EMPLOYER_ROLE_PERMISSIONS["recruiter"]
    assert "invitations:outcome" not in EMPLOYER_ROLE_PERMISSIONS["recruiter"]

    assert "invitations:outcome" in EMPLOYER_ROLE_PERMISSIONS["hiring_manager"]
    assert "jobs:write" not in EMPLOYER_ROLE_PERMISSIONS["hiring_manager"]

    assert "invitations:read" in EMPLOYER_ROLE_PERMISSIONS["interviewer"]
    assert "jobs:write" not in EMPLOYER_ROLE_PERMISSIONS["interviewer"]
    assert "invitations:send" not in EMPLOYER_ROLE_PERMISSIONS["interviewer"]
    assert "billing:manage" not in EMPLOYER_ROLE_PERMISSIONS["interviewer"]


def test_employer_user_class_coercion_prevents_login_500() -> None:
    """Employer accounts (both 'employer' and legacy 'manager') must coerce safely on login."""
    assert coerce_user_class("employer") == UserClass.EMPLOYER
    assert coerce_user_class("manager") == UserClass.EMPLOYER
    assert coerce_user_class("it_manager") == UserClass.IT_MANAGER
    assert coerce_user_class("unknown_legacy") == UserClass.ENGINEER


def test_format_shift_info_vi_translates_raw_codes_cleanly() -> None:
    """Raw English/snake_case shift codes must always render in standard Vietnamese."""
    assert (
        format_shift_info_vi("overtime_ok, rotating_shift, night_shift")
        == "Sẵn sàng tăng ca (OT), Xoay ca (Ca 1 / Ca 2 / Ca 3), Ca đêm"
    )
    assert format_shift_info_vi("office_hours") == "Giờ hành chính (8h–17h)"
    assert format_shift_info_vi("Giờ hành chính / Xoay ca") == "Giờ hành chính / Xoay ca"
    assert format_shift_info_vi(None) is None


def test_gpkd_ekyc_auto_verifies_when_core_fields_match_and_blocks_mismatch() -> None:
    """GPKD cross-match auto-verifies on exact MST + Company + Legal Rep; blocks any mismatch."""
    # 1. Exact match (case & diacritic tolerant) -> auto_verified = True
    ok = cross_match_gpkd(
        declared={
            "tax_code": "3702999888",
            "company_name": "Công ty TNHH MTV Công Nghệ A Phát",
            "legal_representative": "Trần Mạnh Hùng",
            "address": "Phường Bến Cát, TP. Hồ Chí Minh",
            "business_sector": "Sản xuất linh kiện điện tử",
        },
        extracted={
            "tax_code": "3702999888",
            "company_name": "CÔNG TY TNHH MTV CÔNG NGHỆ A PHÁT",
            "legal_representative": "TRAN MANH HUNG",
            "address": "KCN Mỹ Phước, Bến Cát, TP. Hồ Chí Minh",
            "business_sector": "Sản xuất linh kiện điện tử",
            "extraction_engine": "pypdf_text",
            "is_valid_gpkd_document": True,
        },
    )
    assert ok["auto_verified"] is True
    assert ok["mismatched_fields"] == []

    # 2. Tax code mismatch -> auto_verified = False with explicit mismatch list
    bad_mst = cross_match_gpkd(
        declared={
            "tax_code": "3702999888",
            "company_name": "Công ty TNHH MTV Công Nghệ A Phát",
            "legal_representative": "Trần Mạnh Hùng",
            "address": "Phường Bến Cát",
            "business_sector": "Sản xuất",
        },
        extracted={
            "tax_code": "0312345678",
            "company_name": "CÔNG TY TNHH MTV CÔNG NGHỆ A PHÁT",
            "legal_representative": "TRẦN MẠNH HÙNG",
            "extraction_engine": "gemini_vision",
            "is_valid_gpkd_document": True,
        },
    )
    assert bad_mst["auto_verified"] is False
    assert "Mã số thuế (MST)" in bad_mst["mismatched_fields"]

    # 3. Magic-byte validation rejects spoofed .pdf containing plain text
    with pytest.raises(AppException) as exc:
        detect_gpkd_mime("fake.pdf", b"not-a-real-pdf")
    assert exc.value.code == "UNSUPPORTED_GPKD_FORMAT"
