# P10.9 — ORGANIZATION FOUNDATION DESIGN SPECIFICATION (GROUP G)

**Dự án:** CareerOS AI  
**Giai đoạn:** Enterprise Phase 10 — Group G (Design Only)  
**Trạng thái:** Design Specification — **CHƯA TRIỂN KHAI PRODUCTION / CHƯA TẠO MIGRATION**  
**Ngôn ngữ:** Tiếng Việt (giữ định danh kỹ thuật tiếng Anh)  
**Kiến trúc nền tảng:** FastAPI Modular Monolith + Next.js 15 + PostgreSQL 16 + Supabase Auth

---

## 1. Mục tiêu & Phạm vi (Scope & Guardrails)

Tài liệu này thiết kế nền tảng đa tổ chức (**Multi-Organization Foundation**) chuẩn bị cho giai đoạn Enterprise (sau khi đạt Decision Gate 3/4: 5.000–10.000 Paying Users) mà **không phá vỡ** kiến trúc Personal Career Operating System và API `/api/v1` hiện hành.

### Quy tắc bất biến (Non-Negotiable Rules)
1. **Đa tổ chức (Multi-Org Membership):** Một tài khoản `users.id` có thể đồng thời là thành viên của nhiều tổ chức với vai trò khác nhau tại mỗi tổ chức.
2. **Phân quyền theo phạm vi tổ chức (`organization` scope):** Mọi quyền quản trị doanh nghiệp bắt buộc gắn `(organization_id, role_id)` — kế thừa trực tiếp trường `scope_type = 'organization'` và `scope_id` đã thiết kế sẵn trong `role_assignments` (migration `014`).
3. **Cách ly dữ liệu chéo tổ chức (Zero Cross-Tenant Leakage):** Mọi truy vấn dữ liệu thuộc tổ chức bắt buộc lọc theo `organization_id` từ ngữ cảnh xác thực đã kiểm tra tư cách thành viên, kết hợp chính sách deny-by-default và tùy chọn PostgreSQL Row-Level Security (RLS).
4. **Chủ quyền dữ liệu cá nhân (Candidate Data Sovereignty):**
   - Hồ sơ cá nhân (`user_profiles`), CV (`resumes`), Lộ trình sự nghiệp (`career_roadmaps`), Phỏng vấn AI (`interview_sessions`), và Dữ liệu lương (`salary_reports`) **thuộc quyền sở hữu tuyệt đối của cá nhân người dùng**, KHÔNG mặc nhiên thuộc về doanh nghiệp ngay cả khi người dùng tham gia một `Organization`.
   - Hệ thống **không tự động chia sẻ dữ liệu ứng viên** cho quản trị viên doanh nghiệp nếu không có hành động đồng ý tường minh (`opt-in consent`) theo từng phạm vi cụ thể và cho phép thu hồi (`revoke`) bất kỳ lúc nào.
5. **Ngoài phạm vi (Out of Scope trong Phase 10):**
   - **KHÔNG** tạo Alembic migration hoặc triển khai bảng/UI Production trong Phase 10.
   - **KHÔNG** xây dựng Job Marketplace, ATS tuyển dụng doanh nghiệp, hoặc Recruiter Portal.

---

## 2. Mô hình Dữ liệu & Sơ đồ Thực thể (ERD)

8 thực thể cốt lõi của nền tảng Organization:

1. `organizations` (`Organization`)
2. `organization_members` (`OrganizationMember`)
3. `organization_roles` (`OrganizationRole`)
4. `departments` (`Department`)
5. `teams` (`Team`)
6. `organization_invitations` (`OrganizationInvitation`)
7. `organization_settings` (`OrganizationSettings`)
8. `organization_audit_events` (`OrganizationAudit`)

```mermaid
erDiagram
    users ||--o{ organization_members : "belongs_to_many"
    organizations ||--o{ organization_members : "has_members"
    organizations ||--o{ organization_roles : "defines_roles"
    organization_roles ||--o{ organization_members : "assigned_as"
    organizations ||--o{ departments : "contains"
    departments ||--o{ teams : "groups"
    teams ||--o{ organization_members : "optional_primary_team"
    organizations ||--o{ organization_invitations : "issues"
    organization_roles ||--o{ organization_invitations : "grants_on_accept"
    organizations ||--|| organization_settings : "configured_by"
    organizations ||--o{ organization_audit_events : "records"
    users ||--o{ organization_audit_events : "acted_by"

    organizations {
        uuid id PK
        varchar slug UK
        varchar name
        varchar legal_name
        varchar tax_code
        varchar industry_code
        varchar status
        uuid owner_user_id FK
        timestamptz created_at
        timestamptz updated_at
        timestamptz deleted_at
    }

    organization_roles {
        uuid id PK
        uuid organization_id FK
        varchar code
        varchar name_vi
        varchar name_en
        jsonb permissions_json
        boolean is_system
        timestamptz created_at
        timestamptz updated_at
    }

    departments {
        uuid id PK
        uuid organization_id FK
        uuid parent_department_id FK
        varchar code
        varchar name
        uuid manager_member_id FK
        timestamptz created_at
        timestamptz updated_at
        timestamptz deleted_at
    }

    teams {
        uuid id PK
        uuid organization_id FK
        uuid department_id FK
        varchar code
        varchar name
        uuid lead_member_id FK
        timestamptz created_at
        timestamptz updated_at
        timestamptz deleted_at
    }

    organization_members {
        uuid id PK
        uuid organization_id FK
        uuid user_id FK
        uuid organization_role_id FK
        uuid department_id FK
        uuid team_id FK
        varchar status
        boolean share_career_summary_consent
        timestamptz joined_at
        timestamptz created_at
        timestamptz updated_at
        timestamptz deleted_at
    }

    organization_invitations {
        uuid id PK
        uuid organization_id FK
        varchar invitee_email
        uuid organization_role_id FK
        uuid department_id FK
        uuid team_id FK
        varchar token_hash UK
        varchar status
        uuid invited_by_user_id FK
        timestamptz expires_at
        timestamptz accepted_at
        timestamptz created_at
    }

    organization_settings {
        uuid id PK
        uuid organization_id FK
        varchar default_locale
        varchar timezone
        boolean sso_enforced
        boolean mfa_required_for_admins
        boolean allow_member_external_portfolio
        jsonb data_retention_policy_json
        timestamptz created_at
        timestamptz updated_at
    }

    organization_audit_events {
        uuid id PK
        uuid organization_id FK
        uuid actor_user_id FK
        varchar actor_role_code
        varchar action
        varchar resource_type
        varchar resource_id
        jsonb before_redacted
        jsonb after_redacted
        varchar ip_address
        timestamptz created_at
    }
```

---

## 3. Đặc tả Chi tiết 8 Bảng Cơ sở Dữ liệu (PostgreSQL 16)

Toàn bộ các bảng tuân thủ chuẩn mở rộng DB của CareerOS AI: `UUID PK`, timestamp `TIMESTAMPTZ` lưu **UTC**, hỗ trợ Soft Delete (`deleted_at`) cho các thực thể nghiệp vụ, và append-only cho bảng audit.

### 3.1. `organizations` (`Organization`)
- `id`: `UUID PRIMARY KEY`
- `slug`: `VARCHAR(80) UNIQUE NOT NULL` (lowercase `[a-z0-9-]`, dùng định danh URL nội bộ)
- `name`: `VARCHAR(160) NOT NULL`
- `legal_name`: `VARCHAR(255) NULL`
- `tax_code`: `VARCHAR(64) NULL`
- `industry_code`: `VARCHAR(64) NULL` (tham chiếu logic tới `career_taxonomy_nodes.code`)
- `status`: `VARCHAR(24) NOT NULL DEFAULT 'active'` (`trial | active | suspended | archived`)
- `owner_user_id`: `UUID NOT NULL REFERENCES users(id) ON DELETE RESTRICT`
- `created_at`, `updated_at`, `deleted_at`: `TIMESTAMPTZ`

### 3.2. `organization_roles` (`OrganizationRole`)
- `id`: `UUID PRIMARY KEY`
- `organization_id`: `UUID NOT NULL REFERENCES organizations(id) ON DELETE CASCADE`
- `code`: `VARCHAR(48) NOT NULL` — mặc định 4 system roles cho mỗi tổ chức:
  - `org_owner`: Toàn quyền cấu hình tổ chức, thanh toán B2B, chuyển quyền sở hữu.
  - `org_admin`: Quản lý phòng ban, nhóm, mời/gỡ thành viên, xem audit tổ chức.
  - `department_manager`: Xem báo cáo tổng hợp năng lực ẩn danh cấp phòng ban/nhóm (chỉ trên dữ liệu thành viên đã opt-in).
  - `org_member`: Thành viên thông thường, quản lý mức độ chia sẻ dữ liệu cá nhân của chính mình.
- `name_vi`, `name_en`: `VARCHAR(120) NOT NULL`
- `permissions_json`: `JSONB NOT NULL DEFAULT '[]'` (danh sách mã quyền `org.*:read|write`)
- `is_system`: `BOOLEAN NOT NULL DEFAULT false`
- Unique constraint: `UNIQUE (organization_id, code)`

### 3.3. `departments` (`Department`)
- `id`: `UUID PRIMARY KEY`
- `organization_id`: `UUID NOT NULL REFERENCES organizations(id) ON DELETE CASCADE`
- `parent_department_id`: `UUID NULL REFERENCES departments(id) ON DELETE SET NULL` (hỗ trợ cây phòng ban nhiều cấp, chặn vòng lặp ở tầng service)
- `code`: `VARCHAR(48) NOT NULL`
- `name`: `VARCHAR(160) NOT NULL`
- `manager_member_id`: `UUID NULL` (FK mềm tới `organization_members.id`)
- Unique constraint: `UNIQUE (organization_id, code)` (partial index `WHERE deleted_at IS NULL`)

### 3.4. `teams` (`Team`)
- `id`: `UUID PRIMARY KEY`
- `organization_id`: `UUID NOT NULL REFERENCES organizations(id) ON DELETE CASCADE`
- `department_id`: `UUID NOT NULL REFERENCES departments(id) ON DELETE RESTRICT`
- `code`: `VARCHAR(48) NOT NULL`
- `name`: `VARCHAR(160) NOT NULL`
- `lead_member_id`: `UUID NULL`
- Unique constraint: `UNIQUE (organization_id, code)` (partial index `WHERE deleted_at IS NULL`)
- Invariant: `department.organization_id == team.organization_id` (kiểm tra bắt buộc ở tầng DB/Service).

### 3.5. `organization_members` (`OrganizationMember`)
- `id`: `UUID PRIMARY KEY`
- `organization_id`: `UUID NOT NULL REFERENCES organizations(id) ON DELETE CASCADE`
- `user_id`: `UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE`
- `organization_role_id`: `UUID NOT NULL REFERENCES organization_roles(id) ON DELETE RESTRICT`
- `department_id`: `UUID NULL REFERENCES departments(id) ON DELETE SET NULL`
- `team_id`: `UUID NULL REFERENCES teams(id) ON DELETE SET NULL`
- `status`: `VARCHAR(24) NOT NULL DEFAULT 'active'` (`active | suspended | left`)
- `share_career_summary_consent`: `BOOLEAN NOT NULL DEFAULT false` (**mặc định `false`** — bảo vệ chủ quyền dữ liệu cá nhân)
- `joined_at`: `TIMESTAMPTZ NOT NULL`
- Unique constraint: `UNIQUE (organization_id, user_id)` (partial index `WHERE deleted_at IS NULL`)
- Index: `idx_org_members_user_org (user_id, organization_id)` phục vụ chuyển đổi ngữ cảnh tổ chức nhanh.

### 3.6. `organization_invitations` (`OrganizationInvitation`)
- `id`: `UUID PRIMARY KEY`
- `organization_id`: `UUID NOT NULL REFERENCES organizations(id) ON DELETE CASCADE`
- `invitee_email`: `VARCHAR(255) NOT NULL` (lưu lowercase chuẩn hóa)
- `organization_role_id`: `UUID NOT NULL REFERENCES organization_roles(id) ON DELETE RESTRICT`
- `department_id`: `UUID NULL REFERENCES departments(id) ON DELETE SET NULL`
- `team_id`: `UUID NULL REFERENCES teams(id) ON DELETE SET NULL`
- `token_hash`: `VARCHAR(128) UNIQUE NOT NULL` (chỉ lưu SHA-256 của token một lần, không lưu plaintext)
- `status`: `VARCHAR(24) NOT NULL DEFAULT 'pending'` (`pending | accepted | expired | revoked`)
- `invited_by_user_id`: `UUID NOT NULL REFERENCES users(id) ON DELETE RESTRICT`
- `expires_at`: `TIMESTAMPTZ NOT NULL` (mặc định +7 ngày)
- `accepted_at`: `TIMESTAMPTZ NULL`

### 3.7. `organization_settings` (`OrganizationSettings`)
- `id`: `UUID PRIMARY KEY`
- `organization_id`: `UUID UNIQUE NOT NULL REFERENCES organizations(id) ON DELETE CASCADE`
- `default_locale`: `VARCHAR(8) NOT NULL DEFAULT 'vi'` (`vi | en`)
- `timezone`: `VARCHAR(64) NOT NULL DEFAULT 'Asia/Ho_Chi_Minh'`
- `sso_enforced`: `BOOLEAN NOT NULL DEFAULT false`
- `mfa_required_for_admins`: `BOOLEAN NOT NULL DEFAULT true`
- `allow_member_external_portfolio`: `BOOLEAN NOT NULL DEFAULT true`
- `data_retention_policy_json`: `JSONB NOT NULL DEFAULT '{}'`

### 3.8. `organization_audit_events` (`OrganizationAudit`)
- **Append-only** (cấm `UPDATE`/`DELETE` ở tầng ứng dụng & role DB).
- `id`: `UUID PRIMARY KEY`
- `organization_id`: `UUID NOT NULL REFERENCES organizations(id) ON DELETE CASCADE`
- `actor_user_id`: `UUID NULL REFERENCES users(id) ON DELETE SET NULL`
- `actor_role_code`: `VARCHAR(48) NOT NULL`
- `action`: `VARCHAR(96) NOT NULL` (VD: `org.member.invited`, `org.member.role_changed`, `org.member.removed`, `org.settings.updated`, `org.consent.revoked`)
- `resource_type`, `resource_id`: `VARCHAR(64)`
- `before_redacted`, `after_redacted`: `JSONB NULL` (dùng lại `redact_sensitive_fields` của `admin/rbac.py`)
- `ip_address`: `VARCHAR(64) NULL`
- `created_at`: `TIMESTAMPTZ NOT NULL`
- Index: `idx_org_audit_org_created (organization_id, created_at DESC)`

---

## 4. Kiến trúc Phân quyền & Cách ly Đa tổ chức (Tenant Isolation)

### 4.1. Dependency chuỗi kiểm tra `require_org_permission(permission_code)`
Mọi endpoint thuộc `/api/v2/organizations/{org_id}/*` bắt buộc đi qua dependency 4 bước:
1. Xác thực JWT Supabase (`get_current_user`) → lấy `user.id`.
2. Kiểm tra `Organization` tồn tại (`deleted_at IS NULL` và `status == 'active'`).
3. Truy vấn `OrganizationMember` khớp `(organization_id = org_id, user_id = user.id, status = 'active', deleted_at IS NULL)`. Nếu không tồn tại → trả **`403 ORG_ACCESS_DENIED`** (không trả `404` để tránh dò tồn tại tổ chức khác).
4. Kiểm tra `permission_code` có trong `organization_role.permissions_json` hay không. Nếu hành động nhạy cảm (`org.roles:assign`, `org.settings:security`, `org.owner:transfer`) và `settings.mfa_required_for_admins == True` → yêu cầu **Step-Up MFA (`aal2`)** giống Control Panel Group A2.

### 4.2. Ranh giới Dữ liệu Cá nhân vs. Doanh nghiệp
| Tài nguyên | Chủ sở hữu mặc định | Org Admin xem được mặc định? | Cơ chế chia sẻ (nếu người dùng muốn) |
|---|---|---|---|
| `user_profiles`, `resumes`, `resume_analyses` | **Cá nhân (`user_id`)** | **KHÔNG** | Chỉ chia sẻ tóm tắt kỹ năng khi `share_career_summary_consent = true` |
| `career_roadmaps`, `interview_sessions`, `salary_reports` | **Cá nhân (`user_id`)** | **KHÔNG** | Tuyệt đối riêng tư; không xuất sang báo cáo doanh nghiệp |
| `departments`, `teams`, `organization_settings`, `organization_audit_events` | **Tổ chức (`organization_id`)** | **CÓ** (theo `org.*:read`) | Cách ly nghiêm ngặt theo `organization_id` |
| Thống kê năng lực tổng hợp phòng ban (tương lai) | **Tổ chức** | **Chỉ ẩn danh (k-anonymity ≥ 5)** | Chỉ tổng hợp từ thành viên đã bật `share_career_summary_consent = true` |

---

## 5. Dự thảo Hợp đồng API (`/api/v2/organizations`) — Design Draft

> Lưu ý: Chỉ triển khai sau khi đạt Gate 3/4 và có phê duyệt Product + Security. Không thay đổi `/api/v1`.

- `GET /api/v2/organizations/me` — Danh sách các tổ chức mà người dùng hiện tại đang là thành viên.
- `POST /api/v2/organizations` — Tạo tổ chức mới (người tạo mặc định nhận `org_owner` và sinh sẵn 4 system roles + `organization_settings`).
- `GET /api/v2/organizations/{org_id}` — Xem thông tin tổ chức (`org.profile:read`).
- `PATCH /api/v2/organizations/{org_id}/settings` — Cập nhật cấu hình tổ chức (`org.settings:write`, audit log bắt buộc).
- `GET /api/v2/organizations/{org_id}/departments` / `POST` / `PATCH` — Quản lý phòng ban (`org.structure:read|write`).
- `GET /api/v2/organizations/{org_id}/teams` / `POST` / `PATCH` — Quản lý nhóm (`org.structure:read|write`).
- `POST /api/v2/organizations/{org_id}/invitations` — Gửi lời mời qua email kèm token một lần (`org.members:invite`).
- `POST /api/v2/organizations/invitations/accept` — Chấp nhận lời mời (xác minh email người dùng khớp `invitee_email`, token chưa hết hạn, chuyển trạng thái `accepted` một lần duy nhất).
- `PATCH /api/v2/organizations/{org_id}/members/{member_id}/role` — Đổi vai trò thành viên (`org.roles:assign` + Step-Up MFA; cấm tự hạ quyền `org_owner` duy nhất).
- `PATCH /api/v2/organizations/{org_id}/members/me/privacy` — Thành viên tự bật/tắt `share_career_summary_consent` (ghi vào `organization_audit_events`).
- `GET /api/v2/organizations/{org_id}/audit-logs` — Xem nhật ký kiểm toán nội bộ tổ chức (`org.audit:read`).

---

## 6. Mô hình Đe dọa Bảo mật (Threat Model)

| Mã | Mối đe dọa | Biện pháp kiểm soát thiết kế |
|---|---|---|
| **ORG-T01** | Truy cập chéo tổ chức (IDOR bằng cách thay `org_id` hoặc `team_id` trên URL) | Mọi truy vấn lọc theo `(id, organization_id)` lấy từ `OrgContext` đã xác thực; trả `403` đồng nhất. |
| **ORG-T02** | Rò rỉ CV / dữ liệu lương cá nhân của nhân viên cho Org Admin | Bảng cá nhân không có FK sở hữu bởi `organization_id`; `share_career_summary_consent` mặc định `false`; chặn mọi endpoint Org đọc trực tiếp `resumes`/`salary_reports`. |
| **ORG-T03** | Tự nâng quyền từ `org_member` lên `org_admin`/`org_owner` | RBAC backend deny-by-default; kiểm tra `org.roles:assign` + Step-Up MFA `aal2`; không tin `role` từ request client. |
| **ORG-T04** | Chiếm đoạt lời mời (`OrganizationInvitation` replay / email mismatch) | Lưu `token_hash` (SHA-256), hết hạn sau 7 ngày, xác minh `authenticated_user.email == invitee_email`, khóa `FOR UPDATE` khi accept để chống dùng 2 lần. |
| **ORG-T05** | Mất kiểm soát tổ chức khi `org_owner` duy nhất rời đi | Bắt buộc còn ít nhất 1 `org_owner` active trước khi cho phép gỡ hoặc hạ quyền owner. |

---

## 7. Bộ 10 Kịch bản Kiểm thử Nghiệm thu (Cho giai đoạn Triển khai tương lai)

1. **Multi-Org Membership:** Một người dùng là `org_owner` tại Org A và `org_member` tại Org B; quyền của Org A không rò sang Org B.
2. **Cross-Tenant Isolation:** Admin của Org A gọi `GET /api/v2/organizations/{org_B}/members` hoặc `PATCH` một `team_id` thuộc Org B → bị từ chối `403`.
3. **Personal CV Sovereignty:** Thành viên tham gia Org A; Org Admin không thể xem CV, điểm ATS hay báo cáo lương cá nhân của thành viên đó.
4. **Opt-in & Revoke Consent:** Thành viên bật rồi tắt `share_career_summary_consent` → hệ thống ghi nhận vào `organization_audit_events` và dừng tổng hợp ngay lập tức.
5. **Invitation Single-Use & Expiry:** Token lời mời chỉ dùng được 1 lần; token hết hạn hoặc email không khớp bị từ chối `400/403`.
6. **Privilege Escalation Block:** `org_member` gọi API gán quyền `org_admin` cho chính mình → bị từ chối `403` và ghi audit.
7. **Last Owner Protection:** Không cho phép xóa/hạ quyền `org_owner` cuối cùng của tổ chức.
8. **Department/Team Cross-Org Integrity:** Tạo `Team` với `department_id` thuộc tổ chức khác → bị từ chối `400/403`.
9. **Step-Up MFA for Org Security Actions:** Gán vai trò hoặc đổi `sso_enforced` với token `aal1` → bị từ chối `403 MFA_STEP_UP_REQUIRED`.
10. **Append-Only Org Audit:** Mọi thao tác mời, đổi quyền, đổi settings đều phát sinh bản ghi `organization_audit_events` đã che trường nhạy cảm.

---

## 8. Điều kiện Mở khóa Triển khai (Implementation Gate)

Thiết kế này **chỉ được phép chuyển sang viết Alembic migration & code Production** khi đạt đủ 3 điều kiện:
1. Đạt **Decision Gate 3/4** về quy mô kinh doanh (5.000–10.000 Paying Users) theo `PRD_v2.md`.
2. Được **Product Owner**, **Principal Architect**, và **Security Engineer** ký duyệt bản thiết kế này.
3. Hoàn tất đánh giá pháp lý bảo vệ dữ liệu cá nhân (Nghị định 13/2023/NĐ-CP) cho cơ chế `share_career_summary_consent`.
