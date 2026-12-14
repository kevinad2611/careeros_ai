import uuid
from datetime import UTC, date, datetime, timedelta
from decimal import Decimal
from types import SimpleNamespace
from unittest.mock import AsyncMock, MagicMock

import jwt
import pytest
from httpx import AsyncClient

from app.core.config import get_settings
from app.core.database import get_db
from app.main import app
from app.modules.auth.models import User
from app.modules.profile.models import Certification, Education, Experience, UserProfile


def _make_jwt(subject: str) -> str:
    settings = get_settings()
    payload = {
        "sub": subject,
        "email": "profile@careeros.ai",
        "exp": datetime.now(UTC) + timedelta(hours=1),
    }
    return jwt.encode(payload, settings.supabase_jwt_secret, algorithm=settings.jwt_algorithm)


@pytest.fixture(autouse=True)
def cleanup_overrides():
    yield
    app.dependency_overrides.clear()


async def test_profile_requires_authentication_401(client: AsyncClient) -> None:
    resp = await client.get("/api/v1/users/profile")
    assert resp.status_code == 401
    assert resp.json()["error"]["code"] == "UNAUTHORIZED"


async def test_fr006_get_full_profile_returns_all_sections(client: AsyncClient) -> None:
    user_id = uuid.uuid4()
    supabase_uid = uuid.uuid4()
    user = User(
        id=user_id,
        supabase_uid=supabase_uid,
        email="profile@careeros.ai",
        full_name="Nguyen Van A",
        user_class="engineer",
        is_active=True,
    )
    profile = UserProfile(
        id=uuid.uuid4(),
        user_id=user_id,
        title="Cloud Security Engineer",
        current_role="IT Support",
        target_role="Cloud Security Engineer",
        location="Ho Chi Minh City",
        bio="5 years in enterprise IT.",
        linkedin_url="https://linkedin.com/in/nguyenvana",
        github_url="https://github.com/nguyenvana",
        completeness_score=100,
    )
    exp = Experience(
        id=uuid.uuid4(),
        user_id=user_id,
        company="ABC Tech",
        position="IT Support",
        start_date=date(2022, 1, 1),
        end_date=None,
        is_current=True,
        description="Managed 300 endpoints.",
    )
    edu = Education(
        id=uuid.uuid4(),
        user_id=user_id,
        institution="HCMUT",
        degree="Bachelor",
        field_of_study="Computer Engineering",
        start_year=2017,
        end_year=2021,
    )
    cert = Certification(
        id=uuid.uuid4(),
        user_id=user_id,
        name="CompTIA Security+",
        issuer="CompTIA",
        issue_date=date(2024, 6, 1),
    )

    exp_res = MagicMock()
    exp_res.all.return_value = [exp]
    edu_res = MagicMock()
    edu_res.all.return_value = [edu]
    cert_res = MagicMock()
    cert_res.all.return_value = [cert]

    skill_exec_res = MagicMock()
    skill_exec_res.all.return_value = [
        SimpleNamespace(
            name="Linux",
            category="OS",
            proficiency="advanced",
            years_of_experience=Decimal("4.0"),
        )
    ]

    db = MagicMock()
    db.scalar = AsyncMock(side_effect=[user, profile])
    db.scalars = AsyncMock(side_effect=[exp_res, edu_res, cert_res])
    db.execute = AsyncMock(return_value=skill_exec_res)
    app.dependency_overrides[get_db] = lambda: db

    token = _make_jwt(str(supabase_uid))
    resp = await client.get(
        "/api/v1/users/profile",
        headers={"Authorization": f"Bearer {token}"},
    )

    assert resp.status_code == 200
    data = resp.json()["data"]
    assert data["full_name"] == "Nguyen Van A"
    assert data["title"] == "Cloud Security Engineer"
    assert len(data["experiences"]) == 1
    assert len(data["educations"]) == 1
    assert len(data["certifications"]) == 1
    assert data["skills"][0]["name"] == "Linux"
    assert data["completeness_score"] == 100


async def test_fr007_to_fr010_put_profile_dedupes_skills_and_computes_completeness(
    client: AsyncClient,
) -> None:
    user_id = uuid.uuid4()
    supabase_uid = uuid.uuid4()
    user = User(
        id=user_id,
        supabase_uid=supabase_uid,
        email="profile@careeros.ai",
        full_name="Old Name",
        user_class="it_support",
        is_active=True,
    )
    profile = UserProfile(id=uuid.uuid4(), user_id=user_id, completeness_score=10)

    db = MagicMock()
    # 1: user, 2: profile, 3: skill 'linux' -> None, 4: skill 'aws' -> None
    db.scalar = AsyncMock(side_effect=[user, profile, None, None])
    db.execute = AsyncMock(return_value=MagicMock())
    db.add = MagicMock()
    db.flush = AsyncMock()
    db.commit = AsyncMock()
    app.dependency_overrides[get_db] = lambda: db

    token = _make_jwt(str(supabase_uid))
    resp = await client.put(
        "/api/v1/users/profile",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "full_name": "Nguyen Van A",
            "title": "Cloud Engineer",
            "user_class": "engineer",
            "current_role": "IT Support",
            "target_role": "Cloud Security Engineer",
            "location": "HCMC",
            "bio": "Hands-on Linux & AWS engineer.",
            "linkedin_url": "https://linkedin.com/in/nguyenvana",
            "github_url": "https://github.com/nguyenvana",
            "experiences": [
                {
                    "company": "ABC Corp",
                    "position": "IT Support",
                    "start_date": "2022-01-01",
                    "end_date": "2024-06-01",
                    "is_current": False,
                    "description": "Maintained Linux servers.",
                }
            ],
            "educations": [
                {
                    "institution": "HCMUT",
                    "degree": "BSc",
                    "field_of_study": "CS",
                    "start_year": 2017,
                    "end_year": 2021,
                }
            ],
            "skills": [
                {"name": "Linux", "proficiency": "advanced", "years_of_experience": 4},
                {"name": "linux ", "proficiency": "expert", "years_of_experience": 5},
                {"name": "AWS", "proficiency": "intermediate", "years_of_experience": 2},
            ],
            "certifications": [
                {
                    "name": "CompTIA Security+",
                    "issuer": "CompTIA",
                    "issue_date": "2024-05-01",
                    "credential_url": "https://verify.comptia.org/123",
                }
            ],
        },
    )

    assert resp.status_code == 200
    data = resp.json()["data"]
    assert data["completeness_score"] == 100
    assert len(data["skills"]) == 2  # Deduplicated Linux/linux
    db.commit.assert_awaited_once()


async def test_fr007_put_profile_rejects_invalid_experience_date_range_422(
    client: AsyncClient,
) -> None:
    token = _make_jwt(str(uuid.uuid4()))
    resp = await client.put(
        "/api/v1/users/profile",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "full_name": "Nguyen Van A",
            "user_class": "engineer",
            "experiences": [
                {
                    "company": "ABC",
                    "position": "Engineer",
                    "start_date": "2024-06-01",
                    "end_date": "2023-01-01",
                    "is_current": False,
                }
            ],
        },
    )
    assert resp.status_code == 422
    assert resp.json()["error"]["code"] == "VALIDATION_ERROR"


def test_avatar_validation_crops_square_png_and_rejects_invalid_files() -> None:
    import io

    import pytest
    from PIL import Image

    from app.core.exceptions import AppException
    from app.modules.profile.avatar import MAX_AVATAR_BYTES, validate_and_process_avatar

    buf = io.BytesIO()
    Image.new("RGB", (800, 400), color=(37, 99, 235)).save(buf, format="JPEG")
    out_bytes, mime = validate_and_process_avatar(buf.getvalue())
    assert mime == "image/png"
    with Image.open(io.BytesIO(out_bytes)) as rendered:
        assert rendered.size == (512, 512)
        assert rendered.format == "PNG"

    with pytest.raises(AppException) as invalid_exc:
        validate_and_process_avatar(b"<svg><script>alert(1)</script></svg>")
    assert invalid_exc.value.status_code == 422
    assert invalid_exc.value.code == "INVALID_IMAGE_FILE"

    with pytest.raises(AppException) as big_exc:
        validate_and_process_avatar(b"x" * (MAX_AVATAR_BYTES + 1))
    assert big_exc.value.status_code == 413
    assert big_exc.value.code == "FILE_TOO_LARGE"


async def test_avatar_upload_and_delete_endpoints(client: AsyncClient) -> None:
    import io

    from PIL import Image

    from app.modules.profile.router import get_storage_client

    user_id = uuid.uuid4()
    supabase_uid = uuid.uuid4()
    user = User(
        id=user_id,
        supabase_uid=supabase_uid,
        email="avatar@careeros.ai",
        full_name="Avatar User",
        user_class="engineer",
        is_active=True,
    )
    profile = UserProfile(id=uuid.uuid4(), user_id=user_id, completeness_score=50)

    empty_scalars = MagicMock()
    empty_scalars.all.return_value = []
    empty_execute = MagicMock()
    empty_execute.all.return_value = []

    db = MagicMock()
    db.scalar = AsyncMock(side_effect=[user, profile, profile, user, profile, profile])
    db.scalars = AsyncMock(return_value=empty_scalars)
    db.execute = AsyncMock(return_value=empty_execute)
    db.add = MagicMock()
    db.flush = AsyncMock()
    db.commit = AsyncMock()

    mock_storage = MagicMock()
    mock_storage.upload_bytes.return_value = "https://cdn.careeros.ai/avatars/u1/a1.png"

    app.dependency_overrides[get_db] = lambda: db
    app.dependency_overrides[get_storage_client] = lambda: mock_storage

    buf = io.BytesIO()
    Image.new("RGB", (256, 256), color=(16, 185, 129)).save(buf, format="PNG")
    token = _make_jwt(str(supabase_uid))

    up_resp = await client.post(
        "/api/v1/users/profile/avatar",
        headers={"Authorization": f"Bearer {token}"},
        files={"file": ("avatar.png", buf.getvalue(), "image/png")},
    )
    assert up_resp.status_code == 200
    assert up_resp.json()["data"]["avatar_url"] == "https://cdn.careeros.ai/avatars/u1/a1.png"
    mock_storage.upload_bytes.assert_called_once()

    del_resp = await client.delete(
        "/api/v1/users/profile/avatar",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert del_resp.status_code == 200
    assert del_resp.json()["data"]["avatar_url"] is None
    mock_storage.delete_object.assert_called_once()


async def test_career_taxonomy_endpoint_and_hierarchy_validation(client: AsyncClient) -> None:
    from app.core.i18n import OutputLanguage
    from app.modules.profile.taxonomy import CAREER_TAXONOMY_TREE, format_taxonomy_path

    # Verify exact 4 groups -> 14 sectors -> 59 specializations
    assert len(CAREER_TAXONOMY_TREE) == 4
    sectors = [s for g in CAREER_TAXONOMY_TREE for s in g.sectors]
    specs = [sp for s in sectors for sp in s.specializations]
    assert len(sectors) == 14
    assert len(specs) == 59

    empty_scalars = MagicMock()
    empty_scalars.all.return_value = []
    mock_db = MagicMock()
    mock_db.scalars = AsyncMock(return_value=empty_scalars)
    app.dependency_overrides[get_db] = lambda: mock_db

    resp = await client.get("/api/v1/users/career-taxonomy")
    assert resp.status_code == 200
    assert len(resp.json()["data"]["groups"]) == 4

    path_vi = format_taxonomy_path(
        "tech-data", "it-software", "systems-administration", language=OutputLanguage.VI
    )
    path_en = format_taxonomy_path(
        "tech-data", "it-software", "systems-administration", language=OutputLanguage.EN
    )
    assert path_vi == (
        "Công nghệ & Dữ liệu / Công nghệ thông tin (IT) & Phần mềm / Quản trị hệ thống"
    )
    assert path_en == (
        "Technology & Data / Information Technology (IT) & Software / Systems Administration"
    )

    # Mismatched group vs sector must fail with HTTP 422
    token = _make_jwt(str(uuid.uuid4()))
    bad_resp = await client.put(
        "/api/v1/users/profile",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "full_name": "Nguyen Van A",
            "user_class": "engineer",
            "industry_group_code": "tech-data",
            "industry_sector_code": "sales-ecommerce",
        },
    )
    assert bad_resp.status_code == 422
    assert bad_resp.json()["error"]["code"] == "VALIDATION_ERROR"


def test_p810_completeness_score_preserves_15pct_initial_taxonomy_and_5_step_weights() -> None:
    from app.modules.profile.service import ProfileService

    # Newly registered user with full_name + industry_group_code -> 15% (never drops below initial)
    assert (
        ProfileService.calculate_completeness_score(
            full_name="New Member",
            title=None,
            current_role=None,
            target_role=None,
            bio=None,
            experiences_count=0,
            educations_count=0,
            skills_count=0,
            certifications_count=0,
            industry_group_code="tech-data",
        )
        == 15
    )

    # Step 1 complete is capped at 30% even when all 6 personal fields are filled
    assert (
        ProfileService.calculate_completeness_score(
            full_name="Full Step1",
            title="IT Manager",
            current_role="IT Specialist",
            target_role="IT Manager",
            bio="Experienced IT leader.",
            experiences_count=0,
            educations_count=0,
            skills_count=0,
            certifications_count=0,
            industry_group_code="tech-data",
        )
        == 30
    )

    # 30 + 25 + 15 + 0 (missing skills) + 10 = 80%
    assert (
        ProfileService.calculate_completeness_score(
            full_name="Hung",
            title="IT Specialist",
            current_role="IT Specialist",
            target_role="IT Manager",
            bio="Experienced IT leader.",
            experiences_count=1,
            educations_count=1,
            skills_count=0,
            certifications_count=4,
            industry_group_code="tech-data",
        )
        == 80
    )
