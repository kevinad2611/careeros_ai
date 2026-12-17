# CAREEROS AI — BỘ TÀI LIỆU TỔNG HỢP CONTROL PANEL v1.2 (CẬP NHẬT SAU ENTERPRISE PHASE 10)

**Ngày hợp nhất:** 2026-12-15  
**Commit đồng bộ:** `cdbec33` (Enterprise Phase 10 — P10.1 đến P10.10)  
**Nguồn hợp nhất:** Toàn văn 6 tài liệu chuẩn `*CP_v1.2.md` trong thư mục `docs/`.

## Mục lục Hợp nhất
- PHẦN 1 — PRD_CP_v1.2.md (Product Requirements Document) (`docs/PRD_CP_v1.2.md`)
- PHẦN 2 — ARCHITECTURE_CP_v1.2.md (System & Technical Architecture) (`docs/ARCHITECTURE_CP_v1.2.md`)
- PHẦN 3 — UI_UX_SPEC_CP_v1.2.md (UI/UX & Design Specification) (`docs/UI_UX_SPEC_CP_v1.2.md`)
- PHẦN 4 — PLAN_CP_v1.2.md (Execution Plan & Progress) (`docs/PLAN_CP_v1.2.md`)
- PHẦN 5 — CAREER_TAXONOMY_CP_v1.2.md (Master Data Career Taxonomy) (`docs/CAREER_TAXONOMY_CP_v1.2.md`)
- PHẦN 6 — UAT_AND_DR_RUNBOOK_CP_v1.2.md (UAT, DR & Release Runbook) (`docs/UAT_AND_DR_RUNBOOK_CP_v1.2.md`)

---

# PHẦN 1 — PRD_CP_v1.2.md (Product Requirements Document)

# CareerOS AI — Product Requirements Document (PRD)

- **Phiên bản:** MVP 1.0 — Rev 1.1 (Đồng bộ thực tế sau Phase 7: Local Cloud-Dev & Song ngữ VI/EN; căn cứ [01_SRS_CareerOS_AI_v1.0.md](./01_SRS_CareerOS_AI_v1.0.md) & [05_STS_CareerOS_AI_v1.0.md](./05_STS_CareerOS_AI_v1.0.md))
- **Trạng thái:** Implemented & Verified (Phases 1–7)
- **Chủ sở hữu:** Product & Architecture Team — CareerOS AI
- **Luồng giá trị cốt lõi:** `Upload Resume -> Resume Analysis -> Career Roadmap -> Portfolio Generation -> Premium Subscription`

---

## 1. Tóm tắt bài toán & Tầm nhìn sản phẩm

### 1.1 Bối cảnh & Bài toán
Nhân sự ngành Công nghệ & Kỹ thuật (IT Support, OT Engineer, Data Analyst, Software/System Engineer, IT Manager) tại thị trường Việt Nam và khu vực thường gặp 4 rào cản lớn khi chuyển việc hoặc thăng tiến:
1. **CV thiếu tối ưu ATS:** Viết CV cảm tính, không đo được mức độ tương thích với hệ thống lọc hồ sơ (ATS) và thiếu điểm nhấn định lượng.
2. **Mù mờ lộ trình sự nghiệp:** Biết vị trí mục tiêu (Target Role) nhưng không xác định được khoảng trống kỹ năng (Skill Gap), chứng chỉ cần học và kế hoạch hành động cụ thể trong 12 tháng.
3. **Thiếu Portfolio chuyên nghiệp:** Mất nhiều thời gian xây dựng website cá nhân, xuất bản CV PDF đồng bộ và chia sẻ nhanh khi phỏng vấn/networking.
4. **Công cụ rời rạc:** Phải dùng nhiều công cụ tách biệt (chấm CV, hỏi chatbot chung chung, dựng web portfolio thủ công) mà không có dữ liệu hồ sơ xuyên suốt.

### 1.2 Tầm nhìn sản phẩm (MVP 1.0)
**CareerOS AI** là nền tảng SaaS phát triển sự nghiệp bằng AI theo vòng lặp khép kín hỗ trợ **song ngữ Tiếng Việt – Tiếng Anh (`VI | EN`)**: người dùng tải lên CV một lần, nhận phân tích ATS chuyên sâu trong dưới 10 giây theo ngôn ngữ tùy chọn (`vi` hoặc `en`), tự động hóa lộ trình phát triển 12 tháng kèm phân tích lỗ hổng kỹ năng, xuất bản ngay Portfolio chuyên nghiệp (Website Public URL + PDF A4 song ngữ + QR Code) và mở khóa không giới hạn lượt sử dụng AI với gói Premium 99.000 VNĐ/tháng.

---

## 2. Mục tiêu kinh doanh & KPI kỹ thuật

### 2.1 Mục tiêu kinh doanh (Business KPIs — Giai đoạn đạt PMF)
| Chỉ số | Mục tiêu MVP 1.0 | Ý nghĩa |
| :--- | :--- | :--- |
| Người dùng đăng ký (Registered Users) | **≥ 1.000 users** | Xác thực nhu cầu thị trường |
| Người dùng trả phí (Paid Subscribers) | **≥ 100 users** | Tỷ lệ chuyển đổi Free -> Paid ≥ 10% |
| Doanh thu định kỳ hàng tháng (MRR) | **≥ 10.000.000 VNĐ/tháng** | Căn cứ gói 99.000 VNĐ/tháng (≥ 101 user trả phí) |

### 2.2 KPI kỹ thuật bắt buộc (Technical SLAs — Căn cứ STS v1.0)
| Chỉ số | Ngưỡng đạt chuẩn | Cách xác minh |
| :--- | :--- | :--- |
| Availability | **≥ 99.0%** | Prometheus + Grafana uptime probe |
| API Response Time (CRUD / Non-AI) | **< 2 giây** (p95) | Load test & APM metrics |
| AI Response Time (Analyze / Roadmap / Portfolio) | **< 10 giây** (p95) | `ai_usage_logs.latency_ms` & E2E timing |
| Khả năng mở rộng người dùng | **≥ 10.000 users** | DB indexing & Stateless API |
| Chịu tải kiểm thử (Load Test) | **100 – 500 Concurrent Users** | k6 / Locust trong STS v1.0 |
| Error Rate dưới tải kiểm thử | **< 1.0%** | Báo cáo Load Test |

---

## 3. Nhóm người dùng mục tiêu (5 User Classes)

| # | User Class | Đặc trưng nghề nghiệp | Nhu cầu trọng tâm trên CareerOS AI |
| :--- | :--- | :--- | :--- |
| 1 | **IT Support** | Helpdesk, System Admin sơ cấp, vận hành hạ tầng nội bộ | Tối ưu CV thoát khỏi vai trò hỗ trợ thuần túy, vạch lộ trình 12 tháng lên System/Cloud/Security Engineer |
| 2 | **OT Engineer** | Kỹ sư tự động hóa, SCADA/PLC, mạng công nghiệp (OT/ICS) | Chuẩn hóa kinh nghiệm kỹ thuật hiện trường sang ngôn ngữ ATS, lộ trình chuyển dịch sang IIoT / OT Security |
| 3 | **Data Analyst** | Phân tích dữ liệu kinh doanh, SQL, BI, Python | Chấm điểm CV theo nhóm kỹ năng dữ liệu, phát hiện Skill Gap sang Senior DA/Analytics Engineer, xuất Portfolio Data Analyst |
| 4 | **Engineer** | Software, DevOps, Cloud, QA, Electrical/Mechanical Engineer | Nhấn mạnh tác động kỹ thuật trong CV, xác định chứng chỉ giá trị cao, dựng Portfolio Engineer kèm dự án thực tế |
| 5 | **IT Manager** | Team Lead, Tech Lead, Project/IT Manager | Chuyển dịch ngôn ngữ CV sang năng lực quản trị/ngân sách/chiến lược, xây Portfolio phong cách Manager kèm QR Code networking |

### 3.1 Chuẩn hóa Cây Ngành nghề 3 Cấp độ (Career Industry Taxonomy)
Để mở rộng phân loại ngành nghề chính xác mà vẫn giữ tương thích ngược 100% với 5 User Classes MVP cốt lõi, hồ sơ người dùng (`user_profiles`) hỗ trợ **Cây ngành nghề 3 cấp độ** gồm **4 Nhóm ngành lớn → 14 Ngành nghề → 59 Chuyên ngành cụ thể** (chi tiết tại [CAREER_TAXONOMY.md](./CAREER_TAXONOMY.md)):
1. **Công nghệ & Dữ liệu** (`tech-data`): 3 ngành (`it-software`, `ai-data-science`, `cybersecurity-fintech`) — 10 chuyên ngành.
2. **Kinh doanh, Marketing & Chuỗi cung ứng** (`business-marketing-supply-chain`): 4 ngành (`sales-ecommerce`, `marketing-digital-media`, `logistics-supply-chain`, `finance-banking-accounting-hr`) — 19 chuyên ngành.
3. **Kỹ thuật, Sản xuất & Xây dựng** (`engineering-manufacturing-construction`): 3 ngành (`mechanical-automotive-automation`, `architecture-construction-environment`, `agriculture-forestry-fisheries-biotech`) — 11 chuyên ngành.
4. **Sức khỏe, Giáo dục & Dịch vụ** (`health-education-services`): 4 ngành (`healthcare-pharmacy-wellness`, `education-training-languages`, `hospitality-tourism-culinary`, `law-admin-psychology-social`) — 19 chuyên ngành.

---

## 4. Sơ đồ luồng người dùng (User Flows — 4 Kịch bản UAT cốt lõi)

### 4.1 Luồng tổng quan vòng đời người dùng
```mermaid
flowchart LR
    A[Landing Page] --> B[Register & Verify Email]
    B --> C[Career Dashboard]
    C --> D[UAT-01: Upload & Analyze Resume]
    D --> E[Sync / Edit User Profile]
    E --> F[UAT-02: 12-Month Career Roadmap & Skill Gap]
    F --> G[UAT-03: Generate Portfolio Website/PDF/QR]
    D -. Hết 5 lượt Free .-> H[UAT-04: Upgrade Premium 99k VNPay/MoMo]
    F -. Hết 5 lượt Free .-> H
    G -. Hết 5 lượt Free .-> H
    H --> C
```

### 4.2 Chi tiết 4 kịch bản UAT cốt lõi

#### UAT-01: Resume Analysis (Phân tích CV bằng AI)
1. Người dùng đăng nhập thành công -> vào màn hình **AI Resume Analyzer**.
2. Chọn hoặc kéo thả file CV định dạng `.pdf` hoặc `.docx` (≤ 10 MB) -> Frontend gọi `POST /api/v1/resume/upload`.
3. Hệ thống lưu file lên Cloudflare R2 (hoặc `.local_storage/` khi `APP_ENV=development` chưa cấu hình R2), trích xuất nội dung văn bản và trả về `resume_id`.
4. Người dùng chọn ngôn ngữ đầu ra (`Tiếng Việt (VI)` hoặc `English (EN)`, mặc định theo ngôn ngữ giao diện), nhập `target_role` (tùy chọn) và nhấn **Phân tích CV bằng AI** -> Frontend gọi `POST /api/v1/resume/analyze`.
5. Backend kiểm tra AI Quota (Free còn lượt hoặc Premium), định tuyến qua AI Gateway (`GPT-5` -> fallback `Claude` -> fallback provider đã cấu hình key như `Gemini`).
6. Trong **< 10 giây**, UI hiển thị: **ATS Score (0–100)**, **Resume Summary**, **Extracted Skills**, **Strengths**, **Weaknesses**, và **Actionable Recommendations** đúng ngôn ngữ đã chọn.
7. Quota của user Free giảm 1 lượt (tự động làm mới trên Dashboard & Banner) và ghi log vào `ai_usage_logs`.

#### UAT-02: Career Roadmap & Skill Gap (Cố vấn lộ trình 12 tháng theo Cây ngành nghề 3 cấp độ)
1. Người dùng mở **AI Career Coach**, chọn hoặc giữ nguyên **Cây ngành nghề 3 cấp độ** (`Cấp 1 → Cấp 2 → Cấp 3` thuộc 4 Nhóm / 14 Ngành / 59 Chuyên ngành), xem **Gợi ý nhanh theo nhóm ngành** (hoặc tự nhập `Current Role` → `Target Role`), chọn ngôn ngữ đầu ra (`VI` | `EN`).
2. Người dùng nhấn **Tạo 12-Month Roadmap & Skill Gap** -> gọi `POST /api/v1/career/roadmap` và `POST /api/v1/career/skill-gap` kèm `language: "vi" | "en"` và 3 mã phân cấp ngành nghề tùy chọn (`industry_group_code`, `industry_sector_code`, `specialization_code`).
3. Backend kiểm tra AI Quota (tự bỏ qua chỉ khi `APP_ENV=development` và `AI_QUOTA_ENFORCED=false`), truy vấn benchmark theo Nhóm ngành/Qdrant (BGE-M3), định tuyến AI Gateway (`GPT-5` cho Roadmap, `Gemini` cho Skill Gap, kèm fallback đa tầng & retry `503/429` trong `GeminiProvider`).
4. Trong **< 10 giây**, UI hiển thị kèm badge phân cấp 3 cấp độ:
   - **12-Month Career Roadmap** chia theo 4 quý / 12 tháng với **≥ 12 hành động cụ thể** (hỗ trợ đánh dấu hoàn thành từng milestone qua `PATCH /api/v1/career/roadmap/{id}/milestones`).
   - **Skill Gap Analysis** đối chiếu kỹ năng hiện tại vs kỹ năng còn thiếu (mức ưu tiên High/Medium/Low).
   - **Certification Suggestions** danh sách chứng chỉ khuyến nghị đúng chuyên ngành kèm lý do & thời điểm thi.

#### UAT-03: Portfolio Generation (Tạo 2 phiên bản Portfolio VI & EN độc lập, 100% đơn ngữ)
1. Người dùng mở **AI Portfolio Generator**, chọn tab phiên bản **`🇻🇳 Portfolio Tiếng Việt (VI)`** hoặc **`🇬🇧 English Portfolio (EN)`** (`PortfolioVersionTabs` độc lập, không ghi đè nhau).
2. Chọn 1 trong **4 Templates**: `IT Professional`, `Data Analyst`, `Engineer`, hoặc `Manager`, nhập `slug` riêng cho phiên bản đó (hoặc để trống để hệ thống tự sinh `{ho-ten}-vi` / `{ho-ten}-en`).
3. Nhấn **Tạo/Cập nhật Portfolio bằng AI** -> gọi `POST /api/v1/portfolio/generate` kèm `language: "vi" | "en"`.
4. Backend gọi AI Gateway (`Claude`, kèm fallback tự động) để biên tập & dịch **100% mọi mục** (Hero, Địa điểm `localized_location`, About, Core Skills, Projects, **Kinh nghiệm `experiences`**, **Học vấn `educations`**, **Chứng chỉ `certifications`**, CTA) theo đúng 1 ngôn ngữ duy nhất (**Zero Mixed-Language**), lưu độc lập theo `(user_id, language)` trong bảng `portfolios`, sinh file **PDF Portfolio A4 đơn ngữ** (`fpdf2` + font Unicode TTF + ảnh đại diện) & ảnh **QR Code** riêng lên Cloudflare R2 (hoặc local asset ở dev).
5. Người dùng nhận được riêng cho từng phiên bản VI & EN:
   - **Public Website URL** (`portfolio_url`: `/p/{slug}`) truy cập ẩn danh `< 2s`, khóa cứng theo ngôn ngữ của bản đó; khi xuất bản đủ cả 2 bản VI và EN sẽ hiển thị liên kết chuyển trang thật (`/p/{slug-vi}` ↔ `/p/{slug-en}`) thông qua `alternate_slugs`.
   - Nút tải xuống **PDF Portfolio** (`pdf_url`) và ảnh **QR Code** (`qr_url`) riêng cho từng ngôn ngữ.

#### UAT-04: Subscription Upgrade (Nâng cấp gói Premium 99.000 VNĐ/tháng)
1. Người dùng Free đã dùng hết 5 lượt AI/tháng (hoặc chủ động bấm nút **Nâng cấp Premium**).
2. Tại màn hình Subscription, người dùng xem so sánh gói Free (5 AI req/tháng) vs Premium (99.000 VNĐ/tháng, không giới hạn), chọn cổng thanh toán **VNPay** hoặc **MoMo**.
3. Nhấn **Thanh toán ngay** -> gọi `POST /api/v1/subscription/checkout`, nhận `checkout_url` và chuyển hướng sang cổng thanh toán sandbox/production.
4. Người dùng hoàn tất thanh toán -> Cổng thanh toán gửi IPN/Webhook về Backend (xác thực chữ ký HMAC, ghi `payments`, cập nhật `subscriptions.plan = 'premium'`, `status = 'active'`, ghi `audit_logs`).
5. Người dùng quay lại CareerOS AI -> gọi `GET /api/v1/subscription/status` hiển thị trạng thái **Premium Active**, AI Quota chuyển sang **Unlimited**, có thể gọi AI Resume/Roadmap/Portfolio tiếp ngay lập tức.

---

## 5. Đặc tả 6 phân hệ MVP & Yêu cầu chức năng (SF-01 đến SF-06 | FR-001 đến FR-025)

### SF-01: Authentication (FR-001 – FR-005)
**User Story:** Là người dùng mới hoặc đã có tài khoản, tôi muốn đăng ký, xác thực email, đăng nhập an toàn, duy trì phiên đăng nhập và khôi phục mật khẩu để bảo vệ dữ liệu sự nghiệp cá nhân.

| Mã FR | Chức năng | Endpoint liên kết |
| :--- | :--- | :--- |
| **FR-001** | Đăng ký tài khoản bằng Email & Mật khẩu (Supabase Auth) | `POST /api/v1/auth/register` |
| **FR-002** | Xác thực Email (Email Verification) kích hoạt tài khoản | `POST /api/v1/auth/verify-email` |
| **FR-003** | Đăng nhập trả về JWT Access Token & Refresh Token | `POST /api/v1/auth/login` |
| **FR-004** | Làm mới phiên (Refresh Token) & Đăng xuất thu hồi phiên | `POST /api/v1/auth/refresh`, `POST /api/v1/auth/logout` |
| **FR-005** | Khôi phục mật khẩu qua email (Forgot / Reset Password) | `POST /api/v1/auth/forgot-password`, `POST /api/v1/auth/reset-password` |

**Acceptance Criteria (Tiêu chí nghiệm thu):**
- [x] **FR-001:** Đăng ký thành công với email hợp lệ, mật khẩu mạnh (≥ 8 ký tự, gồm chữ hoa, chữ thường, số) và **Nhóm ngành nghề 3 cấp độ** (`industry_group_code`, `industry_sector_code`, `specialization_code` theo `CAREER_TAXONOMY.md`, tự suy diễn `user_class` tương thích ngược); mã phân cấp không hợp lệ trả về HTTP `422`, email trùng trả về HTTP `409 Conflict`; tự động khởi tạo bản ghi `users`, `user_profiles` (kèm nhánh ngành nghề đã chọn) và `subscriptions` gói `free`.
- [x] **FR-002:** Gửi email xác thực sau đăng ký; màn hình `/verify-email` hiển thị email & badge ngành nghề vừa đăng ký, tài khoản chưa xác thực nhận thông báo rõ ràng và có nút gửi lại email xác thực.
- [x] **FR-003:** Đăng nhập đúng thông tin trả về `access_token`, `refresh_token`, thông tin user (gồm `industry_group_code`, `industry_sector_code`, `specialization_code` và `user_class`) trong `< 2s`; hỗ trợ xác thực JWT **ES256 JWKS** (Supabase Cloud) và fallback HS256; sai mật khẩu trả về HTTP `401 Unauthorized` không lộ email có tồn tại hay không; bật rate limiting chống brute-force.
- [x] **FR-004:** Refresh Token hợp lệ cấp mới Access Token thành công; gọi `/auth/logout` thu hồi session, Access/Refresh Token cũ không còn dùng được.
- [x] **FR-005:** Gửi link đặt lại mật khẩu có thời hạn (TTL ≤ 1 giờ); đặt lại mật khẩu thành công cho phép đăng nhập bằng mật khẩu mới ngay lập tức.

---

### SF-02: User Profile (FR-006 – FR-010)
**User Story:** Là chuyên gia IT/Engineering, tôi muốn quản lý đầy đủ hồ sơ cá nhân (thông tin cơ bản, kinh nghiệm, học vấn, kỹ năng, chứng chỉ) làm nguồn dữ liệu chuẩn cho Career Coach và Portfolio Generator.

| Mã FR | Chức năng | Endpoint liên kết |
| :--- | :--- | :--- |
| **FR-006** | Xem và cập nhật thông tin cá nhân (Họ tên, **Ảnh đại diện Avatar**, **Cây ngành nghề 3 cấp độ**, Title, User Class, Current Role, Target Role, Bio, Location, LinkedIn/GitHub) | `GET/PUT /api/v1/users/profile`, `POST/DELETE /api/v1/users/profile/avatar`, `GET /api/v1/users/career-taxonomy` |
| **FR-007** | Thêm, sửa, xóa Kinh nghiệm làm việc (`experiences`) | `PUT /api/v1/users/profile` |
| **FR-008** | Thêm, sửa, xóa Học vấn (`educations`) | `PUT /api/v1/users/profile` |
| **FR-009** | Quản lý Kỹ năng & mức độ thành thạo (`skills`, `user_skills`) | `PUT /api/v1/users/profile` |
| **FR-010** | Thêm, sửa, xóa Chứng chỉ chuyên môn (`certifications`) | `PUT /api/v1/users/profile` |

**Acceptance Criteria (Tiêu chí nghiệm thu):**
- [x] **FR-006:** `GET /api/v1/users/profile` trả về toàn bộ cấu trúc hồ sơ (personal info gồm `avatar_url`, phân cấp 3 cấp độ `industry_group_code / industry_sector_code / specialization_code` + 4 mảng con) trong `< 2s`; `GET /api/v1/users/career-taxonomy` trả về cây 3 cấp chuẩn (`4 nhóm → 14 ngành → 59 chuyên ngành`, song ngữ VI/EN) kèm kiểm tra tính hợp lệ phân cấp (sai nhánh trả `422`); `POST/DELETE /api/v1/users/profile/avatar` hỗ trợ tải/xóa ảnh đại diện (JPG/PNG/WebP ≤ 5 MB, tự cắt vuông `512×512` và xóa EXIF/GPS) hiển thị đồng bộ trên App Shell, Dashboard, CV Analyzer, Portfolio & PDF A4.
- [x] **FR-007:** Lưu danh sách kinh nghiệm làm việc (công ty, vị trí `position`, từ ngày, đến ngày/hiện tại, mô tả thành tựu); validate `end_date >= start_date`.
- [x] **FR-008:** Lưu danh sách học vấn (trường, chuyên ngành, bằng cấp, năm bắt đầu/tốt nghiệp).
- [x] **FR-009:** Thêm kỹ năng với cấp độ (`beginner`, `intermediate`, `advanced`, `expert`) và số năm kinh nghiệm; tránh trùng lặp kỹ năng cho cùng một user.
- [x] **FR-010:** Lưu chứng chỉ (tên chứng chỉ, tổ chức cấp, ngày cấp, ngày hết hạn, credential URL); dữ liệu lưu thành công hiển thị lại chính xác sau khi reload trang.

---

### SF-03: Resume Analyzer (FR-011 – FR-015)
**User Story:** Là ứng viên IT/Engineering, tôi muốn tải lên CV định dạng PDF/DOCX và nhận phân tích chuẩn ATS kèm điểm số, tóm tắt, kỹ năng trích xuất và gợi ý cải thiện trong dưới 10 giây.

| Mã FR | Chức năng | Endpoint liên kết |
| :--- | :--- | :--- |
| **FR-011** | Upload file CV định dạng PDF/DOCX lên Cloudflare R2 | `POST /api/v1/resume/upload` |
| **FR-012** | Trích xuất nội dung văn bản (Parsing) và lưu cấu trúc thô | `POST /api/v1/resume/upload` |
| **FR-013** | Chấm điểm **ATS Score (0–100)** kèm breakdown chi tiết bằng AI (`GPT-5`, fallback `Claude`) | `POST /api/v1/resume/analyze` |
| **FR-014** | Sinh **Resume Summary** và tự động trích xuất danh sách kỹ năng (**Skill Extraction**) | `POST /api/v1/resume/analyze` |
| **FR-015** | Đưa ra **Strengths**, **Weaknesses** và **Recommendations** cải thiện cụ thể | `POST /api/v1/resume/analyze` |
| **FR-015b** | Tạo **CV chuẩn ATS (PDF A4 & DOCX)** thuần 1 ngôn ngữ (`vi`/`en`) từ dữ liệu Hồ sơ cá nhân (**Zero Hallucination & Zero Mixed-Language**) | `POST /api/v1/resume/generate-from-profile` |
| **FR-015c** | **Chấm điểm độ phù hợp CV theo Mô tả công việc (JD)**, **lưu trữ lịch sử vào DB** & **Đồng bộ đoạn viết lại vào Hồ sơ cá nhân** (0 lượt AI) | `POST /api/v1/resume/match-jd`, `GET /api/v1/resume/{id}/jd-matches`, `POST /api/v1/resume/jd-matches/{m}/suggestions/{s}/sync` |

**Acceptance Criteria (Tiêu chí nghiệm thu):**
- [x] **FR-011:** Chấp nhận file `.pdf` và `.docx` dung lượng `≤ 10 MB`; từ chối định dạng khác hoặc file giả mạo MIME type bằng HTTP `400/422`; file lưu thành công trên Cloudflare R2 (hoặc `.local_storage/` trong môi trường `development` khi chưa cấu hình R2) và ghi metadata vào bảng `resumes`.
- [x] **FR-012:** Trích xuất chính xác nội dung tiếng Anh và tiếng Việt có dấu từ file PDF/DOCX; file PDF scan không có text layer trả thông báo lỗi rõ ràng hướng dẫn tải file có text layer.
- [x] **FR-013:** `POST /api/v1/resume/analyze` (hỗ trợ tùy chọn `language: "vi" | "en"`, tự nạp ngữ cảnh ngành nghề 3 cấp độ `career_taxonomy_path` từ hồ sơ người dùng vào AI Prompt đa ngành) trả về `ats_score` kiểu số nguyên `0..100` kèm điểm thành phần (formatting, keywords, impact, completeness) trong thời gian **< 10 giây**; tự động fallback `GPT-5 -> Claude -> provider đã cấu hình key`.
- [x] **FR-014:** Kết quả JSON chứa `summary` (2–4 câu sắc bén đúng ngôn ngữ đã chọn) và mảng `extracted_skills` không rỗng; cho phép 1-click đồng bộ kỹ năng vào User Profile.
- [x] **FR-015:** Kết quả JSON chứa tối thiểu 3 `strengths`, 3 `weaknesses`, và 3 `recommendations` có hành động cụ thể; lưu kết quả vào `resume_analysis`, ghi log vào `ai_usage_logs`, hiển thị kèm ảnh đại diện ứng viên trên báo cáo CV (`AtsScoreCard`) và đồng bộ điểm ATS ngay lên Dashboard.
- [x] **FR-015b (ATS CV Generator — Zero Hallucination & Zero Mixed-Language):** `POST /api/v1/resume/generate-from-profile` biên soạn CV chuẩn ATS (PDF A4 1 cột + DOCX editable, không table/cột phức tạp, font Unicode đầy đủ dấu tiếng Việt) hoàn toàn từ dữ liệu thật trong Hồ sơ cá nhân (`experiences`, `educations`, `certifications`, `user_skills`), ánh xạ `source_index` 1:1 kèm cổng kiểm duyệt ngôn ngữ (`_has_mixed_language_content` + AI Repair Gate + fallback dịch sạch), tuyệt đối không bịa thêm công ty/chức danh/số liệu và không pha trộn Việt–Anh. Giao diện `/resume` vận hành theo **luồng 4 bước thân thiện người mới (`P8.12`)** (`1. Tạo CV` → `2. Tải lên & Chấm ATS` → `3. Chấm theo JD` → `4. Thư ứng tuyển AI & Lịch sử CV`) kèm 2 lối vào nhanh và tự động mang ngữ cảnh xuyên suốt (**Context Carry-over**, không mất dữ liệu khi chuyển bước hoặc đổi `VI / EN`).
- [x] **FR-015c (CV-vs-JD Matching, DB History & Profile Sync — P8.13):** `POST /api/v1/resume/match-jd` chấm `%` độ phù hợp (`match_score`), liệt kê từ khóa khớp/thiếu, gợi ý sửa từng đoạn bám sát CV thật và **lưu toàn bộ vào DB** (`resume_jd_matches`, `resume_jd_suggestions`) để xem lại mọi lần chấm sau khi reload (`GET /api/v1/resume/{id}/jd-matches`); mỗi thẻ gợi ý có nút **Đồng bộ vào Hồ sơ** (`POST .../sync`, 0 lượt AI) cho phép chọn đích (`Tóm tắt chuyên môn` hoặc đúng mục `Kinh nghiệm làm việc`), chọn chế độ **Thay thế** (tại chỗ) hoặc **Bổ sung**, xem trước Trước → Sau và đánh dấu trạng thái `Đã đồng bộ`.

---

### SF-04: Career Coach (FR-016 – FR-018)
**User Story:** Là người dùng muốn thăng tiến hoặc chuyển vai trò, tôi muốn nhập Current Role và Target Role để nhận lộ trình 12 tháng chi tiết, phân tích lỗ hổng kỹ năng và chứng chỉ cần thi.

| Mã FR | Chức năng | Endpoint liên kết |
| :--- | :--- | :--- |
| **FR-016** | Sinh **12-Month Career Roadmap** từ Current Role -> Target Role (`GPT-5`, fallback `Claude`) | `POST /api/v1/career/roadmap` |
| **FR-017** | Phân tích **Skill Gap Analysis** đối chiếu hồ sơ hiện tại với Target Role (`Gemini`, fallback `Claude`, kết hợp Qdrant + BGE-M3) | `POST /api/v1/career/skill-gap` |
| **FR-018** | Gợi ý **Certification Suggestions** phù hợp lộ trình & vai trò mục tiêu | `POST /api/v1/career/roadmap`, `POST /api/v1/career/skill-gap` |

**Acceptance Criteria (Tiêu chí nghiệm thu):**
- [x] **FR-016:** Nhận đầu vào `current_role`, `target_role`, `language: "vi" | "en"` và mã phân cấp ngành nghề 3 cấp độ tùy chọn (`industry_group_code`, `industry_sector_code`, `specialization_code` từ `CAREER_TAXONOMY.md` — tự lấy từ Profile nếu bỏ trống), trả về lộ trình 12 tháng trong **< 10 giây** gồm **≥ 12 hành động cụ thể** (ít nhất 1 hành động có milestone rõ ràng cho mỗi tháng 1..12), hỗ trợ đánh dấu hoàn thành từng milestone, đồng bộ dịch hiển thị VI/EN (`roadmap-i18n.ts`), và **tạo bản nháp tài liệu thực chiến cho Sản phẩm đầu ra của từng mốc** (`POST /api/v1/career/roadmap/{id}/draft-deliverable`, sao chép & tải `.md`).
- [x] **FR-017:** Trả về danh sách kỹ năng đã có (`matched_skills`), kỹ năng còn thiếu (`missing_skills` với `current_level`, `required_level`, `priority: high|medium|low`, `recommended_action` hiệu chỉnh theo 4 Nhóm ngành lớn & ngôn ngữ `vi|en`) trong **< 10 giây** và lưu vào bảng `skill_gaps`.
- [x] **FR-018:** Đề xuất tối thiểu 2–4 chứng chỉ uy tín đúng chuyên ngành (bao phủ cả 4 Nhóm ngành lớn trong `CAREER_TAXONOMY.md`: Công nghệ & Dữ liệu; Kinh doanh, Marketing & Chuỗi cung ứng; Kỹ thuật, Sản xuất & Xây dựng; Sức khỏe, Giáo dục & Dịch vụ) kèm thời điểm khuyến nghị trong 12 tháng.

---

### SF-05: Portfolio Generator (FR-019 – FR-021)
**User Story:** Là ứng viên muốn gây ấn tượng với nhà tuyển dụng và đối tác, tôi muốn tạo Portfolio Website có URL công khai, xuất bản PDF và mã QR chỉ trong một lần bấm từ dữ liệu hồ sơ của tôi.

| Mã FR | Chức năng | Endpoint liên kết |
| :--- | :--- | :--- |
| **FR-019** | Tạo **Portfolio Website** với Public URL theo **4 Templates** (`IT Professional`, `Data Analyst`, `Engineer`, `Manager`), biên tập nội dung bằng AI (`Claude`) | `POST /api/v1/portfolio/generate`, `GET /api/v1/portfolio/public/{slug}` |
| **FR-020** | Xuất **PDF Portfolio** định dạng chuẩn A4 lưu trên Cloudflare R2 | `POST /api/v1/portfolio/generate` |
| **FR-021** | Tạo **QR Code Portfolio** trỏ về Public URL, lưu trên Cloudflare R2 | `POST /api/v1/portfolio/generate` |

**Acceptance Criteria (Tiêu chí nghiệm thu):**
- [x] **FR-019:** Hỗ trợ chính xác 4 template (`it_professional`, `data_analyst`, `engineer`, `manager`) và tách **2 phiên bản Portfolio hoàn toàn độc lập theo ngôn ngữ (`vi` và `en`)** (gói Miễn phí & Săn việc Ngắn hạn: 1 phiên bản VI hoặc EN; gói Premium Tháng mở khóa đồng thời 2 phiên bản VI & EN độc lập, trả `402 FEATURE_REQUIRES_PREMIUM` nếu vượt hạn mức); AI biên tập & dịch 100% đồng bộ mọi trường với luật **Zero Mixed-Language**; Public URL `/p/{slug}` mở ở trình duyệt ẩn danh `< 2s`, tự động ghi nhận thống kê lượt xem (`view_count`) & lượt quét mã QR (`?src=qr` -> `qr_scan_count`); gói Premium Tháng mở khóa cấu hình **Tên miền riêng (`PATCH /api/v1/portfolio/{id}/custom-domain`)** kèm hướng dẫn DNS CNAME và bảng **Pro Analytics**.
- [x] **FR-020:** Sinh file PDF Portfolio A4 riêng biệt cho từng phiên bản (`portfolio-vi.pdf` / `portfolio-en.pdf`, sử dụng `fpdf2` + font Unicode TTF hỗ trợ đầy đủ dấu tiếng Việt, nhúng ảnh đại diện ở Header, hiển thị địa điểm, chuyên ngành, kinh nghiệm, học vấn & chứng chỉ 100% theo đúng 1 ngôn ngữ duy nhất), lưu trên Cloudflare R2 (hoặc local asset ở dev) và trả về URL tải xuống hoạt động.
- [x] **FR-021:** Sinh ảnh QR Code riêng cho từng phiên bản (`qr-vi.png` / `qr-en.png`, mã hóa URL `{portfolio_url}?src=qr`) lưu trên Cloudflare R2 (hoặc local asset ở dev); khi quét mã QR dẫn đúng về URL công khai `/p/{slug}?src=qr` và ghi nhận chính xác `qr_scan_count` thực tế.

---

### SF-06: Subscription Management (FR-022 – FR-025)
**User Story:** Là người dùng Free, tôi muốn dùng thử tối đa 5 lượt AI miễn phí mỗi tháng và dễ dàng nâng cấp lên gói Premium 99.000 VNĐ/tháng không giới hạn bằng VNPay hoặc MoMo.

| Mã FR | Chức năng | Endpoint liên kết |
| :--- | :--- | :--- |
| **FR-022** | Quản lý gói **Free Plan** (5 AI requests/tháng) và **Premium Plan** (99.000 VNĐ/tháng, không giới hạn) | `GET /api/v1/subscription/status` |
| **FR-023** | Khởi tạo giao dịch thanh toán qua **VNPay** và **MoMo** | `POST /api/v1/subscription/checkout` |
| **FR-024** | Xử lý Callback/IPN thanh toán, cơ chế **Retry** và ghi **Audit Log** | `POST /api/v1/subscription/webhook/vnpay`, `POST /api/v1/subscription/webhook/momo` |
| **FR-025** | Kiểm soát **AI Quota** theo thời gian thực trước khi gọi AI Gateway | Middleware / Guard áp dụng cho SF-03, SF-04, SF-05 |

**Acceptance Criteria (Tiêu chí nghiệm thu):**
- [x] **FR-022:** `GET /api/v1/subscription/status` trả về chính xác `plan`, `billing_tier` (`free` | `job_hunt_pass` | `monthly_premium`), `entitlements`, `days_remaining`, `ai_quota_limit` (`5` hoặc `null`), `ai_quota_used` (đếm chính xác `billable=true`), `ai_quota_remaining`, `recent_ai_usage` (nhật ký tiêu hao thực tế trong tháng), `expires_at` trong `< 2s`.
- [x] **FR-023:** `POST /api/v1/subscription/checkout` hỗ trợ 3 lộ trình nâng cấp (`free -> job_hunt_pass` 49.000 VNĐ/14 ngày, `free -> monthly_premium` 99.000 VNĐ/30 ngày, và `job_hunt_pass -> monthly_premium` 99.000 VNĐ/30 ngày) qua `vnpay` hoặc `momo`; hỗ trợ Dev Sandbox confirmation (`POST /api/v1/subscription/dev/complete-payment`, khóa `403` ngoài `development`).
- [x] **FR-024:** Webhook VNPay/MoMo xác thực chữ ký HMAC bắt buộc, chống xử lý trùng (idempotency bằng `transaction_id`), cập nhật đúng `billing_tier` và `expires_at` (`+14` ngày hoặc `+30` ngày), tự động retry qua Celery nếu lỗi tạm thời, và ghi đầy đủ vào `audit_logs`.
- [x] **FR-025:** Người dùng Free thực hiện đúng 5 lượt AI `billable=true` trong tháng (các bước kỹ thuật nội bộ như Language Repair Gate hay Skill Gap cặp liền Roadmap mới không trừ đúp); từ lượt thứ 6 trở đi bị từ chối với HTTP `402 Payment Required` (`code: "AI_QUOTA_EXCEEDED"`); người dùng `job_hunt_pass` & `monthly_premium` dùng AI không giới hạn theo hạn gói.

### Yêu cầu phi chức năng bổ sung đã triển khai (Song ngữ VI / EN)
- [x] **NFR-I18N-01:** Toàn bộ **20 routes** giao diện (Landing, Auth, Dashboard, Profile, Resume, Career, Portfolio, Public `/p/[slug]`, Interview, Salary, Learning, Analytics, Referral, Billing) chuyển đổi tức thì giữa **Tiếng Việt (`vi`)** và **Tiếng Anh (`en`)** qua nút `VI | EN`, đồng bộ SSR/CSR bằng cookie `careeros_locale` + `localStorage` không lỗi hydration và đồng bộ `document.title` live.
- [x] **NFR-I18N-02:** Toàn bộ tính năng AI cốt lõi (**Tạo CV chuẩn ATS PDF/DOCX**, **Phân tích CV**, **Career Roadmap & Skill Gap**, **Portfolio Website + PDF A4 tách biệt VI & EN**) đều hỗ trợ chọn ngôn ngữ đầu ra độc lập (`VI` | `EN`) kèm cơ chế **Zero Mixed-Language** bảo đảm không bao giờ lẫn nửa tiếng Việt nửa tiếng Anh.

### Giai đoạn mở rộng Growth v2.1 đã hoàn thiện (Căn cứ `docs/07`–`docs/13`)
- [x] **Release 2.0 — AI Interview Coach (`/interview` | FR-101..105):** Phỏng vấn HR / Technical / Leadership / Voice (Web Speech API), chấm điểm Rubric 4 tiêu chí từng câu trả lời và Kế hoạch cải thiện tổng thể.
- [x] **Release 2.1 — Salary Intelligence (`/salary` | FR-201..204):** Khung lương thị trường `Min/Median/P75/Max` VNĐ, Skill ROI, Promotion Forecast, Compensation Trends và Kịch bản đàm phán.
- [x] **Release 2.2 — AI Cover Letter (`/resume?tab=cover-letter`):** Sinh thư ứng tuyển Zero Hallucination bám sát Hồ sơ + JD, xuất Markdown.
- [x] **Release 2.3 — LinkedIn Profile Import (`/profile` | FR-301..303):** Nhập từ LinkedIn PDF Export hoặc văn bản hồ sơ, so sánh Diff và đồng bộ 1-click (`ProfileService.update_full_profile`), hiển thị dạng Collapsible Quick-Start Banner trên đầu quy trình **5 bước Hồ sơ sự nghiệp (`P8.10–P8.11`)** với khóa tuần tự chặt (`1 → 2 → 3 → 4 → 5`, bước khóa giải thích rõ điều kiện mở khóa khi bấm), hộp xác nhận 3 lựa chọn khi có thay đổi chưa lưu, 5 trạng thái bước (`Hoàn thành` / `Đang thực hiện` / `Đã bỏ qua` / `Bị khóa` / `Chưa điền`), trọng số `30/25/15/20/10%` khớp 1:1 thanh tiến độ, bảo toàn nháp `localStorage` & gợi ý kỹ năng nhanh 0 lượt AI.
- [x] **Release 2.4 — Career Analytics (`/analytics` | FR-401..404) & Learning Engine (`/learning`):** Career Health Score (5 trụ cột), Career Success Score (4 trụ cột), North Star Metric (*Monthly Career Growth Sessions*), Career Alerts, Career Goals và Lộ trình học tập từ Microsoft Learn / Coursera / Udemy / AWS Skill Builder / Google Career Certificates.
- [x] **Release 2.5 — Referral Program (`/referral` & `/register?ref=...`) & Professional Tier (`299.000 VNĐ/30 ngày`):** Thưởng `+7 ngày Premium` & `+5 lượt AI` cho người mời, `+3 lượt AI` cho người mới đăng ký.
- [x] **Ma trận Phân quyền 4 Gói Dịch vụ Minh bạch (P8.7 — Zero Ambiguity):**
  - **Gói Miễn phí (`0 VNĐ/tháng`):** 5 lượt AI/tháng (+ Referral), dùng thử toàn bộ luồng lõi (ATS CV, JD Match, Cover Letter, Lộ trình, Phỏng vấn HR/Tech văn bản), 1 Portfolio (VI hoặc EN), xem trước Career Health Score & Referral.
  - **Gói Săn việc Ngắn hạn (`49.000 VNĐ/14 ngày`):** AI không giới hạn 14 ngày cho luồng Săn việc lõi + 1 Portfolio; khóa các tính năng mở rộng dài hạn (2 Portfolio, Custom Domain, LinkedIn Sync, Learning Engine, Salary Intelligence, Full Career Analytics).
  - **Gói Premium Tháng (`99.000 VNĐ/30 ngày`):** Toàn bộ Săn việc suốt 30 ngày + 2 bản Portfolio VI & EN + Custom Domain + Pro Analytics + LinkedIn Import/Sync + Learning Engine (7 đối tác) + Salary Intelligence (`Junior → Lead`) + Full Career Analytics (Health, Success, Alerts, Goals).
  - **Gói Professional (`299.000 VNĐ/30 ngày` · Executive):** Toàn bộ Premium Tháng + Phỏng vấn Leadership & Voice + cấp bậc `Manager / Director` + Khung lương `Manager / Director` + Promotion Forecast + Negotiation Playbook + Xuất Báo cáo Executive Career Analytics (`.md`).

---

## 6. Ngoài phạm vi MVP 1.0 (Out of Scope — Cấm triển khai)

Để tập trung tối đa nguồn lực nhằm đạt **100 khách hàng trả phí đầu tiên (MRR ≥ 10.000.000 VNĐ/tháng)** và đảm bảo tốc độ ra mắt MVP, các tính năng và mô hình kiến trúc sau **BỊ CẤM TUYỆT ĐỐI** triển khai trong phiên bản 1.0:

1. **Job Marketplace** (Sàn việc làm, đăng tuyển, ứng tuyển trực tiếp).
2. **Recruiter Portal** (Cổng quản lý nhà tuyển dụng, tìm kiếm ứng viên).
3. **Freelancer Marketplace** (Sàn dự án tự do, escrow/đấu thầu).
4. **Mobile App** (Ứng dụng iOS/Android native hoặc React Native/Flutter — chỉ làm Responsive Web App).
5. **Multi-Agent AI** (Hệ thống đa tác tử tự trị phức tạp — chỉ sử dụng AI Gateway tuyến tính có kiểm soát schema).
6. **Microservices Architecture** (Tách nhiều service deploy rời — giữ nguyên Modular Monolith).
7. **Kubernetes (K8s)** (Điều phối container phức tạp — sử dụng Docker Compose trên Hetzner VPS).
8. **Apache Kafka** (Event streaming phân tán — sử dụng Redis + Celery cho hàng đợi bất đồng bộ).


---
# PHỤ LỤC CR-CP-001: Enterprise Control Panel (đã được Product Owner phê duyệt chủ trương)

**Phiên bản tài liệu:** 1.2-CP | **Trạng thái:** Approved for design/implementation; chưa nghiệm thu kỹ thuật hoặc khóa Production.
**Nguyên tắc:** Nội dung gốc ở trên được bảo toàn. Đây là phần bổ sung có version; không được coi mô tả hiện trạng là bằng chứng source code đã triển khai.
**Nguồn:** PRD.md, ARCHITECTURE.md, UI_UX_SPEC.md, PLAN.md, CAREER_TAXONOMY.md, UAT_AND_DR_RUNBOOK.md; Execution Architecture 14–20.
**Ưu tiên:** CP-1 RBAC/Console/Audit/Flags; CP-2 Plan/Entitlements/Payment; CP-3 AI Governance/Master Data/Analytics. Organization/Recruitment là thiết kế dự phòng, không bật trong P0.
**Giữ nguyên:** API v1, Supabase Auth, Next.js 15, FastAPI Modular Monolith, PostgreSQL 16, migration đến 013, taxonomy 4/14/59, quy trình hồ sơ 5 bước và CV 4 bước, VI/EN.
**Quy trình thay đổi:** Chỉ dùng migration cộng thêm, feature flags mặc định tắt, giữ rollback image và kiểm thử dữ liệu v1; thay đổi giá phải tạo phiên bản mới, không cập nhật ngầm thuê bao hiện hữu.

## CR-CP-001/PRD: Yêu cầu nghiệp vụ có thể nghiệm thu
| ID | Yêu cầu | Quy tắc | Kiểm thử chấp nhận |
|---|---|---|---|
| CP-FR-001 | Console riêng `/admin` | Chỉ platform roles, MFA với đặc quyền cao | Candidate nhận 403 |
| CP-FR-002 | Phân quyền theo scope | Platform/organization/resource, deny-by-default | Không đọc chéo dữ liệu |
| CP-FR-003 | Tạo gói nháp | Mã duy nhất, VI/EN, chu kỳ, tiền tệ, giá | Thiếu trường không publish |
| CP-FR-004 | Duyệt và publish gói | Người duyệt khác người tạo; effective date | Chưa duyệt không hiển thị |
| CP-FR-005 | Phiên bản giá | Snapshot order và bảo lưu thuê bao cũ | Không đổi giá order đã tạo |
| CP-FR-006 | Quyền lợi | Entitlement theo feature và quota; áp dụng phía server | Free không gọi tính năng trả phí |
| CP-FR-007 | Tạo đơn thanh toán | Tính tiền phía server, idempotency key | Retry không nhân đôi đơn |
| CP-FR-008 | Webhook | Kiểm tra chữ ký, amount, currency, merchant, status | Callback giả không kích hoạt gói |
| CP-FR-009 | Chuyển khoản ngân hàng | VietQR/reference + xác nhận qua đối soát được phép | Ảnh chụp không đủ xác nhận |
| CP-FR-010 | Đối soát | Lưu sai lệch, xử lý refund/pending | Không có paid khi chưa khớp |
| CP-FR-011 | Feature flags | Scope, version, audit, rollback, kill switch | Rollback không deploy |
| CP-FR-012 | Nhật ký quản trị | Actor, action, scope, before/after redacted, timestamp | Không sửa/xóa bởi admin thường |
| CP-FR-013 | AI Governance | Quota, model routing, ngân sách, fallback | Vượt quota bị chặn |
| CP-FR-014 | Taxonomy | Alias/version, không xóa mã đang tham chiếu | Hồ sơ cũ không mất mã |

### Chính sách gói đã ghi nhận, cần giữ khi chưa có quyết định giá mới
Free 0đ; Săn việc ngắn hạn 49.000đ/14 ngày; Premium 99.000đ/30 ngày; Professional 299.000đ/30 ngày. Mức 149.000đ của PRD Growth trước đây là đề xuất, không tự áp dụng. Mọi quota cụ thể phải lấy từ cấu hình thực tế đã kiểm kê, không suy đoán.

### Không thuộc phạm vi CP-1/CP-2
Recruiter Portal, đăng tin, job marketplace, đa tenant doanh nghiệp hoạt động thực tế, tự động gia hạn nếu provider/chính sách chưa hỗ trợ.

### Điều kiện kinh doanh
PO phê duyệt gói và chính sách hoàn tiền; Finance phê duyệt đối soát; QA và Architect ký nghiệm thu kỹ thuật. Chỉ báo doanh thu thuần sau hoàn tiền, không tính đơn pending là MRR.


---
## CR-CP-002: Ưu tiên Vietcombank và chuẩn hóa song ngữ VI/EN
**Trạng thái:** Chủ dự án đã yêu cầu thay đổi; cập nhật đặc tả để triển khai. Không mặc định nhà cung cấp thanh toán đã ký hợp đồng hoặc dịch vụ dịch máy đã đạt QA.

**Chính sách thanh toán:** Ưu tiên **chuyển khoản ngân hàng tới tài khoản Vietcombank của đơn vị vận hành** (số tài khoản, tên người thụ hưởng và thông tin ngân hàng lấy từ cấu hình bảo mật được duyệt; không tự tạo giá trị). Tạo mã tham chiếu duy nhất theo đơn, số tiền cố định và QR chuyển khoản tương thích nếu được ngân hàng/đối tác hỗ trợ. Chỉ chuyển `pending` sang `paid` sau khi có dữ liệu giao dịch đáng tin cậy từ ngân hàng/đối tác đối soát hoặc nhân sự tài chính xác minh theo quy trình hai bước; tuyệt đối không dựa vào ảnh chụp hoặc browser redirect. ZaloPay, Viettel Money, VNPay, MoMo và cổng khác **mặc định tắt**; chỉ kích hoạt từng cổng sau khi có hợp đồng/merchant credentials, sandbox test, xác thực chữ ký, refund/reconciliation, QA và phê duyệt Production.

**Chính sách ngôn ngữ:** Tiếng Việt (`vi`) là ngôn ngữ nhập liệu và nội dung gốc mặc định. Với trường văn bản nghiệp vụ hỗ trợ song ngữ, khi người dùng bấm Lưu: (1) validate và lưu bản tiếng Việt ngay trong giao dịch; (2) tạo `translation_job` cho tiếng Anh (`en`); (3) dịch bất đồng bộ qua AI Gateway hoặc dịch vụ được phê duyệt; (4) kiểm tra schema, placeholder, thuật ngữ, tên riêng, số liệu; (5) lưu bản dịch tiếng Anh gắn với phiên bản nội dung nguồn; (6) khi người dùng sửa tiếng Việt, đánh dấu bản tiếng Anh `stale` và dịch lại. Không tự dịch mã định danh, email, URL, số tiền, mã chứng chỉ hoặc tên riêng.

**Lưu trữ đề xuất:** `localized_content(entity_type, entity_id, field_name, locale, value, source_version, translation_status, reviewed_at, updated_at)` với unique `(entity_type,entity_id,field_name,locale)`; `translation_jobs(id, entity_type, entity_id, source_version, target_locale, status, attempts, error_code, created_at)`; trạng thái `pending|ready|stale|failed|needs_review`. Bản gốc tiếng Việt không bị AI ghi đè. Trường nhạy cảm (CV, lương, dữ liệu cá nhân) không tự động gửi sang dịch vụ bên ngoài nếu chưa có cơ sở xử lý và sự đồng ý phù hợp.

**Hiển thị:** Locale do người dùng chọn và được lưu trong profile/cookie; mọi menu, thông báo, validation, giá, đơn vị, ngày tháng và nội dung động phải theo cùng locale. UI labels dùng i18n dictionaries (`vi.json`, `en.json`), không gửi qua AI mỗi lần render. Nội dung động chỉ hiển thị bản `ready` khớp `source_version`; nếu bản dịch chưa sẵn sàng, hiển thị trạng thái “Đang chuẩn bị bản tiếng Anh” theo locale hoặc thông báo nhất quán, không trộn đoạn tiếng Việt vào giao diện tiếng Anh. Cho phép người dùng xem trước, chỉnh sửa bản dịch và ghi audit; QA kiểm thử chuyển ngôn ngữ không reload mất trạng thái.

**Điều kiện nghiệm thu:** (a) chuyển khoản Vietcombank sai số tiền/nội dung không kích hoạt gói; (b) một giao dịch đối soát lặp không cấp quyền hai lần; (c) cổng khác không xuất hiện khi flag tắt; (d) cập nhật tiếng Việt làm bản dịch cũ mất hiệu lực; (e) UI ở `en` không có nhãn/đoạn nghiệp vụ tiếng Việt; (f) số tiền, mã, tên riêng và ngày tháng được bảo toàn/định dạng đúng; (g) bản dịch lỗi có retry, audit và không mất dữ liệu gốc.


---
## Bổ sung `P9.10` (2026-12-14): Quản trị Master Data Ngành nghề 3 Cấp & Tìm nhanh 1 Chạm
- **Control Panel (`/admin/taxonomy` — `master_data:read` / `master_data:write`):** Cho phép Quản trị Sản phẩm / Super Admin thực hiện đầy đủ CRUD an toàn trên cây ngành nghề 3 cấp (`4 / 14 / 59` gốc + mở rộng mới): tạo mới L1/L2/L3, sửa song ngữ VI/EN & mô tả, quản lý alias tìm kiếm/mã cũ, xem tác động số lượng hồ sơ (`profile_usage_count`), bật/tắt hiển thị (`is_active`), xóa mềm có bảo vệ toàn vẹn dữ liệu lịch sử (`409 TAXONOMY_IN_USE`).
- **Ứng dụng người dùng (`/register`, `/verify-email`, `/profile`, `/career`, `/dashboard`, `/resume`, `/portfolio`):** Bộ chọn `CareerTaxonomySelector` đọc trực tiếp từ Master Data API (`GET /api/v1/users/career-taxonomy`) kèm **ô tìm nhanh chuyên ngành 1 chạm (VI / EN / Alias)** tự điền đủ 3 cấp độ và bảo toàn mã lưu trữ cũ.


---

## Cập nhật Enterprise Phase 10 (2026-12-15 — Commit `cdbec33`)

- **Bảo mật vận hành thương mại (Group A):**
  - Bắt buộc **Maker-Checker (4-eyes)** cho phê duyệt đối soát Vietcombank (`submitted_by != approver_id`, trả `403 SELF_APPROVAL_FORBIDDEN`).
  - Bắt buộc **Step-Up MFA (`aal2`)** từ JWT Supabase cho 3 tác vụ tối mật: `plans:publish`, `payments:refund`, `rbac.roles:assign`.
  - Vô hiệu hóa hoàn toàn endpoint thanh toán dev (`/api/v1/subscription/dev/complete-payment`) khi `APP_ENV=production`.
- **Thanh toán Vietcombank P0 & Nhập sao kê (Group C):**
  - Bổ sung luồng nhập sao kê CSV (≤ 5MB) tự động khớp mã tham chiếu `COS...`, kiểm tra số tiền, chặn trùng `bank_txn_id`, và đẩy giao dịch sai lệch/quá hạn vào hàng đợi `mismatch` (không tự động kích hoạt gói).
  - Các cổng thứ cấp (`vnpay`, `momo`, `zalopay`, `viettel_money`) tiếp tục giữ mặc định tắt.
- **Song ngữ VI/EN & Quyền đồng ý dữ liệu (Group D):**
  - Tích hợp tự động lưu nguồn tiếng Việt sang `BilingualContentService` từ luồng cập nhật Hồ sơ cá nhân (non-blocking, không bao giờ làm mất dữ liệu gốc).
  - Bổ sung cơ chế bật/tắt `bilingual_auto_translate_consent` kèm audit log `i18n.consent.updated` và API retry bản dịch (`POST /api/v1/i18n/jobs/{job_id}/retry`).
- **AI FinOps & Revenue Analytics (Groups E & F):**
  - Hợp nhất cơ chế kiểm soát quota (`quota_ledger.py` + `require_ai_quota`), chống trừ trùng khi retry và tự hoàn lượt khi lỗi.
  - Bổ sung cảnh báo chi phí AI theo doanh thu tháng (`20%` warning / `25%` escalation) với cam kết **không tự đổi giá gói (`0 / 49k / 99k / 299k`) hay cắt quyền lợi người dùng**.
  - Bổ sung báo cáo Doanh thu tách bạch: `Cash Collected`, `Recognized Revenue`, `MRR` (loại trừ gói 14 ngày `job_hunt_pass`, đơn `pending`, và `refunded`), kèm Finance CSV Export múi giờ hiển thị `Asia/Ho_Chi_Minh`.
- **Phạm vi Enterprise Multi-Org (Group G):**
  - Chỉ hoàn thiện bản thiết kế kiến trúc 8 thực thể tại `docs/phase10/P10_ORG_FOUNDATION.md`; **chưa** triển khai Production và **không** xây dựng Job Marketplace / Recruiter Portal trước khi đạt Decision Gate 3/4.

---

# PHẦN 2 — ARCHITECTURE_CP_v1.2.md (System & Technical Architecture)

# CareerOS AI — System Architecture, API Contracts & Database Design

- **Phiên bản:** MVP 1.0 — Rev 1.1 (Đồng bộ thực tế sau Phase 7: Supabase Cloud ES256/RLS, Gemini 3.5 Flash Lite, Dev Storage Fallback & Song ngữ VI/EN; căn cứ [02_SAD_CareerOS_AI_v1.1_Full.md](./02_SAD_CareerOS_AI_v1.1_Full.md), [03_OpenAPI_CareerOS_AI_v1.0.md](./03_OpenAPI_CareerOS_AI_v1.0.md), [04_DDD_CareerOS_AI_v1.0.md](./04_DDD_CareerOS_AI_v1.0.md), [06_Deployment_Runbook_v1.0.md](./06_Deployment_Runbook_v1.0.md))
- **Kiến trúc chủ đạo:** **Modular Monolith** · **API First (REST)** · **Security By Design** · **AI Provider Agnostic (AI Gateway)**

---

## 1. Tổng quan Kiến trúc Hệ thống

```mermaid
flowchart TB
    User[Web Browser - Desktop / Mobile] --> CDN[Cloudflare CDN & WAF - TLS 1.3]
    CDN --> FE[Next.js 15 App Router - TypeScript / Shadcn]
    FE -->|REST API HTTPS /api/v1| API[FastAPI Modular Monolith]

    subgraph Backend_Core[FastAPI Modular Monolith - Hetzner VPS]
        API --> AuthMod[auth]
        API --> ProfMod[profile]
        API --> ResMod[resume]
        API --> CarMod[career]
        API --> PortMod[portfolio]
        API --> SubMod[subscription]
        ResMod & CarMod & PortMod --> AIGW[AI Gateway]
    end

    AuthMod --> Supa[Supabase Auth - JWT & Refresh]
    API --> PG[(PostgreSQL 16 - 16 Tables)]
    API --> Redis[(Redis - Cache / Rate Limit / Broker)]
    Redis --> Celery[Celery Workers - PDF / QR / Retry]
    Celery --> PG
    API & Celery --> R2[(Cloudflare R2 - CV / PDF / QR)]
    CarMod & ResMod --> Qdrant[(Qdrant Vector DB - BGE-M3)]

    subgraph AI_Gateway_Pipeline[AI Gateway]
        AIGW --> PB[Prompt Builder - 6 Parts]
        PB --> MR[Model Router + Fallback]
        MR --> P1[GPT-5]
        MR --> P2[Claude]
        MR --> P3[Gemini]
        MR --> P4[Ollama]
        P1 & P2 & P3 & P4 --> OV[Pydantic Output Validator]
    end

    SubMod <--> Pay[VNPay & MoMo Gateways]
    API & FE & Celery --> Obs[Sentry + Prometheus + Grafana]
```

### 1.1 Tech Stack cố định (Immutable Stack)
| Tầng hệ thống | Công nghệ bắt buộc | Mục đích cụ thể |
| :--- | :--- | :--- |
| **Frontend** | Next.js 15 (App Router), TypeScript (Strict), Tailwind CSS, Shadcn/UI, Lucide Icons, Zod, TanStack Query, Custom Typed i18n (`VI | EN`) | SPA/SSR Web App song ngữ VI/EN, Public Portfolio `/p/[slug]`, form validation |
| **Backend** | FastAPI (Python 3.12+), Pydantic v2, SQLAlchemy 2.0 (Async), Alembic, Celery, Redis, `fpdf2` + `qrcode` | Modular Monolith REST API, sinh PDF A4 Unicode song ngữ VI/EN & QR Code, async jobs |
| **Primary Database** | PostgreSQL 16 (`asyncpg` + TLS SSL, UUID PK, JSONB, TIMESTAMPTZ UTC) | Lưu trữ quan hệ & bán cấu trúc cho 16 bảng chuẩn DDD v1.0 (Docker local hoặc Supabase Cloud IPv4 Session Pooler + RLS) |
| **Vector Search** | Qdrant + Embedding Model **BGE-M3** (1024-dim, Cosine) | Đối sánh ngữ nghĩa kỹ năng CV vs Target Role Benchmarks cho Skill Gap |
| **Object Storage** | Cloudflare R2 (S3-compatible API + Bucket Versioning) + Dev local fallback (`.local_storage/`) | Lưu CV PDF/DOCX, PDF Portfolio, QR Code PNG, DB backup mã hóa |
| **Authentication** | Supabase Auth (**ES256 JWKS** + HS256 fallback, Refresh Token, Email Verification) | Quản lý danh tính, mã hóa mật khẩu, xác thực email, đặt lại mật khẩu |
| **AI Providers** | OpenAI (`gpt-5`), Anthropic (`claude-sonnet-4-20250514`), Google (`gemini-3.5-flash-lite`), Local (`llama3.2:3b` via Ollama) | Thực thi các tác vụ AI chuyên biệt qua AI Gateway |
| **Monitoring** | Sentry (Error Tracking), Prometheus (Metrics), Grafana (Dashboards/Alerts) | Giám sát latency, error rate < 1%, AI cost/token, uptime ≥ 99% |
| **Infrastructure** | Docker Compose (DEV), Hetzner VPS + Cloudflare CDN (UAT/PROD), GitHub Actions | Triển khai gọn nhẹ, chi phí tối ưu, CI/CD tự động |

---

## 2. Kiến trúc AI Gateway (AI Provider Agnostic)

Mọi lời gọi LLM trong toàn bộ hệ thống **bắt buộc** đi qua module `backend/app/modules/ai_gateway/`. Không bất kỳ module nghiệp vụ nào được gọi trực tiếp SDK của OpenAI/Anthropic/Google/Ollama.

### 2.1 Pipeline xử lý 4 bước
`Prompt Builder -> Model Router -> Provider Adapter (GPT-5 / Claude / Gemini / Ollama) -> Output Validator`

1. **Prompt Builder (Chuẩn 6 phần bắt buộc):**
   Mọi prompt template phải xây dựng đầy đủ 6 block theo cấu trúc cố định:
   - `ROLE`: Định danh chuyên gia (ví dụ: Principal Technical Recruiter / Staff Career Coach).
   - `CONTEXT`: Dữ liệu có cấu trúc từ CV/Profile/Qdrant Benchmarks (đã loại bỏ PII nhạy cảm không cần thiết và tối ưu token).
   - `TASK`: Nhiệm vụ chính xác cần thực thi.
   - `CONSTRAINTS`: Ràng buộc chống bịa đặt (`No Hallucination`), chỉ thị ngôn ngữ đầu ra tường minh (`vi` | `en` từ `app/core/i18n.py:build_language_constraint`), giới hạn độ dài, quy tắc JSON Output Only.
   - `OUTPUT_SCHEMA`: JSON Schema sinh trực tiếp từ Pydantic v2 model đích.
   - `VALIDATION`: Tiêu chí tự kiểm tra logic trước khi trả kết quả (ví dụ: `ats_score` nằm trong `0..100`, `roadmap.length >= 12`).

2. **Model Router & Cơ chế Fallback 3 tầng:**
| Tác vụ AI (`feature`) | Model chính (Primary) | Model dự phòng (Fallback) | Timeout cấu hình |
| :--- | :--- | :--- | :--- |
| `resume_ats_analysis` (ATS Score, Summary, Skills, Recommendations) | **GPT-5** (`gpt-5`) | **Claude** (`claude-sonnet-4-20250514`) | `AI_REQUEST_TIMEOUT_SECONDS` (mặc định `7.5s`; dev `15.0s`, SLA < 10s) |
| `career_roadmap` (12-Month Career Roadmap & Certifications) | **GPT-5** (`gpt-5`) | **Claude** (`claude-sonnet-4-20250514`) | `AI_REQUEST_TIMEOUT_SECONDS` |
| `portfolio_generation` & `cv_rewrite` (Portfolio Content & Rewrite) | **Claude** (`claude-sonnet-4-20250514`) | **GPT-5** (`gpt-5`) | `AI_REQUEST_TIMEOUT_SECONDS` |
| `skill_gap_analysis` (Skill Gap Matrix & Priorities) | **Gemini** (`gemini-3.5-flash-lite`) | **Claude** (`claude-sonnet-4-20250514`) | `AI_REQUEST_TIMEOUT_SECONDS` |
| `text_classification` (Role/Skill Classification, Intent Tagging) | **Ollama** (`llama3.2:3b`) | **Gemini** (`gemini-3.5-flash-lite`) | `3.0s` |

   - **Cơ chế Fallback bắt buộc (SAD v1.1 + Tertiary & Intra-Provider Resilience):**
     1. Khi model chính (ví dụ `GPT-5`) trả HTTP 429/5xx, timeout, hoặc JSON sai schema, Router tự động chuyển sang model dự phòng (`Claude`) và ghi `fallback_used = true` trong `ai_usage_logs`.
     2. Khi **cả Primary và Fallback đều chưa cấu hình API key** (`PROVIDER_NOT_CONFIGURED`), AI Gateway tự động chuyển tiếp sang **bất kỳ cloud provider nào đã có key** (`OPENAI_API_KEY` / `ANTHROPIC_API_KEY` / `GEMINI_API_KEY`) để môi trường DEV/Cloud chỉ cần 1 key duy nhất (ví dụ `GEMINI_API_KEY` với `gemini-3.5-flash-lite`) vẫn chạy đủ 100% tính năng AI.
     3. Bên trong `GeminiProvider`, khi gặp lỗi quá tải tạm thời (`HTTP 429/500/502/503/504` hoặc timeout), hệ thống tự động thử tiếp chuỗi model dự phòng (`gemini-3.5-flash-lite` -> `gemini-flash-lite-latest` -> `gemini-3.5-flash`) trước khi trả lỗi.
     4. Nếu không có bất kỳ khóa AI nào được cấu hình, Gateway trả mã lỗi tường minh HTTP `503` (`code: "AI_PROVIDER_NOT_CONFIGURED"`).

3. **Output Validator:**
   - Parse strict JSON -> validate bằng Pydantic v2 schema (`model_validate`).
   - Nếu thiếu trường hoặc sai kiểu dữ liệu -> thực hiện 1 lần JSON Repair / Fallback.
   - Ghi nhận vào bảng `ai_usage_logs` (`user_id`, `feature`, `provider`, `model`, `tokens`, `prompt_tokens`, `completion_tokens`, `cost`, `latency_ms`, `status`, `fallback_used`, `billing_month`).

4. **Qdrant + BGE-M3 Vector Pipeline:**
   - Collections trong Qdrant: `role_skill_benchmarks` (chuẩn kỹ năng bao phủ đủ **4 Nhóm ngành lớn** trong `CAREER_TAXONOMY.md` và 5 User Classes MVP), `resume_chunks` (ngữ nghĩa kinh nghiệm người dùng).
   - Vector dimension: `1024` (BGE-M3), distance metric: `Cosine`.
   - Khi chạy Skill Gap, hệ thống embed kỹ năng từ Profile/CV bằng BGE-M3, truy vấn top-K benchmark từ Qdrant, đưa kết quả vào block `CONTEXT` của Prompt Builder để tránh AI bịa đặt kỹ năng.

---

## 3. Cấu trúc thư mục dự án (Monorepo Folder Structure)

```text
CareerOS/
├── .gemini/
│   └── GEMINI.md                     # Luật kỷ luật Antigravity Agent
├── .github/
│   └── workflows/
│       ├── ci.yml                    # Lint, Typecheck, Pytest, Migration check
│       └── deploy.yml                # Build Docker images & Deploy Hetzner VPS
├── docs/
│   ├── PRD.md
│   ├── UI_UX_SPEC.md
│   ├── ARCHITECTURE.md
│   ├── PLAN.md
│   ├── CAREER_TAXONOMY.md            # Cây ngành nghề chuẩn 3 cấp độ (4 -> 14 -> 59, VI/EN)
│   └── UAT_AND_DR_RUNBOOK.md
├── infra/
│   ├── docker-compose.dev.yml        # Postgres 16, Redis, Qdrant, Ollama, Backend, Celery, Frontend
│   ├── docker-compose.prod.yml       # Production stack + Nginx/Caddy + Prometheus + Grafana
│   ├── prometheus/prometheus.yml
│   ├── grafana/dashboards/
│   └── scripts/
│       ├── backup_db.sh              # Daily pg_dump -> encrypt -> R2 (retain 7 days)
│       └── restore_db.sh             # DR restore verification (RTO < 4h)
├── frontend/                         # Next.js 15 (App Router) — Feature-based
│   ├── package.json
│   ├── tsconfig.json                 # "strict": true
│   ├── tailwind.config.ts
│   ├── next.config.ts
│   └── src/
│       ├── app/
│       │   ├── layout.tsx
│       │   ├── error.tsx
│       │   ├── page.tsx              # Landing Page
│       │   ├── (auth)/
│       │   │   ├── login/page.tsx
│       │   │   ├── register/page.tsx
│       │   │   ├── verify-email/page.tsx
│       │   │   └── forgot-password/page.tsx
│       │   ├── (dashboard)/
│       │   │   ├── layout.tsx        # App Shell (Sidebar + Topbar + Quota Guard)
│       │   │   ├── error.tsx
│       │   │   ├── dashboard/page.tsx
│       │   │   ├── profile/page.tsx
│       │   │   ├── resume/page.tsx
│       │   │   ├── career/page.tsx
│       │   │   ├── portfolio/page.tsx
│       │   │   └── billing/
│       │   │       ├── page.tsx
│       │   │       └── result/page.tsx
│       │   └── p/[slug]/page.tsx     # Public Portfolio Website (SSR)
│       ├── components/
│       │   ├── providers.tsx         # I18nProvider + QueryClientProvider
│       │   ├── ui/                   # Shadcn/UI primitives
│       │   └── shared/               # DashboardShell, UserAvatar, LanguageSwitcher, OutputLanguageSelector, LocalizedPageHeader, EmptyState, QuotaBanner, UpgradePaywallModal, AiProgressStepper
│       ├── features/
│       │   ├── auth/                 # components/, hooks/, schemas.ts, api.ts, session.ts
│       │   ├── dashboard/            # CareerDashboard, DashboardKpiGrid, DashboardActivityPanels
│       │   ├── marketing/            # LandingHomeContent, LandingNavbar, HeroPreviewCard, TargetRolesTabs, PricingSection
│       │   ├── profile/              # ProfileBuilder, AvatarUploadCard, CareerTaxonomySelector, taxonomy.ts, PersonalInfoTab, ExperiencesTab, EducationsTab, SkillsTab, CertificationsTab
│       │   ├── resume/               # ResumeAnalyzerWorkspace, ProfileCvGeneratorPanel, AtsCvPreviewCard, AnalysisResultsGrid, AtsScoreCard, ResumeUploadDropzone
│       │   ├── career/               # CareerCoachWorkspace, RoadmapTimelineTab, SkillGapTab, CertificationsTab, presets.ts (4 industry groups)
│       │   ├── portfolio/            # PortfolioBuilderWorkspace, PortfolioVersionTabs, PortfolioRenderer, PublicPortfolioView, QrCodeDialog
│       │   └── subscription/
│       ├── lib/
│       │   ├── api-client.ts         # Fetch wrapper + Bearer JWT + Auto-Refresh
│       │   ├── query-client.ts
│       │   ├── i18n/                 # types.ts, server.ts, context.tsx, index.ts, dictionaries/*
│       │   └── utils.ts
│       └── types/
│           └── api.ts
└── backend/                          # FastAPI Modular Monolith
    ├── pyproject.toml
    ├── alembic.ini
    ├── Dockerfile
    ├── alembic/
    │   ├── env.py
    │   └── versions/
    │       ├── 001_users.py
    │       ├── 002_profiles.py
    │       ├── 003_resume.py
    │       ├── 004_portfolio.py
    │       ├── 005_career.py
    │       ├── 006_subscription.py
    │       ├── 007_audit.py
    │       ├── 008_profile_avatar.py
    │       ├── 009_career_taxonomy.py
    │       └── 010_portfolio_language.py
    ├── app/
    │   ├── main.py                   # FastAPI app, routers, CORS, Sentry, Prometheus
    │   ├── core/
    │   │   ├── config.py             # Pydantic BaseSettings (.env)
    │   │   ├── database.py           # Async SQLAlchemy engine & Cloud URL normalizer + SSL
    │   │   ├── i18n.py               # OutputLanguage (vi|en) & LLM language constraints
    │   │   ├── security.py           # Supabase ES256 JWKS + HS256 JWT validation & RBAC
    │   │   ├── rate_limit.py         # Redis/Upstash sliding-window rate limiter (dev-safe)
    │   │   ├── storage.py            # Cloudflare R2 S3 client (upload/download/delete) + dev-only .local_storage/ fallback
    │   │   ├── vector.py             # Qdrant + BGE-M3 client
    │   │   ├── celery_app.py         # Celery + Redis config
    │   │   └── exceptions.py         # Standardized error handlers (incl. 503 DATABASE_UNAVAILABLE)
    │   └── modules/
    │       ├── auth/                 # router.py, service.py, schemas.py, models.py
    │       ├── profile/              # router.py, service.py, schemas.py, models.py, avatar.py, taxonomy.py (3-level tree 4->14->59)
    │       ├── resume/               # router.py, service.py, schemas.py, models.py, parser.py, cv_builder.py (Zero-Hallucination & Zero-Mixed-Language PDF/DOCX)
    │       ├── career/               # router.py, service.py, schemas.py, models.py
    │       ├── portfolio/            # router.py, service.py, schemas.py, models.py, pdf_qr.py (fpdf2 + qrcode)
    │       ├── subscription/         # router.py, service.py, schemas.py, models.py, quota.py, tasks.py, gateways/ (vnpay.py, momo.py)
    │       ├── ai_gateway/           # service.py, prompt_builder.py, router.py, validator.py, embeddings.py, seed_benchmarks.py, providers/ (gpt5.py, claude.py, gemini.py, ollama.py), models.py
    │       └── audit/                # service.py, models.py
    └── tests/
        ├── conftest.py
        ├── unit/
        ├── integration/
        └── load/locustfile.py
```

---

## 4. Đặc tả API Contracts (OpenAPI v1.0)

Tất cả endpoint sử dụng tiền tố `/api/v1`. Định dạng thời gian chuẩn ISO-8601 UTC (`2026-12-09T07:00:00Z`).
Response thành công trả JSON envelope `{ "data": ..., "meta": { "request_id": "...", "timestamp": "..." } }`; lỗi trả `{ "error": { "code": "...", "message": "...", "details": [] }, "request_id": "..." }`.

### 4.1 Auth Module (`SF-01`)

| Method & Path | Phân loại | Auth | Status Codes |
| :--- | :--- | :--- | :--- |
| `POST /api/v1/auth/register` | Core OpenAPI v1.0 | Public | `201`, `400`, `409`, `422`, `429` |
| `POST /api/v1/auth/login` | Core OpenAPI v1.0 | Public | `200`, `401`, `403`, `422`, `429` |
| `POST /api/v1/auth/refresh` | Core OpenAPI v1.0 | Refresh Token | `200`, `401` |
| `POST /api/v1/auth/logout` | Core OpenAPI v1.0 | Bearer JWT | `200`, `401` |
| `POST /api/v1/auth/verify-email` | Supporting | Public | `200`, `400`, `410` |
| `POST /api/v1/auth/forgot-password` | Supporting | Public | `200`, `429` |
| `POST /api/v1/auth/reset-password` | Supporting | Reset Token | `200`, `400`, `401` |

- **`POST /api/v1/auth/register`**
  - Request: `{ "email": "dev@example.com", "password": "StrongPassword1!", "full_name": "Nguyen Van A", "industry_group_code": "tech-data", "industry_sector_code": "it-software", "specialization_code": "software-development", "user_class": "engineer" }` (`user_class` tùy chọn, tự suy diễn tương thích ngược qua `derive_legacy_user_class` nếu bỏ trống; 3 mã taxonomy được kiểm định phân cấp bằng `validate_taxonomy_codes`, khởi tạo thẳng vào `user_profiles` & Supabase `user_metadata`)
  - Response `201`: `{ "data": { "user_id": "uuid", "email": "dev@example.com", "email_verified": false, "message": "Verification email sent", "industry_group_code": "tech-data", "industry_sector_code": "it-software", "specialization_code": "software-development" } }`
- **`POST /api/v1/auth/login`**
  - Request: `{ "email": "dev@example.com", "password": "StrongPassword1!" }`
  - Response `200`: `{ "data": { "access_token": "jwt...", "refresh_token": "rt...", "token_type": "bearer", "expires_in": 3600, "user": { "id": "uuid", "email": "...", "full_name": "...", "user_class": "engineer", "plan": "free", "industry_group_code": "tech-data", "industry_sector_code": "it-software", "specialization_code": "software-development" } } }`
- **`POST /api/v1/auth/refresh`**
  - Request: `{ "refresh_token": "rt..." }` (hoặc đọc từ HttpOnly Cookie)
  - Response `200`: `{ "data": { "access_token": "jwt_new...", "refresh_token": "rt_new...", "expires_in": 3600 } }`
- **`POST /api/v1/auth/logout`**
  - Request: `{ "refresh_token": "rt..." }` (optional nếu dùng cookie)
  - Response `200`: `{ "data": { "logged_out": true } }`

### 4.2 User Profile Module (`SF-02`)

| Method & Path | Phân loại | Auth | Status Codes |
| :--- | :--- | :--- | :--- |
| `GET /api/v1/users/profile` | Core OpenAPI v1.0 | Bearer JWT | `200`, `401`, `404` |
| `PUT /api/v1/users/profile` | Core OpenAPI v1.0 | Bearer JWT | `200`, `400`, `401`, `422` |
| `GET /api/v1/users/career-taxonomy` | Supporting (Taxonomy) | Public | `200` |
| `POST /api/v1/users/profile/avatar` | Supporting (Avatar) | Bearer JWT (`multipart/form-data`, ≤ 5MB JPG/PNG/WebP) | `200`, `400`, `401`, `413`, `422` |
| `DELETE /api/v1/users/profile/avatar` | Supporting (Avatar) | Bearer JWT | `200`, `401` |

- **`GET /api/v1/users/profile` & `PUT /api/v1/users/profile`**
  - Request (`PUT`) / Response `data` (`GET` & `PUT`):
    ```json
    {
      "full_name": "Nguyen Van A",
      "title": "Senior Systems & Cloud Engineer",
      "user_class": "engineer",
      "current_role": "IT Support Specialist",
      "target_role": "Cloud Security Engineer",
      "location": "Ho Chi Minh City, Vietnam",
      "bio": "5 years supporting enterprise Linux and Windows infrastructure.",
      "linkedin_url": "https://linkedin.com/in/nguyenvana",
      "github_url": "https://github.com/nguyenvana",
      "avatar_url": "https://cdn.careeros.ai/avatars/uuid/avatar.png",
      "industry_group_code": "tech-data",
      "industry_sector_code": "it-software",
      "specialization_code": "systems-administration",
      "experiences": [
        { "id": "uuid-optional", "company": "ABC Tech", "position": "IT Support", "start_date": "2022-01-01", "end_date": null, "is_current": true, "description": "Managed 300+ endpoints and AD." }
      ],
      "educations": [
        { "id": "uuid-optional", "institution": "HCMUT", "degree": "Bachelor", "field_of_study": "Computer Engineering", "start_year": 2017, "end_year": 2021 }
      ],
      "skills": [
        { "name": "Linux", "proficiency": "advanced", "years_of_experience": 4 }
      ],
      "certifications": [
        { "id": "uuid-optional", "name": "CompTIA Security+", "issuer": "CompTIA", "issue_date": "2024-06-01", "expiry_date": "2027-06-01", "credential_url": "https://..." }
      ],
      "completeness_score": 85
    }
    ```

### 4.3 Resume Analyzer Module (`SF-03`)

| Method & Path | Phân loại | Auth | Status Codes |
| :--- | :--- | :--- | :--- |
| `POST /api/v1/resume/upload` | Core OpenAPI v1.0 | Bearer JWT | `201`, `400`, `401`, `413`, `422` |
| `POST /api/v1/resume/analyze` | Core OpenAPI v1.0 | Bearer JWT + AI Quota | `200`, `401`, `402`, `404`, `422`, `429`, `503` |
| `POST /api/v1/resume/generate-from-profile` | Supporting (ATS CV Builder) | Bearer JWT + AI Quota | `201`, `401`, `402`, `422`, `429`, `503` |
| `POST /api/v1/resume/match-jd` | Supporting (CV-vs-JD Match + DB Persist) | Bearer JWT + AI Quota | `200`, `401`, `402`, `404`, `422`, `429`, `503` |
| `GET /api/v1/resume/{resume_id}/jd-matches` | Supporting (JD Match History — P8.13) | Bearer JWT | `200`, `401`, `404` |
| `GET /api/v1/resume/jd-matches/{match_id}` | Supporting (JD Match Detail — P8.13) | Bearer JWT | `200`, `401`, `404` |
| `POST /api/v1/resume/jd-matches/{match_id}/suggestions/{suggestion_id}/sync` | Supporting (Sync Rewrite to Profile — P8.13, 0 AI credits) | Bearer JWT | `200`, `401`, `404`, `422` |
| `POST /api/v1/resume/cover-letter` | Growth v2.1 (AI Cover Letter) | Bearer JWT + AI Quota | `201`, `401`, `402`, `422`, `429`, `503` |
| `GET /api/v1/resume/cover-letters` | Growth v2.1 (Cover Letter History) | Bearer JWT | `200`, `401` |
| `GET /api/v1/resume` | Supporting | Bearer JWT | `200`, `401` |
| `GET /api/v1/resume/{resume_id}` | Supporting | Bearer JWT | `200`, `401`, `404` |

- **`POST /api/v1/resume/upload`** (`multipart/form-data`, field `file`: `.pdf` | `.docx`, max `10MB`)
  - Response `201`: `{ "data": { "resume_id": "uuid", "file_name": "cv_nguyen_a.pdf", "file_url": "https://cdn.careeros.ai/resumes/...", "file_size_bytes": 245120, "mime_type": "application/pdf", "parse_status": "parsed", "extracted_char_count": 3420, "created_at": "..." } }`
- **`POST /api/v1/resume/analyze`**
  - Request: `{ "resume_id": "uuid", "target_role": "Cloud Security Engineer", "language": "vi" | "en" }` (`target_role` optional, `language` mặc định `"vi"`)
  - Response `200` (< 10s, tương thích 100% OpenAPI v1.0):
    ```json
    {
      "data": {
        "analysis_id": "uuid",
        "resume_id": "uuid",
        "ats_score": 85,
        "score_breakdown": { "keywords": 82, "formatting": 90, "impact": 80, "completeness": 88 },
        "summary": "Experienced IT Support specialist with strong Linux administration...",
        "extracted_skills": ["Linux", "Active Directory", "TCP/IP", "Bash", "Docker"],
        "strengths": ["Clear chronological structure", "Strong troubleshooting metrics"],
        "weaknesses": ["Missing cloud IAM keywords", "Lack of quantified SLA impact"],
        "recommendations": [
          { "priority": "high", "section": "experience", "suggestion": "Quantify ticket resolution SLA (e.g., 98.5% SLA across 300+ users)." }
        ],
        "model_used": "gpt-5",
        "latency_ms": 4210
      }
    }
    ```
- **`POST /api/v1/resume/generate-from-profile`**
  - Request: `{ "target_role": "IT Manager", "language": "vi" | "en", "include_avatar": false }` (mặc định `language = "vi"`, `include_avatar = false` theo chuẩn ATS quốc tế; trả `422 PROFILE_DATA_INSUFFICIENT` nếu hồ sơ chưa có dữ liệu)
  - Engine chống ảo giác 3 lớp + **Zero Mixed-Language Repair Gate** (`backend/app/modules/resume/cv_builder.py`): khóa cứng ngày tháng/liên hệ từ DB theo `source_index`, neo kỹ năng theo `source_index` (`GeneratedCVSkillItemDraft`) để AI dịch chuẩn 100% `VI|EN` mà vẫn chặn kỹ năng bịa đặt + tự khử trùng lặp, quét loại bỏ số liệu ảo không có trong hồ sơ, tự động phát hiện (`find_mixed_language_leaks`) & dịch sửa (`LanguageRepairLLMOutput` + `apply_language_repairs`) mọi ký tự/câu rò rỉ ngôn ngữ, xuất đồng thời **PDF A4 1 cột căn lề trái (`fpdf2`, `align="L"`)** + **Word `.docx` (`python-docx`)** lưu lên R2 (hoặc `.local_storage/` ở dev) và tạo bản ghi `resumes` (`parse_status = "parsed"`) để chấm điểm ATS ngay.
  - Response `201`: `{ "data": { "resume_id": "uuid", "file_name": "CV_ATS_..._VI.pdf", "pdf_url": "...", "docx_url": "...", "language": "vi", "include_avatar": false, "cv_document": {...}, "ats_checklist": [...], "grounding_report": { "strict_grounding_passed": true, "verified_facts_count": 12, "filtered_unverified_skills": [], "unverified_numbers_detected": [], "omitted_empty_sections": [], "language_purity_passed": true, "repaired_mixed_language_fields": [] }, "model_used": "...", "latency_ms": 2100 } }`
- **`POST /api/v1/resume/match-jd`** *(lưu trữ DB tại `resume_jd_matches` & `resume_jd_suggestions` từ P8.13)*
  - Request: `{ "resume_id": "uuid", "job_title": "IT Manager", "job_description": "...", "language": "vi" | "en" }` (`job_description` tối thiểu 40 ký tự)
  - Response `200`: `{ "data": { "match_id": "uuid", "resume_id": "uuid", "file_name": "...", "job_title": "IT Manager", "job_description": "...", "match_score": 78, "summary": "...", "matched_keywords": [...], "missing_keywords": [...], "rewrite_suggestions": [{ "id": "uuid", "section": "...", "current_excerpt": "...", "suggested_rewrite": "...", "reason": "...", "target_profile_section": "summary" | "experience" | null, "target_item_id": "uuid-or-null", "target_label": "...", "sync_status": "unsynced" | "synced", "sync_mode": "replace" | "append" | null, "synced_at": null }], "language": "vi", "model_used": "...", "latency_ms": 2400, "created_at": "..." } }`
- **`POST /api/v1/resume/jd-matches/{match_id}/suggestions/{suggestion_id}/sync`** *(0 lượt AI — P8.13)*
  - Request: `{ "target_section": "summary" | "experience", "target_item_id": "uuid-optional", "mode": "replace" | "append" }`
  - Cập nhật trực tiếp `user_profiles.bio` (≤ 3000 ký tự) hoặc `experiences.description` (≤ 4000 ký tự), thay đúng đoạn gốc tại chỗ nếu khớp hoặc nối dòng mới ở chế độ `append`, đánh dấu `sync_status = "synced"`, ghi `audit_logs` (`resume.jd_suggestion_synced`).

### 4.4 Career Coach Module (`SF-04`)

| Method & Path | Phân loại | Auth | Status Codes |
| :--- | :--- | :--- | :--- |
| `POST /api/v1/career/roadmap` | Core OpenAPI v1.0 | Bearer JWT + AI Quota | `200`, `401`, `402`, `422`, `429`, `503` |
| `POST /api/v1/career/skill-gap` | Core OpenAPI v1.0 | Bearer JWT + AI Quota | `200`, `401`, `402`, `422`, `429`, `503` |
| `GET /api/v1/career/roadmap` | Supporting | Bearer JWT | `200`, `401` |
| `PATCH /api/v1/career/roadmap/{roadmap_id}/milestones` | Supporting | Bearer JWT | `200`, `400`, `401`, `404` |
| `POST /api/v1/career/roadmap/{roadmap_id}/draft-deliverable` | Supporting (Deliverable Draft) | Bearer JWT + AI Quota | `200`, `400`, `401`, `402`, `404`, `429`, `503` |

- **`POST /api/v1/career/roadmap`**
  - Request: `{ "current_role": "IT Support", "target_role": "Cloud Security Engineer", "resume_id": "uuid-optional", "language": "vi" | "en", "industry_group_code": "tech-data", "industry_sector_code": "cybersecurity-fintech", "specialization_code": "information-security" }` (`language` mặc định `"vi"`; 3 mã ngành nghề tùy chọn, tự lấy từ `user_profiles` nếu bỏ trống, kiểm định hợp lệ phân cấp 3 cấp)
  - Response `200` (< 10s):
    ```json
    {
      "data": {
        "roadmap_id": "uuid",
        "current_role": "IT Support",
        "target_role": "Cloud Security Engineer",
        "duration_months": 12,
        "roadmap": [
          { "month": 1, "quarter": "Q1", "title": "Linux Hardening & IAM Foundations", "action": "Complete CIS Linux Benchmark lab and configure AWS IAM least-privilege policies.", "deliverable": "GitHub Terraform IAM lab repo", "completed": false }
        ],
        "certification_suggestions": [
          { "name": "AWS Certified Solutions Architect - Associate", "issuer": "AWS", "target_quarter": "Q2", "reason": "Establishes core cloud architecture required before Security Specialty." }
        ],
        "model_used": "gpt-5"
      }
    }
    ```
    *(Ràng buộc Validator: `roadmap.length >= 12`)*
- **`POST /api/v1/career/skill-gap`**
  - Request: `{ "current_role": "IT Support", "target_role": "Cloud Security Engineer", "current_skills": ["Linux", "TCP/IP"], "language": "vi" | "en", "industry_group_code": "tech-data", "industry_sector_code": "cybersecurity-fintech", "specialization_code": "information-security" }` (`language` mặc định `"vi"`; 3 mã ngành nghề tùy chọn)
  - Response `200` (< 10s):
    ```json
    {
      "data": {
        "skill_gap_id": "uuid",
        "readiness_score": 58,
        "matched_skills": ["Linux", "TCP/IP"],
        "missing_skills": [
          { "skill": "AWS IAM & Security Hub", "current_level": "none", "required_level": "advanced", "priority": "high", "recommended_action": "Build multi-account IAM guardrails lab." }
        ],
        "certification_suggestions": [
          { "name": "AWS Certified Security - Specialty", "issuer": "AWS", "priority": "high" }
        ],
        "model_used": "gemini"
      }
    }
    ```

### 4.5 Portfolio Generator Module (`SF-05`)

| Method & Path | Phân loại | Auth | Status Codes |
| :--- | :--- | :--- | :--- |
| `POST /api/v1/portfolio/generate` | Core OpenAPI v1.0 | Bearer JWT + AI Quota + Entitlement | `201`, `401`, `402`, `409`, `422`, `429`, `503` |
| `PATCH /api/v1/portfolio/{portfolio_id}/custom-domain` | Supporting (Portfolio Pro) | Bearer JWT + Monthly Premium | `200`, `401`, `402`, `404`, `409`, `422` |
| `GET /api/v1/portfolio` | Supporting | Bearer JWT | `200`, `401` |
| `GET /api/v1/portfolio/public/{slug}?src=direct\|qr\|meta` | Supporting (Public + Analytics) | Public | `200`, `404` |

- **`POST /api/v1/portfolio/generate`**
  - Request: `{ "template": "it_professional" | "data_analyst" | "engineer" | "manager", "slug": "nguyen-van-a-vi", "resume_id": "uuid-optional", "language": "vi" | "en" }` (`language` mặc định `"vi"`; nếu bỏ trống `slug`, backend tự sinh `{base}-vi` / `{base}-en` và upsert độc lập theo `(user_id, language)` — không ghi đè phiên bản ngôn ngữ kia; trả `409 SLUG_ALREADY_TAKEN` nếu cố dùng trùng slug của phiên bản còn lại).
  - Response `201` (khớp 100% khóa `portfolio_url`, `pdf_url`, `qr_url` từ OpenAPI v1.0; `content` chứa toàn bộ dữ liệu đã bản địa hóa 100% bao gồm `localized_location`, `experiences`, `educations`, `certifications` với luật **Zero Mixed-Language** áp dụng đồng bộ cho Web & PDF A4):
    ```json
    {
      "data": {
        "portfolio_id": "uuid",
        "language": "en",
        "template": "engineer",
        "slug": "nguyen-van-a-en",
        "portfolio_url": "https://careeros.ai/p/nguyen-van-a-en",
        "pdf_url": "https://cdn.careeros.ai/portfolios/uuid/portfolio-en.pdf",
        "qr_url": "https://cdn.careeros.ai/portfolios/uuid/qr-en.png",
        "content": { "hero_title": "...", "localized_location": "Ho Chi Minh City, Vietnam", "about": "...", "highlights": [], "projects": [], "experiences": [], "educations": [], "certifications": [], "language": "en" },
        "is_published": true,
        "model_used": "claude"
      }
    }
    ```
  *(Lưu ý môi trường DEV: khi `APP_ENV=development` và chưa cấu hình khóa Cloudflare R2, tệp CV/Avatar/PDF/QR được lưu cục bộ tại `backend/.local_storage/` (gitignored) và phục vụ qua `/api/v1/local-assets/*`; trên UAT/PROD bắt buộc cấu hình R2, nếu thiếu trả `503 STORAGE_NOT_CONFIGURED`. `GET /api/v1/portfolio/public/{slug}` trả về `avatar_url`, `language`, và `alternate_slugs` (vd `{"vi": "...-vi", "en": "...-en"}`) để trang công khai liên kết chéo giữa 2 phiên bản ngôn ngữ thật; `generate_portfolio_pdf` xuất PDF A4 đơn ngữ 100% từ `content` kèm nhúng ảnh đại diện ở Header.)*

### 4.6 Subscription Management Module (`SF-06`)

| Method & Path | Phân loại | Auth | Status Codes |
| :--- | :--- | :--- | :--- |
| `POST /api/v1/subscription/checkout` | Core OpenAPI v1.0 | Bearer JWT | `200`, `400`, `401`, `409`, `422` |
| `GET /api/v1/subscription/status` | Core OpenAPI v1.0 | Bearer JWT | `200`, `401` |
| `POST /api/v1/subscription/dev/complete-payment` | Supporting (Dev Sandbox Only) | Bearer JWT (`APP_ENV=development`) | `200`, `401`, `403`, `404` |
| `POST /api/v1/subscription/webhook/vnpay` | Supporting | HMAC-SHA512 Signature | `200`, `400`, `403` |
| `POST /api/v1/subscription/webhook/momo` | Supporting | HMAC-SHA256 Signature | `200`, `400`, `403` |

- **`POST /api/v1/subscription/checkout`**
  - Request: `{ "plan": "premium", "billing_tier": "job_hunt_pass" | "monthly_premium" | "professional", "gateway": "vnpay" | "momo", "return_url": "https://careeros.ai/billing/result" }` (hỗ trợ nâng cấp `free -> job_hunt_pass` 49k/14 ngày, `-> monthly_premium` 99k/30 ngày, `-> professional` 299k/30 ngày)
  - Response `200`: `{ "data": { "payment_id": "uuid", "gateway": "vnpay", "billing_tier": "monthly_premium", "duration_days": 30, "amount": 99000, "currency": "VND", "checkout_url": "...", "sandbox_mode": false, "expires_at": "..." } }`
- **`GET /api/v1/subscription/status`**
  - Response `200`: `{ "data": { "plan": "free", "billing_tier": "free" | "job_hunt_pass" | "monthly_premium" | "professional", "status": "active", "ai_quota_limit": 5, "ai_quota_used": 3, "ai_quota_remaining": 2, "bonus_ai_credits": 0, "is_quota_enforced": true, "sandbox_mode": true, "days_remaining": null, "entitlements": { "unlimited_ai": false, "bilingual_portfolio": false, "custom_domain": false, "portfolio_analytics": false, "priority_ai_gateway": false, "max_portfolios": 1, "linkedin_import": false, "learning_engine": false, "salary_intelligence": false, "salary_executive": false, "leadership_voice_interview": false, "full_career_analytics": false, "executive_analytics_export": false }, "recent_ai_usage": [...], "recent_payments": [...] } }`

---

## 5. Thiết kế Database (PostgreSQL 16 — DDD v1.0)

### 5.1 Quy chuẩn chung cho tất cả 32 bảng (16 MVP + 14 Growth v2.1 + 2 P8.13 JD Match)
- **Primary Key:** `UUID` mặc định `gen_random_uuid()`.
- **Timestamp:** `TIMESTAMPTZ` luôn lưu ở múi giờ **UTC** (`created_at`, `updated_at`, và `deleted_at` cho soft-delete ở các thực thể nghiệp vụ chính).
- **Semi-structured Data:** `JSONB` kèm `GIN` index khi cần tìm kiếm.
- **Đồng bộ tên cột gốc DDD v1.0:** Giữ nguyên 100% các cột định nghĩa trong `04_DDD_CareerOS_AI_v1.0.md` và mở rộng các cột bổ trợ phục vụ thực thi production.

### 5.2 Thứ tự Migration Alembic bắt buộc (13 bước — 32 bảng chuẩn DDD)
`001_users` -> `002_profiles` -> `003_resume` -> `004_portfolio` -> `005_career` -> `006_subscription` -> `007_audit` -> `008_profile_avatar` -> `009_career_taxonomy` -> `010_portfolio_language` -> `011_tiers_portfolio_analytics` -> `012_growth_v21_platform` (14 bảng Growth v2.1: `interview_sessions`, `interview_questions`, `interview_answers`, `salary_reports`, `skill_roi_items`, `cover_letters`, `linkedin_imports`, `career_health_scores`, `career_goals`, `analytics_events`, `learning_plans`, `learning_items`, `referral_accounts`, `referrals` + `subscriptions.bonus_ai_credits` & gói `professional`) -> **`013_resume_jd_matches`** (2 bảng P8.13: `resume_jd_matches`, `resume_jd_suggestions`).

### 5.3 Chi tiết Schema 16 bảng

#### Migration `001_users`
1. **`users`**
   - `id UUID PK`, `supabase_uid UUID UNIQUE`, `email VARCHAR(255) UNIQUE NOT NULL`, `password_hash VARCHAR(255)`, `full_name VARCHAR(150) NOT NULL`, `user_class VARCHAR(32) NOT NULL` (`it_support` | `ot_engineer` | `data_analyst` | `engineer` | `it_manager`), `email_verified BOOLEAN NOT NULL DEFAULT FALSE`, `is_active BOOLEAN NOT NULL DEFAULT TRUE`, `last_login_at TIMESTAMPTZ`, `created_at TIMESTAMPTZ NOT NULL`, `updated_at TIMESTAMPTZ NOT NULL`, `deleted_at TIMESTAMPTZ`.
   - Indexes: `idx_users_email`, `idx_users_supabase_uid`.

#### Migration `002_profiles`
2. **`user_profiles`** *(mở rộng ảnh đại diện tại `008_profile_avatar` & cây ngành nghề 3 cấp tại `009_career_taxonomy`)*
   - `id UUID PK`, `user_id UUID UNIQUE NOT NULL FK -> users(id) ON DELETE CASCADE`, `title VARCHAR(200)`, `current_role VARCHAR(120)`, `target_role VARCHAR(120)`, `location VARCHAR(120)`, `bio TEXT`, `linkedin_url VARCHAR(500)`, `github_url VARCHAR(500)`, `avatar_url VARCHAR(500)`, `avatar_object_key VARCHAR(500)`, `industry_group_code VARCHAR(64)`, `industry_sector_code VARCHAR(64)`, `specialization_code VARCHAR(64)`, `completeness_score SMALLINT NOT NULL DEFAULT 0`, `created_at TIMESTAMPTZ NOT NULL`, `updated_at TIMESTAMPTZ NOT NULL`.
   - Partial Index: `idx_user_profiles_taxonomy (industry_group_code, industry_sector_code, specialization_code) WHERE specialization_code IS NOT NULL`.
3. **`experiences`**
   - `id UUID PK`, `user_id UUID NOT NULL FK -> users(id) ON DELETE CASCADE`, `company VARCHAR(150) NOT NULL`, `position VARCHAR(150) NOT NULL`, `start_date DATE NOT NULL`, `end_date DATE`, `is_current BOOLEAN NOT NULL DEFAULT FALSE`, `description TEXT`, `sort_order SMALLINT NOT NULL DEFAULT 0`, `created_at TIMESTAMPTZ NOT NULL`, `updated_at TIMESTAMPTZ NOT NULL`.
   - Index: `idx_experiences_user_id (user_id, start_date DESC)`.
4. **`educations`**
   - `id UUID PK`, `user_id UUID NOT NULL FK -> users(id) ON DELETE CASCADE`, `institution VARCHAR(200) NOT NULL`, `degree VARCHAR(120) NOT NULL`, `field_of_study VARCHAR(150)`, `start_year SMALLINT`, `end_year SMALLINT`, `created_at TIMESTAMPTZ NOT NULL`, `updated_at TIMESTAMPTZ NOT NULL`.
   - Index: `idx_educations_user_id (user_id)`.
5. **`certifications`**
   - `id UUID PK`, `user_id UUID NOT NULL FK -> users(id) ON DELETE CASCADE`, `name VARCHAR(200) NOT NULL`, `issuer VARCHAR(150) NOT NULL`, `issue_date DATE`, `expiry_date DATE`, `credential_url VARCHAR(500)`, `created_at TIMESTAMPTZ NOT NULL`, `updated_at TIMESTAMPTZ NOT NULL`.
   - Index: `idx_certifications_user_id (user_id)`.
6. **`skills`**
   - `id UUID PK`, `name VARCHAR(100) UNIQUE NOT NULL`, `normalized_name VARCHAR(100) UNIQUE NOT NULL`, `category VARCHAR(64)`, `created_at TIMESTAMPTZ NOT NULL`.
   - Index: `idx_skills_normalized_name`.
7. **`user_skills`**
   - `id UUID PK`, `user_id UUID NOT NULL FK -> users(id) ON DELETE CASCADE`, `skill_id UUID NOT NULL FK -> skills(id) ON DELETE CASCADE`, `proficiency VARCHAR(20) NOT NULL` (`beginner` | `intermediate` | `advanced` | `expert`), `years_of_experience NUMERIC(4,1) NOT NULL DEFAULT 0`, `created_at TIMESTAMPTZ NOT NULL`, `updated_at TIMESTAMPTZ NOT NULL`.
   - Constraints & Index: `UNIQUE (user_id, skill_id)`, `idx_user_skills_user_id`.

#### Migration `003_resume`
8. **`resumes`**
   - `id UUID PK`, `user_id UUID NOT NULL FK -> users(id) ON DELETE CASCADE`, `file_name VARCHAR(255) NOT NULL`, `file_url VARCHAR(500) NOT NULL`, `r2_object_key VARCHAR(500) NOT NULL`, `mime_type VARCHAR(120) NOT NULL`, `file_size_bytes INTEGER NOT NULL`, `parsed_text TEXT`, `parsed_sections JSONB NOT NULL DEFAULT '{}'`, `parse_status VARCHAR(24) NOT NULL DEFAULT 'pending'` (`pending` | `parsed` | `failed`), `created_at TIMESTAMPTZ NOT NULL`, `updated_at TIMESTAMPTZ NOT NULL`, `deleted_at TIMESTAMPTZ`.
   - Index: `idx_resumes_user_created (user_id, created_at DESC)`.
9. **`resume_analysis`**
   - `id UUID PK`, `resume_id UUID NOT NULL FK -> resumes(id) ON DELETE CASCADE`, `user_id UUID NOT NULL FK -> users(id) ON DELETE CASCADE`, `target_role VARCHAR(120)`, `ats_score SMALLINT NOT NULL CHECK (ats_score BETWEEN 0 AND 100)`, `score_breakdown JSONB NOT NULL`, `summary TEXT NOT NULL`, `extracted_skills JSONB NOT NULL DEFAULT '[]'`, `strengths JSONB NOT NULL DEFAULT '[]'`, `weaknesses JSONB NOT NULL DEFAULT '[]'`, `recommendations JSONB NOT NULL DEFAULT '[]'`, `model_used VARCHAR(64) NOT NULL`, `created_at TIMESTAMPTZ NOT NULL`.
   - Indexes: `idx_resume_analysis_resume_id`, `idx_resume_analysis_user_created (user_id, created_at DESC)`.

#### Migration `004_portfolio` *(mở rộng tách biệt VI/EN tại `010_portfolio_language`)*
10. **`portfolios`**
    - `id UUID PK`, `user_id UUID NOT NULL FK -> users(id) ON DELETE CASCADE`, `resume_id UUID FK -> resumes(id) ON DELETE SET NULL`, `language VARCHAR(8) NOT NULL DEFAULT 'vi' CHECK (language IN ('vi', 'en'))`, `template VARCHAR(32) NOT NULL` (`it_professional` | `data_analyst` | `engineer` | `manager`), `slug VARCHAR(120) UNIQUE NOT NULL`, `portfolio_url VARCHAR(500) NOT NULL`, `pdf_url VARCHAR(500)`, `qr_url VARCHAR(500)`, `content JSONB NOT NULL`, `is_published BOOLEAN NOT NULL DEFAULT TRUE`, `model_used VARCHAR(64) NOT NULL`, `created_at TIMESTAMPTZ NOT NULL`, `updated_at TIMESTAMPTZ NOT NULL`, `deleted_at TIMESTAMPTZ`.
    - Indexes: `idx_portfolios_slug` (UNIQUE), `idx_portfolios_user_id`, `uq_portfolios_user_language (user_id, language) WHERE deleted_at IS NULL` (UNIQUE).

#### Migration `005_career`
11. **`career_roadmaps`**
    - `id UUID PK`, `user_id UUID NOT NULL FK -> users(id) ON DELETE CASCADE`, `resume_id UUID FK -> resumes(id) ON DELETE SET NULL`, `current_role VARCHAR(120) NOT NULL`, `target_role VARCHAR(120) NOT NULL`, `duration_months SMALLINT NOT NULL DEFAULT 12`, `roadmap JSONB NOT NULL`, `certification_suggestions JSONB NOT NULL DEFAULT '[]'`, `model_used VARCHAR(64) NOT NULL`, `created_at TIMESTAMPTZ NOT NULL`, `updated_at TIMESTAMPTZ NOT NULL`.
    - Index: `idx_career_roadmaps_user_created (user_id, created_at DESC)`.
12. **`skill_gaps`**
    - `id UUID PK`, `user_id UUID NOT NULL FK -> users(id) ON DELETE CASCADE`, `roadmap_id UUID FK -> career_roadmaps(id) ON DELETE SET NULL`, `current_role VARCHAR(120) NOT NULL`, `target_role VARCHAR(120) NOT NULL`, `readiness_score SMALLINT NOT NULL CHECK (readiness_score BETWEEN 0 AND 100)`, `matched_skills JSONB NOT NULL DEFAULT '[]'`, `missing_skills JSONB NOT NULL DEFAULT '[]'`, `certification_suggestions JSONB NOT NULL DEFAULT '[]'`, `model_used VARCHAR(64) NOT NULL`, `created_at TIMESTAMPTZ NOT NULL`.
    - Index: `idx_skill_gaps_user_created (user_id, created_at DESC)`.

#### Migration `006_subscription`
13. **`subscriptions`**
    - `id UUID PK`, `user_id UUID UNIQUE NOT NULL FK -> users(id) ON DELETE CASCADE`, `plan VARCHAR(20) NOT NULL DEFAULT 'free'` (`free` | `premium`), `status VARCHAR(20) NOT NULL DEFAULT 'active'` (`active` | `past_due` | `canceled` | `expired`), `ai_quota_limit INTEGER DEFAULT 5` (`NULL` khi là `premium`), `started_at TIMESTAMPTZ NOT NULL`, `expires_at TIMESTAMPTZ`, `created_at TIMESTAMPTZ NOT NULL`, `updated_at TIMESTAMPTZ NOT NULL`.
    - Index: `idx_subscriptions_status_expires (status, expires_at)`.
14. **`payments`**
    - `id UUID PK`, `user_id UUID NOT NULL FK -> users(id) ON DELETE CASCADE`, `subscription_id UUID NOT NULL FK -> subscriptions(id) ON DELETE CASCADE`, `gateway VARCHAR(20) NOT NULL` (`vnpay` | `momo`), `transaction_id VARCHAR(128) UNIQUE`, `idempotency_key VARCHAR(128) UNIQUE NOT NULL`, `amount INTEGER NOT NULL`, `currency VARCHAR(3) NOT NULL DEFAULT 'VND'`, `status VARCHAR(24) NOT NULL DEFAULT 'pending'` (`pending` | `succeeded` | `failed` | `refunded`), `retry_count SMALLINT NOT NULL DEFAULT 0`, `raw_payload JSONB NOT NULL DEFAULT '{}'`, `paid_at TIMESTAMPTZ`, `created_at TIMESTAMPTZ NOT NULL`, `updated_at TIMESTAMPTZ NOT NULL`.
    - Indexes: `idx_payments_user_created (user_id, created_at DESC)`, `idx_payments_transaction_id`.

#### Migration `007_audit`
15. **`ai_usage_logs`**
    - `id UUID PK`, `user_id UUID NOT NULL FK -> users(id) ON DELETE CASCADE`, `feature VARCHAR(48) NOT NULL`, `provider VARCHAR(32) NOT NULL`, `model VARCHAR(64) NOT NULL`, `fallback_used BOOLEAN NOT NULL DEFAULT FALSE`, `tokens INTEGER NOT NULL DEFAULT 0`, `prompt_tokens INTEGER NOT NULL DEFAULT 0`, `completion_tokens INTEGER NOT NULL DEFAULT 0`, `cost NUMERIC(10,6) NOT NULL DEFAULT 0`, `latency_ms INTEGER NOT NULL`, `status VARCHAR(24) NOT NULL` (`succeeded` | `failed`), `billing_month CHAR(7) NOT NULL` (`YYYY-MM`), `error_code VARCHAR(64)`, `created_at TIMESTAMPTZ NOT NULL`.
    - Indexes: `idx_ai_usage_user_month_status (user_id, billing_month, status)` *(phục vụ kiểm tra AI Quota tốc độ O(log n))*, `idx_ai_usage_created (created_at DESC)`.
16. **`audit_logs`**
    - `id UUID PK`, `user_id UUID FK -> users(id) ON DELETE SET NULL`, `action VARCHAR(80) NOT NULL` (vd: `auth.login`, `payment.succeeded`, `subscription.upgraded`, `portfolio.published`, `resume.jd_suggestion_synced`), `resource_type VARCHAR(48) NOT NULL`, `resource_id UUID`, `ip_address INET`, `user_agent VARCHAR(300)`, `metadata JSONB NOT NULL DEFAULT '{}'`, `created_at TIMESTAMPTZ NOT NULL`.
    - Indexes: `idx_audit_logs_user_created (user_id, created_at DESC)`, `idx_audit_logs_action_created (action, created_at DESC)`.

#### Migration `013_resume_jd_matches` *(P8.13 — 2 bảng lưu lịch sử chấm JD & đồng bộ Hồ sơ)*
31. **`resume_jd_matches`**
    - `id UUID PK`, `user_id UUID NOT NULL FK -> users(id) ON DELETE CASCADE`, `resume_id UUID NOT NULL FK -> resumes(id) ON DELETE CASCADE`, `job_title VARCHAR(160)`, `job_description TEXT NOT NULL`, `language VARCHAR(8) NOT NULL DEFAULT 'vi'`, `match_score SMALLINT NOT NULL CHECK (match_score BETWEEN 0 AND 100)`, `summary TEXT NOT NULL`, `matched_keywords JSONB NOT NULL DEFAULT '[]'`, `missing_keywords JSONB NOT NULL DEFAULT '[]'`, `model_used VARCHAR(64) NOT NULL`, `latency_ms INTEGER NOT NULL DEFAULT 0`, `created_at TIMESTAMPTZ NOT NULL`, `updated_at TIMESTAMPTZ NOT NULL`, `deleted_at TIMESTAMPTZ`.
    - Indexes: `idx_resume_jd_matches_resume_created (resume_id, created_at)`, `idx_resume_jd_matches_user_created (user_id, created_at)`.
32. **`resume_jd_suggestions`**
    - `id UUID PK`, `match_id UUID NOT NULL FK -> resume_jd_matches(id) ON DELETE CASCADE`, `user_id UUID NOT NULL FK -> users(id) ON DELETE CASCADE`, `sort_order SMALLINT NOT NULL DEFAULT 0`, `section VARCHAR(80) NOT NULL`, `current_excerpt TEXT NOT NULL`, `suggested_rewrite TEXT NOT NULL`, `reason TEXT NOT NULL`, `target_profile_section VARCHAR(24)` (`summary` | `experience`), `target_item_id UUID`, `target_label VARCHAR(320)`, `sync_status VARCHAR(16) NOT NULL DEFAULT 'unsynced' CHECK (sync_status IN ('unsynced', 'synced'))`, `sync_mode VARCHAR(16)` (`replace` | `append`), `synced_at TIMESTAMPTZ`, `created_at TIMESTAMPTZ NOT NULL`, `updated_at TIMESTAMPTZ NOT NULL`, `deleted_at TIMESTAMPTZ`.
    - Index: `idx_resume_jd_suggestions_match (match_id, sort_order)`.

---

## 6. Bảo mật, Vận hành & Khôi phục thảm họa (Security & Operations)

### 6.1 Kiến trúc Bảo mật (Security By Design — OWASP Top 10)
- **Authentication & Authorization:** Xác thực JWT chữ ký **Supabase ES256 JWKS** (`pyjwt[crypto]`, kèm fallback HS256 cho dev/test) tại FastAPI Dependency; kiểm tra quyền sở hữu tài nguyên (IDOR protection: luôn filter `WHERE id = :id AND user_id = :current_user_id`); bật **Row Level Security (RLS)** trên các bảng `public` (32 bảng nghiệp vụ: 16 MVP + 14 Growth v2.1 + 2 P8.13 JD Match, cùng `alembic_version`) trên Supabase Cloud.
- **Database Resilience & CORS Safety:** Chuẩn hóa `DATABASE_URL` sang `postgresql+asyncpg://` + TLS SSL (`database.py`), hỗ trợ Supabase IPv4 Session Pooler, escape `%` -> `%%` trong `alembic/env.py`; xử lý `SQLAlchemyError`/`OSError` bằng HTTP `503 DATABASE_UNAVAILABLE` trong chuỗi CORS middleware (`exceptions.py`).
- **Password & Secrets:** Hashing ủy thác cho Supabase Auth (bcrypt/Argon2); cấm tuyệt đối hardcode secrets; quản lý qua `.env` nạp bằng Pydantic `BaseSettings`, file `.env`, `backend/.env`, `frontend/.env.local` và `backend/.local_storage/` nằm trong `.gitignore`.
- **Rate Limiting (Redis / Upstash TLS Sliding Window):**
  - Auth endpoints (`/auth/login`, `/auth/register`, `/auth/forgot-password`): `10 req / phút / IP`.
  - General API: `120 req / phút / user`.
  - AI endpoints: `10 req / phút / user` (fair-use ngay cả với Premium).
  - Tự động hỗ trợ `rediss://` (Upstash TLS) và bỏ qua an toàn khi Redis offline ở môi trường `development`.
- **Input & File Security:** Validate 100% đầu vào bằng **Zod** (Frontend) và **Pydantic v2** (Backend); kiểm tra magic bytes của file PDF/DOCX trước khi lưu R2; xác thực ảnh đại diện bằng `Pillow` (`verify()` chỉ cho phép JPEG/PNG/WebP ≤ 5MB, từ chối SVG/HTML trả `422`, cắt vuông `512×512` và loại bỏ toàn bộ EXIF/GPS); tạo tên file UUID ngẫu nhiên trên R2 và kiểm tra `Path.is_relative_to()` cho local dev fallback để chống Path Traversal.
- **Transport & Headers:** Bắt buộc **TLS 1.3** (Cloudflare Full Strict); cấu hình CORS whitelist đúng domain frontend; Security Headers (`HSTS`, `X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY`, `CSP`).
- **Payment Integrity & 4-Tier Entitlement Enforcement (P8.7):** Xác thực chữ ký HMAC-SHA512 (VNPay) / HMAC-SHA256 (MoMo), xác minh chính xác số tiền theo gói (`49000` / `99000` / `299000` VND), dùng `idempotency_key` + `SELECT ... FOR UPDATE` chống cộng trùng, Celery retry tối đa 5 lần khi lỗi mạng và ghi log 100% vào `audit_logs`. Toàn bộ 14 cờ quyền lợi (`EntitlementsSummary`) được định nghĩa duy nhất tại `subscription/quota.py` (`get_tier_entitlements` + `require_entitlement`), thực thi nhất quán HTTP `402` (`AI_QUOTA_EXCEEDED`, `FEATURE_REQUIRES_PREMIUM`, `FEATURE_REQUIRES_PROFESSIONAL`) trên `portfolio`, `interview`, `salary`, `linkedin`, `learning`, và `analytics`.

### 6.2 Môi trường triển khai, Backup, Rollback & DR (Runbook v1.0)
- **Môi trường:**
  - `DEV (Cách A — Docker Compose)`: Local **Docker Compose** (đầy đủ Postgres 16, Redis, Qdrant, Ollama, Backend, Celery, Frontend).
  - `DEV (Cách B — Cloud-Dev không cần Docker)`: Chạy trực tiếp `uvicorn` + `next dev` kết nối **Supabase Cloud** (`ap-southeast-1`, IPv4 Session Pooler + ES256 JWKS + RLS), ít nhất 1 AI key (vd: `GEMINI_API_KEY` dùng `gemini-3.5-flash-lite` + retry `503/429`), cờ `AI_QUOTA_ENFORCED=false` (chỉ có hiệu lực khi `APP_ENV=development` để test AI không giới hạn; UAT/PROD luôn bật bắt buộc) và dev storage fallback `.local_storage/`.
  - `UAT`: **Hetzner VPS** (Staging) tách biệt DB & VNPay/MoMo Sandbox.
  - `PROD`: **Cloudflare CDN + Hetzner VPS + PostgreSQL 16 + Redis + Qdrant + Cloudflare R2**.
- **CI/CD (GitHub Actions):** `Feature Branch -> Pull Request -> Code Review & Automated CI (Lint, Typecheck, Pytest, Migration check) -> Merge to main -> Build & Push Docker Image (commit SHA tag) -> SSH Rolling Deploy to Hetzner VPS`.
- **Backup Policy:**
  - PostgreSQL: Cronjob `backup_db.sh` chạy lúc `02:00 UTC` hàng ngày (`pg_dump --format=custom`), mã hóa AES-256, đẩy lên bucket R2 riêng, **lưu giữ 7 ngày gần nhất**.
  - Cloudflare R2: Bật **Bucket Versioning** để khôi phục file CV/PDF/QR bị ghi đè hoặc xóa nhầm.
- **Rollback Strategy:**
  - App Rollback: Re-tag và restart container về Docker Image SHA ổn định trước đó (`docker compose up -d`).
  - DB Rollback: Chạy `alembic downgrade -1` (mọi migration bắt buộc có hàm `downgrade()` kiểm thử được).
- **Disaster Recovery (DR):**
  - **RPO (Recovery Point Objective): ≤ 24 giờ** (căn cứ bản backup PostgreSQL hàng ngày).
  - **RTO (Recovery Time Objective): ≤ 4 giờ** (khởi tạo Hetzner VPS mới, kéo Docker images, chạy `restore_db.sh` từ R2, trỏ lại DNS Cloudflare).


---
# PHỤ LỤC CR-CP-001: Enterprise Control Panel (đã được Product Owner phê duyệt chủ trương)

**Phiên bản tài liệu:** 1.2-CP | **Trạng thái:** Approved for design/implementation; chưa nghiệm thu kỹ thuật hoặc khóa Production.
**Nguyên tắc:** Nội dung gốc ở trên được bảo toàn. Đây là phần bổ sung có version; không được coi mô tả hiện trạng là bằng chứng source code đã triển khai.
**Nguồn:** PRD.md, ARCHITECTURE.md, UI_UX_SPEC.md, PLAN.md, CAREER_TAXONOMY.md, UAT_AND_DR_RUNBOOK.md; Execution Architecture 14–20.
**Ưu tiên:** CP-1 RBAC/Console/Audit/Flags; CP-2 Plan/Entitlements/Payment; CP-3 AI Governance/Master Data/Analytics. Organization/Recruitment là thiết kế dự phòng, không bật trong P0.
**Giữ nguyên:** API v1, Supabase Auth, Next.js 15, FastAPI Modular Monolith, PostgreSQL 16, migration đến 013, taxonomy 4/14/59, quy trình hồ sơ 5 bước và CV 4 bước, VI/EN.
**Quy trình thay đổi:** Chỉ dùng migration cộng thêm, feature flags mặc định tắt, giữ rollback image và kiểm thử dữ liệu v1; thay đổi giá phải tạo phiên bản mới, không cập nhật ngầm thuê bao hiện hữu.

## CR-CP-001/ARCH: Thiết kế bổ sung
### Bounded contexts
`admin`, `iam`, `catalog`, `entitlements`, `billing`, `payment`, `configuration`, `audit`, `master_data`, `ai_governance`. Các context không gọi DB repository của nhau; gọi application interface.
### API đề xuất `/api/v1/admin` (cần đối chiếu router hiện hữu trước khi tạo)
`GET /me/permissions`; `GET/POST /plans`; `POST /plans/{id}/submit`; `POST /plans/{id}/approve`; `POST /plans/{id}/publish`; `GET/POST /feature-flags`; `GET /audit-logs`; `GET /payment-reconciliations`; `POST /payment-reconciliations/{id}/resolve`. Billing public: `POST /api/v1/billing/orders`, `POST /api/v1/billing/payment-attempts`, `GET /api/v1/billing/orders/{id}`. Webhook provider có endpoint riêng không dùng JWT, bắt buộc chữ ký.
### RBAC
`role_assignments(subject_id, role_code, scope_type, scope_id)`; platform role không tự suy ra quyền đọc PII. API dependency `require_permission(permission, scope)` và kiểm tra ownership ở query. MFA/step-up cho publish giá, refund và phân quyền.
### Payment state machine
Order `draft→pending→paid|expired|cancelled`; PaymentAttempt `initiated→pending→succeeded|failed|refunded|disputed`; không đảo `paid` chỉ vì browser redirect. Webhook: verify raw body/signature → inbox unique(provider,event_id) → transaction lock → check amount/currency/order → update attempt → grant entitlement once → audit.
### Provider adapters
`create_payment`, `query_status`, `verify_webhook`, `refund` (nếu hỗ trợ), `reconcile`. VNPay/MoMo hiện hữu được bọc adapter; VietQR là chỉ dẫn chuyển khoản, không phải xác nhận thanh toán; ZaloPay/Viettel Money chỉ bật sau hợp đồng, sandbox và kiểm tra chữ ký. Không lưu PAN/CVV.
### Migration bổ sung sau 013
Tạo `roles`, `permissions`, `role_permissions`, `role_assignments`, `admin_audit_events`, `config_versions`, `feature_flags`, `plan_versions`, `plan_entitlements`, `orders`, `payment_attempts`, `payment_webhook_inbox`, `reconciliation_items`, `approval_requests`; tên bảng cuối cùng phải đối chiếu schema live để tránh trùng. Unique provider+transaction, order+idempotency; index audit actor/time; FK và CHECK trạng thái.
### Quy trình triển khai
Expand schema → backfill và kiểm tra đối soát → dual-read nếu cần → canary → chuyển nguồn đọc → contract sau ít nhất một release ổn định. Không tự downgrade migration phá dữ liệu.


---
## CR-CP-002: Ưu tiên Vietcombank và chuẩn hóa song ngữ VI/EN
**Trạng thái:** Chủ dự án đã yêu cầu thay đổi; cập nhật đặc tả để triển khai. Không mặc định nhà cung cấp thanh toán đã ký hợp đồng hoặc dịch vụ dịch máy đã đạt QA.

**Chính sách thanh toán:** Ưu tiên **chuyển khoản ngân hàng tới tài khoản Vietcombank của đơn vị vận hành** (số tài khoản, tên người thụ hưởng và thông tin ngân hàng lấy từ cấu hình bảo mật được duyệt; không tự tạo giá trị). Tạo mã tham chiếu duy nhất theo đơn, số tiền cố định và QR chuyển khoản tương thích nếu được ngân hàng/đối tác hỗ trợ. Chỉ chuyển `pending` sang `paid` sau khi có dữ liệu giao dịch đáng tin cậy từ ngân hàng/đối tác đối soát hoặc nhân sự tài chính xác minh theo quy trình hai bước; tuyệt đối không dựa vào ảnh chụp hoặc browser redirect. ZaloPay, Viettel Money, VNPay, MoMo và cổng khác **mặc định tắt**; chỉ kích hoạt từng cổng sau khi có hợp đồng/merchant credentials, sandbox test, xác thực chữ ký, refund/reconciliation, QA và phê duyệt Production.

**Chính sách ngôn ngữ:** Tiếng Việt (`vi`) là ngôn ngữ nhập liệu và nội dung gốc mặc định. Với trường văn bản nghiệp vụ hỗ trợ song ngữ, khi người dùng bấm Lưu: (1) validate và lưu bản tiếng Việt ngay trong giao dịch; (2) tạo `translation_job` cho tiếng Anh (`en`); (3) dịch bất đồng bộ qua AI Gateway hoặc dịch vụ được phê duyệt; (4) kiểm tra schema, placeholder, thuật ngữ, tên riêng, số liệu; (5) lưu bản dịch tiếng Anh gắn với phiên bản nội dung nguồn; (6) khi người dùng sửa tiếng Việt, đánh dấu bản tiếng Anh `stale` và dịch lại. Không tự dịch mã định danh, email, URL, số tiền, mã chứng chỉ hoặc tên riêng.

**Lưu trữ đề xuất:** `localized_content(entity_type, entity_id, field_name, locale, value, source_version, translation_status, reviewed_at, updated_at)` với unique `(entity_type,entity_id,field_name,locale)`; `translation_jobs(id, entity_type, entity_id, source_version, target_locale, status, attempts, error_code, created_at)`; trạng thái `pending|ready|stale|failed|needs_review`. Bản gốc tiếng Việt không bị AI ghi đè. Trường nhạy cảm (CV, lương, dữ liệu cá nhân) không tự động gửi sang dịch vụ bên ngoài nếu chưa có cơ sở xử lý và sự đồng ý phù hợp.

**Hiển thị:** Locale do người dùng chọn và được lưu trong profile/cookie; mọi menu, thông báo, validation, giá, đơn vị, ngày tháng và nội dung động phải theo cùng locale. UI labels dùng i18n dictionaries (`vi.json`, `en.json`), không gửi qua AI mỗi lần render. Nội dung động chỉ hiển thị bản `ready` khớp `source_version`; nếu bản dịch chưa sẵn sàng, hiển thị trạng thái “Đang chuẩn bị bản tiếng Anh” theo locale hoặc thông báo nhất quán, không trộn đoạn tiếng Việt vào giao diện tiếng Anh. Cho phép người dùng xem trước, chỉnh sửa bản dịch và ghi audit; QA kiểm thử chuyển ngôn ngữ không reload mất trạng thái.

**Điều kiện nghiệm thu:** (a) chuyển khoản Vietcombank sai số tiền/nội dung không kích hoạt gói; (b) một giao dịch đối soát lặp không cấp quyền hai lần; (c) cổng khác không xuất hiện khi flag tắt; (d) cập nhật tiếng Việt làm bản dịch cũ mất hiệu lực; (e) UI ở `en` không có nhãn/đoạn nghiệp vụ tiếng Việt; (f) số tiền, mã, tên riêng và ngày tháng được bảo toàn/định dạng đúng; (g) bản dịch lỗi có retry, audit và không mất dữ liệu gốc.


---
## Bổ sung `P9.10` (2026-12-14): Kiến trúc Master Data Taxonomy (`018_taxonomy_master_data`)
- **Database Schema (51 bảng — `018_taxonomy_master_data (head)`):**
  - `taxonomy_nodes`: lưu trữ cây phân cấp 3 cấp (`level IN (1,2,3)`, tự tham chiếu `parent_code -> taxonomy_nodes.code`), `name_vi/en`, `description_vi/en`, `legacy_user_class`, `sort_order`, `is_active`, `version`, `deleted_at`. Seed đủ 77 node chuẩn qua `bootstrap_admin.py`.
  - `taxonomy_aliases`: ánh xạ `old_code (UNIQUE) -> canonical_code` kèm từ khóa `alias_vi/en` phục vụ tìm kiếm nhanh và tương thích mã cũ.
- **Backend Module (`backend/app/modules/taxonomy/`):**
  - `TaxonomyMasterService` kết nối `GET /api/v1/users/career-taxonomy` (đọc động node `is_active=true`, fallback an toàn về hằng số 4/14/59) và nhóm endpoint quản trị `/api/v1/admin/taxonomy/*` (RBAC `master_data:read` / `master_data:write`, ghi `admin_audit_events`).
- **Frontend Data Flow:** `useCareerTaxonomyQuery()` (TanStack Query, `staleTime: 10 phút`, `placeholderData: CAREER_TAXONOMY_TREE`) cung cấp Master Data thống nhất cho toàn bộ ứng dụng.


---

## Cập nhật Kiến trúc Enterprise Phase 10 (2026-12-15 — Commit `cdbec33`)

- **Quy mô thực tế sau Phase 10 (Modular Monolith giữ nguyên 100%):**
  - **Backend API:** **110 API operations / 98 paths** (+6 endpoint mới trên `/api/v1`, **0 breaking changes**):
    1. `GET /api/v1/health/dependencies` — Probe thời gian thực PostgreSQL & Redis.
    2. `POST /api/v1/admin/payment-reconciliations/import-statement` — Nhập sao kê CSV Vietcombank (`payments:reconcile`).
    3. `POST /api/v1/i18n/jobs/{job_id}/retry` — Khởi chạy lại bản dịch lỗi/pending (kiểm tra chủ sở hữu & consent).
    4. `GET /api/v1/admin/ai-ops/summary` — Thống kê AI FinOps theo model/feature & cảnh báo 20%/25% (`ai_governance:read`).
    5. `GET /api/v1/admin/revenue/summary` — Báo cáo doanh thu tách bạch Cash/Recognized/MRR/Refund (`payments:read`).
    6. `GET /api/v1/admin/revenue/export` — Xuất sổ cái tài chính CSV UTF-8 BOM múi giờ `Asia/Ho_Chi_Minh` + UTC (`payments:read`).
  - **Database:** 51 bảng nghiệp vụ (+1 `alembic_version`), Alembic head duy nhất `018_taxonomy_master_data`, 0 destructive migration.
- **Bảo mật & Khả năng chịu lỗi:**
  - `BillingService.approve_reconciliation` dùng `SELECT ... FOR UPDATE` trên `ReconciliationItem` & `Order` + chặn tự duyệt (`SELF_APPROVAL_FORBIDDEN`).
  - `decode_access_token` trích xuất `aal`/`amr`/`mfa_verified_at` từ Supabase JWT và cưỡng chế `iss`/`aud` khi `APP_ENV=production`.
  - Rate Limiting cấu hình động trong `config.py`: Billing `10 đơn/giờ/user`, Admin `120 req/phút/user`.
  - Hợp nhất `quota_ledger.reserve_ai_quota_idempotent` vào FastAPI generator dependency `require_ai_quota` (`SELECT ... FOR UPDATE` trên `subscriptions`, tự `release` khi lỗi, `commit` khi thành công).
  - Non-blocking broker TCP probe (0.15s) trong `i18n/service.py` để không treo event loop khi Redis offline.
- **Observability & Multi-Org Design:**
  - `backend/app/core/metrics.py` xuất các Prometheus counters/gauges (`careeros_dependency_up`, `careeros_payment_reconciliation_mismatch_total`, `careeros_translation_jobs_failed_total`, `careeros_ai_gateway_failures_total`) đồng bộ với 6 alert rules tại `infra/prometheus/alerts.yml`.
  - Thiết kế nền tảng đa tổ chức 8 thực thể (`Organization`, `OrganizationMember`, `OrganizationRole`, `Department`, `Team`, `OrganizationInvitation`, `OrganizationSettings`, `OrganizationAudit`) và mô hình Chủ quyền dữ liệu cá nhân được lưu tại `docs/phase10/P10_ORG_FOUNDATION.md` (Design Only).

---

# PHẦN 3 — UI_UX_SPEC_CP_v1.2.md (UI/UX & Design Specification)

# CareerOS AI — UI/UX & Design System Specification

- **Phiên bản:** MVP 1.0 + Growth v2.1 — Rev P8.13 (Đồng bộ 20 routes song ngữ VI/EN, WCAG 2.1 AA, 5-Step `/profile`, 4-Step `/resume` & JD Sync; căn cứ [01_SRS_CareerOS_AI_v1.0.md](./01_SRS_CareerOS_AI_v1.0.md))
- **Frontend Stack:** Next.js 15 (App Router) + TypeScript (Strict) + Tailwind CSS + Shadcn/UI + Lucide Icons + Custom Typed i18n (`VI | EN`)
- **Triết lý thiết kế:** Precision Career Tech SaaS — Tối giản, độ tương phản rõ ràng, phân cấp thông tin sắc nét, tối ưu hiển thị dữ liệu phức tạp (ATS Score, 12-Month Roadmap, Skill Gap Matrix) cho nhóm kỹ sư và chuyên gia IT.

---

## 1. Design Vibe & Nguyên tắc trải nghiệm

1. **Đáng tin cậy & Kỹ thuật (Technical Clarity):** Giao diện sạch theo chuẩn B2B/Prosumer SaaS hiện đại (tinh gọn như Linear/Vercel), hạn chế màu sặc sỡ gây nhiễu; dùng màu có chủ đích để phân biệt điểm mạnh, lỗ hổng kỹ năng và trạng thái AI.
2. **Minh bạch tiến trình AI (Perceived Speed):** Mọi tác vụ AI (dưới 10 giây) phải có phản hồi tức thì bằng Skeleton kết hợp thanh trạng thái từng bước để người dùng thấy hệ thống đang xử lý thực sự.
3. **Dữ liệu liền mạch (Zero Re-entry):** Kết quả từ CV Analyzer chảy sang User Profile, Career Coach và Portfolio Generator giúp người dùng không phải nhập liệu lặp lại.
4. **Mobile-first, Accessible & Bilingual (`VI | EN`):** Đạt chuẩn tương phản **WCAG 2.1 AA**, vùng chạm tối thiểu `44×44px` trên mobile, hỗ trợ đầy đủ bộ dấu tiếng Việt (`Plus Jakarta Sans` + `JetBrains Mono`) và chuyển đổi mượt mà **Tiếng Việt ↔ English** đồng bộ SSR/CSR không lỗi hydration.

---

## 2. Design Tokens

### 2.1 Bảng màu (Color Palette — Hex)
Hỗ trợ mặc định **Light Mode** sạch sẽ cho công việc và tùy chọn **Dark Mode** qua Tailwind `class` strategy (`dark:`).

| Token | Light Mode Hex | Dark Mode Hex | Vai trò sử dụng |
| :--- | :--- | :--- | :--- |
| `primary` | `#2563EB` | `#3B82F6` | CTA chính, active nav, liên kết, điểm nhấn thương hiệu |
| `primary-hover` | `#1D4ED8` | `#60A5FA` | Trạng thái hover của nút chính |
| `primary-soft` | `#EFF6FF` | `#1E3A8A` | Nền badge highlight, vùng chọn template |
| `secondary` | `#0F172A` | `#F8FAFC` | Tiêu đề trọng tâm, nút phụ độ ưu tiên cao |
| `ai-accent` | `#7C3AED` | `#A78BFA` | Biểu tượng AI Sparkle, nhãn tính năng AI, Premium badge |
| `background` | `#F8FAFC` | `#090D16` | Nền chính toàn trang ứng dụng |
| `surface` | `#FFFFFF` | `#111827` | Nền Card, Modal, Sidebar, Form container |
| `surface-muted` | `#F1F5F9` | `#1E293B` | Nền bảng header, ô input readonly, skeleton base |
| `text-primary` | `#0F172A` | `#F8FAFC` | Văn bản chính, tiêu đề |
| `text-secondary` | `#475569` | `#94A3B8` | Mô tả phụ, nhãn form, metadata |
| `text-muted` | `#64748B` | `#94A3B8` | Placeholder, timestamp, disabled text (WCAG 2.1 AA — P8.9) |
| `border` | `#E2E8F0` | `#1F2937` | Viền card, đường kẻ bảng, divider |
| `success` | `#16A34A` | `#22C55E` | ATS Score ≥ 80, kỹ năng đạt chuẩn, thanh toán thành công |
| `warning` | `#D97706` | `#F59E0B` | ATS Score 60–79, cảnh báo còn 1/5 AI quota, skill gap mức trung bình |
| `error` | `#DC2626` | `#EF4444` | ATS Score < 60, lỗi validation, lỗi hệ thống, hết quota |
| `info` | `#0284C7` | `#38BDF8` | Thông báo hướng dẫn, trạng thái đồng bộ |

### 2.2 Typography
- **Font Sans (UI & Tiếng Việt):** `Plus Jakarta Sans` (fallback `Inter`, `system-ui`, `sans-serif`) qua `next/font/google` với subset `["latin", "vietnamese"]`.
- **Font Mono (Số liệu, ATS Score, URL Slug, Code/Skills):** `JetBrains Mono` qua `next/font/google`.

| Level | Size / Line-height | Weight | Tracking | Ứng dụng |
| :--- | :--- | :--- | :--- | :--- |
| `Display / Hero` | `40px / 48px` (`text-4xl lg:text-5xl`) | `700` | `-0.025em` | Hero Landing Page |
| `H1 (Page Title)` | `28px / 36px` (`text-2xl lg:text-3xl`) | `700` | `-0.02em` | Tiêu đề chính từng trang Dashboard |
| `H2 (Section)` | `20px / 28px` (`text-xl`) | `600` | `-0.015em` | Tiêu đề Card lớn, phân mục |
| `H3 (Card Title)` | `16px / 24px` (`text-base`) | `600` | `-0.01em` | Tiêu đề widget, mục trong Roadmap |
| `Body` | `14px / 22px` (`text-sm`) | `400` | `0` | Nội dung chính trong ứng dụng SaaS |
| `Body Large` | `16px / 26px` (`text-base`) | `400` | `0` | Đoạn mô tả Landing Page, Resume Summary |
| `Caption / Label` | `12px / 16px` (`text-xs`) | `500` | `0.01em` | Badge, table header, helper text |
| `Metric Mono` | `32px / 36px` (`font-mono`) | `700` | `-0.02em` | Điểm ATS Score, giá 99.000đ, Quota counter |

### 2.3 Spacing, Radius & Grid System
- **Base Unit:** `4px` (`space-1` = 4px, `space-2` = 8px, `space-3` = 12px, `space-4` = 16px, `space-6` = 24px, `space-8` = 32px, `space-12` = 48px).
- **Card Padding:** `20px–24px` (`p-5` trên mobile, `p-6` trên desktop).
- **Border Radius:** Input/Button `8px` (`rounded-lg`), Card/Modal `12px` (`rounded-xl`), Badge/Pill `9999px` (`rounded-full`).
- **Layout Grid:**
  - **Marketing (Landing):** Container `max-w-7xl mx-auto px-4 sm:px-6 lg:px-8`, 12 cột.
  - **App Shell (Authenticated):** Fixed Left Sidebar `260px` trên desktop (`lg:w-[260px]`), Collapsible Sheet Drawer trên `< 1024px`, Topbar cao `64px` (`h-16`), Main Content `max-w-7xl mx-auto p-4 md:p-6 lg:p-8`.
- **Breakpoints:** `sm: 640px`, `md: 768px`, `lg: 1024px`, `xl: 1280px`, `2xl: 1536px`.

### 2.4 Quy chuẩn Song ngữ (`VI | EN`) & Ảnh đại diện (`UserAvatar`)
- **Global `LanguageSwitcher` (`VI | EN`):** Hiển thị dạng segmented toggle tại `LandingNavbar`, `AuthSplitShell`, `DashboardShell` (Topbar desktop & Mobile Drawer) và `PublicPortfolioView` (`/p/[slug]`). Lưu trạng thái đồng thời vào cookie `careeros_locale` (đọc SSR tại `app/layout.tsx`) và `localStorage`.
- **Per-Feature `OutputLanguageSelector`:** Bộ chọn radio 2 cột (`🇻🇳 Tiếng Việt (VI)` | `🇬🇧 English (EN)`) mặc định theo ngôn ngữ giao diện nhưng cho phép người dùng chọn độc lập cho từng lần **Phân tích CV** (`/resume`), **Tạo Career Roadmap & Skill Gap** (`/career`), và **Xuất bản Portfolio Website + PDF A4** (`/portfolio`).
- **Unified `UserAvatar` Component:** Component hình tròn đa kích cỡ (`xs | sm | md | lg | xl`, tự fallback về chữ cái đầu họ tên khi chưa có ảnh) hiển thị đồng bộ trên **App Shell Topbar**, **Career Dashboard**, **User Profile (`/profile`)**, **AI Resume Analyzer / Báo cáo CV (`/resume`)**, **AI Portfolio (`/portfolio`)**, **Public Page (`/p/[slug]`)** và được nhúng trực tiếp vào **PDF Portfolio A4**.

---

## 3. Đặc tả Layout chi tiết từng màn hình

### 3.1 Landing Page (`/`)
- **Navbar Sticky:** Logo CareerOS AI, anchor links (`Tính năng` / `Features`, `Đối tượng` / `Who It's For`, `Bảng giá` / `Pricing`), bộ chuyển ngôn ngữ `LanguageSwitcher` (`VI | EN`), nút `Đăng nhập` / `Sign In` (Ghost) & `Dùng thử miễn phí` / `Start Free` (Primary).
- **Hero Section (2 cột desktop):**
  - Trái: Badge `"Nền tảng AI Career đa ngành · 4 Nhóm ngành · 14 Ngành · 59 Chuyên ngành"`, H1 giá trị cốt lõi, mô tả ngắn đa ngành, 2 CTA (`Phân tích CV miễn phí` + `Xem gói Premium 99k`), social proof (5 lượt AI miễn phí, không cần thẻ).
  - Phải: Interactive Preview Card mô phỏng ATS Score `86/100` + Mini 12-Month Roadmap.
- **4-Step Workflow Strip:** `1. Upload Resume` -> `2. AI Analysis (<10s)` -> `3. 12-Month Roadmap` -> `4. Portfolio + PDF + QR`.
- **Target Roles Tabs (`TargetRolesTabs`):** 4 tab tương ứng **4 Nhóm ngành chuẩn** (`Công nghệ & Dữ liệu`, `Kinh doanh, Marketing & Chuỗi cung ứng`, `Kỹ thuật, Sản xuất & Xây dựng`, `Sức khỏe, Giáo dục & Dịch vụ`) hiển thị số lượng ngành/chuyên ngành, bài toán và đầu ra mẫu cho từng nhóm ngành.
- **Pricing Section:** 2 Card đối sánh **Free (0 VNĐ — 5 AI requests/tháng)** và **Premium (99.000 VNĐ/tháng — Không giới hạn, thanh toán VNPay/MoMo)** có nhãn `Phổ biến nhất`.
- **Footer:** Thông tin sản phẩm, Điều khoản, Bảo mật, liên hệ hỗ trợ.

### 3.2 Auth Screens (`/login`, `/register`, `/verify-email`, `/forgot-password`)
- **Layout:** Split Screen trên desktop (Trái 45%: Brand showcase + 3 điểm mạnh + link về trang chủ; Phải 55%: Thanh `LanguageSwitcher` `VI | EN` + Form card tối đa `420px`). Trên mobile hiển thị Logo + `LanguageSwitcher` + Form card.
- **Components Shadcn/UI:** `Card`, `Form`, `Input`, `Button`, `Alert`, `Label`.
- **Chi tiết từng trang:**
  - **Login:** Email, Password (có nút toggle ẩn/hiện icon `Eye`/`EyeOff`), link `Quên mật khẩu?`, nút `Đăng nhập`, link chuyển sang Đăng ký.
  - **Register:** Họ tên, Email, **Bộ chọn Cây ngành nghề chuẩn 3 cấp độ (`CareerTaxonomySelector layout="stacked"`: bắt buộc Cấp 1 Nhóm ngành lớn, Cấp 2 Ngành & Cấp 3 Chuyên ngành phụ thuộc theo nhánh — thay thế hoàn toàn dropdown 5 nhóm IT cũ)**, Mật khẩu + thanh đo độ mạnh mật khẩu real-time, nút `Tạo tài khoản miễn phí`.
  - **Verify Email:** Icon `MailCheck`, hiển thị badge ngành nghề 3 cấp độ vừa đăng ký (nếu có), địa chỉ email vừa đăng ký, nút `Gửi lại email xác thực` có đếm ngược 60s, link quay lại đăng nhập.
  - **Forgot / Reset Password:** Bước 1 nhập email nhận link; Bước 2 (từ token email) nhập mật khẩu mới + xác nhận mật khẩu.

### 3.3 Career Dashboard (`/dashboard`)
- **Header:** Ảnh đại diện `<UserAvatar size="lg" />` (bấm để mở `/profile`) đặt cạnh lời chào cá nhân hóa (`Xin chào, {full_name}` / `Welcome back, {full_name}`), badge phân cấp ngành nghề 3 cấp (`Cấp 1 / Cấp 2 / Cấp 3`, nếu đã chọn) và nút hành động nhanh `Phân tích CV mới` / `Analyze New CV` (`Upload` icon). Topbar của `DashboardShell` hiển thị `<UserAvatar size="xs" />` kèm tên người dùng cạnh nút `VI | EN`. Kết nối đồng thời 5 query dữ liệu thực (`profile`, `subscription`, `resumes`, `career`, `portfolios`).
- **KPI Overview Grid (`DashboardKpiGrid` — 4 cột desktop, 2 cột tablet, 1 cột mobile):**
  1. **Latest ATS Score:** Điểm số font mono thực tế từ bản phân tích CV gần nhất (`82/100`, đổi màu xanh `≥75`, vàng `≥50`, đỏ `<50`), tên file CV + link xem chi tiết `/resume`.
  2. **Lượt dùng AI tháng này:** Hiển thị số lượt **đã dùng** đồng nhất với `QuotaBanner` (`Đã dùng X/5` kèm chú thích `Còn lại Y lượt`; thanh màu đỏ `100%` khi hết `5/5` lượt Miễn phí; `∞` + Badge tím `Premium` khi nâng cấp; hoặc `∞` + Badge xanh `Không giới hạn (Dev)` / `Dev Unlimited` khi tắt quota ở môi trường `development` bằng `AI_QUOTA_ENFORCED=false`). Tự động invalidate và cập nhật ngay sau mỗi lượt AI thành công.
  3. **Lộ trình sự nghiệp (`Career Roadmap`):** Số hành động đã hoàn thành thực tế (`completed/total` kèm nhãn `mốc đã đánh dấu`), `Current Role → Target Role`, badge `Mức độ sẵn sàng X%` có biểu tượng `Info` & tooltip giải thích rõ ràng sự khác biệt giữa tiến độ tích mốc và % kỹ năng Hồ sơ khớp vị trí mục tiêu + link mở `/career`.
  4. **Trạng thái Portfolio:** Badge `Đã xuất bản` (xanh) / `Bản nháp` / `Chưa xuất bản` kèm badge phiên bản ngôn ngữ đã xuất bản (`VI` / `EN`), đường dẫn chuẩn hóa liền mạch `/p/{slug}` (không khoảng trắng thừa), **2 nút chia sẻ nhanh ngay trên thẻ (`Sao chép link` / `Copy Link` kèm toast + `Tải QR` mở `QrCodeDialog` trực tiếp tại Dashboard)** và link quản lý `/portfolio`.
- **Danh sách khởi động nhanh (`Quick Start Checklist`):** 4 bước tiến trình tự động đánh dấu tick xanh theo dữ liệu thực (Đã chấm điểm ATS -> Hồ sơ ≥ 60% -> Đã tạo Lộ trình 12 tháng & Thiếu hụt kỹ năng -> Đã xuất bản Website Portfolio + PDF + Mã QR).
- **Lịch sử & Hoạt động gần đây (`DashboardActivityPanels` — 2 cột):** Hiển thị tối đa 4 CV đã tải/chấm điểm gần nhất và 4 hành động sắp tới của Lộ trình sự nghiệp 12 tháng (tự động đồng bộ dịch tiêu đề & sản phẩm đầu ra theo `[VI]/[EN]` qua `roadmap-i18n.ts`, badge `Q1 · T1` dùng `whitespace-nowrap shrink-0`, và có nút thao tác nhanh **`Tạo nháp tài liệu`** dẫn thẳng tới `/career?draftMilestone={index}`).
- **Smart Bottom CTA:** Không lặp lại nút Portfolio khi đã xuất bản — tự động gợi ý xuất bản ngôn ngữ Portfolio còn thiếu (`VI`/`EN`) hoặc dẫn tới **`Chấm điểm CV theo JD`** (`/resume?tab=jd-match`).

### 3.4 User Profile Builder (`/profile`)
- **Avatar Upload Card (`AvatarUploadCard`):** Đặt ở đầu trang `/profile` hiển thị `<UserAvatar size="xl" />`, nút `Tải ảnh đại diện` / `Đổi ảnh đại diện` (chấp nhận `.jpg`, `.png`, `.webp` ≤ 5 MB, tự động cắt vuông `512×512px` và xóa EXIF/GPS) và nút `Xóa ảnh`; cập nhật cache tức thì trên toàn ứng dụng.
- **Top Summary Bar:** Thanh % hoàn thiện hồ sơ (`Profile Completeness: 75%`), nút `Lưu thay đổi` (Sticky trên mobile).
- **Navigation Tabs (Shadcn `Tabs`):**
  1. **Thông tin cá nhân:** Họ tên, **Bộ chọn Cây ngành nghề chuẩn 3 cấp độ duy nhất (`CareerTaxonomySelector`: Cấp 1 Nhóm ngành lớn → Cấp 2 Ngành nghề → Cấp 3 Chuyên ngành cụ thể, lọc phụ thuộc theo nhánh kèm breadcrumb song ngữ VI/EN và nút xóa chọn — tự đồng bộ ẩn `user_class` tương thích ngược)**, Title (`title`), Current Role, Target Role, Location, Bio, LinkedIn URL, GitHub URL.
  2. **Kinh nghiệm làm việc:** Danh sách thẻ có nút `Thêm kinh nghiệm`, Dialog/Inline form (Công ty, Vị trí `position`, Thời gian, Checkbox `Đang làm việc`, Mô tả thành tựu dạng bullet).
  3. **Học vấn:** Danh sách trường, chuyên ngành, bằng cấp, thời gian.
  4. **Kỹ năng:** Combobox thêm kỹ năng + Select mức độ (`Beginner` / `Intermediate` / `Advanced` / `Expert`) + số năm; hiển thị dạng Tag/Chip phân nhóm.
  5. **Chứng chỉ:** Tên chứng chỉ, đơn vị cấp, ngày cấp/hết hạn, link xác thực.

### 3.5 Phân tích & Tạo CV chuẩn ATS (`/resume`)
- **3 Chế độ làm việc (Mode Switcher ở đầu trang, hỗ trợ `?tab=jd-match` / `?tab=generate`):**
  1. **`Tải lên & Phân tích CV`** (Upload PDF/DOCX & Chấm điểm ATS).
  2. **`Tạo CV chuẩn ATS từ Hồ sơ` (`ProfileCvGeneratorPanel` & `AtsCvPreviewCard`):**
     - **Khối dữ liệu thật từ Hồ sơ:** Hiển thị đếm chính xác số bản ghi Kinh nghiệm, Học vấn, Kỹ năng, Chứng chỉ & badge phân cấp ngành nghề 3 cấp (kèm cảnh báo minh bạch: mục 0 bản ghi sẽ được bỏ qua, tuyệt đối không bịa thêm).
     - **Cấu hình xuất CV:** Ô `Vị trí mục tiêu`, `OutputLanguageSelector` (`🇻🇳 VI` | `🇬🇧 EN` — 100% đơn ngữ), checkbox `Nhúng ảnh đại diện vào CV` (mặc định **TẮT** theo chuẩn ATS quốc tế), nút `Tạo CV chuẩn ATS (PDF + DOCX)`.
     - **Kết quả & Xem trước A4 1 cột:** Thanh hành động gồm badge **`Đã xác thực N dữ kiện thật · Không ảo giác`**, nút **`Tải PDF (A4)`** (1 cột căn lề trái `align="L"`, không giãn khoảng trắng), **`Tải Word (.docx)`**, **`Chấm điểm ATS ngay`** (tự chuyển tab và chạy phân tích ATS trên `resume_id` vừa tạo), lưới **8 Tiêu chí chuẩn máy đọc ATS** (kèm trạng thái chuẩn hóa 100% đơn ngữ từ Zero Mixed-Language Repair Gate) và bản xem trước CV 1 cột sạch ngay trong trình duyệt.
  3. **`Chấm điểm CV theo JD` (`JobMatchPanel`):** Chọn CV hiện có (`CV_ATS_..._EN.pdf`, `CV_ATS_..._VI.pdf`...), nhập chức danh (tùy chọn), dán Mô tả công việc (JD) và chọn ngôn ngữ `VI|EN` -> trả về `%` độ phù hợp, 2 cột **Từ khóa đã khớp** vs **Từ khóa thiếu hụt** và thẻ **Gợi ý sửa từng đoạn trên CV (`Hiện tại → Gợi ý sửa`)** kèm nút sao chép.
- **Trạng thái 1 — Upload, Output Language & History Bar:**
  - **Dropzone Card:** Vùng kéo thả viền nét đứt (`border-dashed`), icon `FileUp`, chấp nhận `.pdf` / `.docx` tối đa `10 MB`. Hiển thị trạng thái upload & trích xuất; xử lý lỗi tường minh qua Toast (không phát sinh unhandled rejection overlay).
  - **Thanh cấu hình phân tích:** Ô nhập `Vị trí mục tiêu (tùy chọn)` + **`OutputLanguageSelector` (`🇻🇳 Tiếng Việt (VI)` | `🇬🇧 English (EN)`)** + nút `Phân tích CV bằng AI`.
  - **Danh sách CV đã tải lên:** Danh sách các file đã tải kèm dung lượng, ngày tải, badge `ATS Score` và nút `Xem lại` / `Phân tích`.
- **Trạng thái 2 — Analysis Result View (Split / Bento Grid):**
  - **Top Hero Card (`AtsScoreCard`):**
    - Trái: Biểu đồ vòng tròn **ATS Score (0–100)** (đỏ `<60`, cam `60-79`, xanh `>=80`) + 4 thanh điểm thành phần (Keywords, Formatting, Impact, Completeness).
    - Phải: Thẻ định danh ứng viên có **`<UserAvatar size="md" />`**, họ tên & vai trò mục tiêu + **Resume Summary** (tóm tắt chuyên nghiệp do AI viết) + nút `Sao chép tóm tắt`. Header card tải CV hiển thị **badge phân cấp ngành nghề 3 cấp độ** cùng `<UserAvatar size="xs" />` liên kết tới `/profile`.
  - **Extracted Skills Card:** Danh sách badge kỹ năng trích xuất từ CV + nút `Đồng bộ vào User Profile`.
  - **2-Column Comparison:**
    - Cột trái (viền xanh nhạt): **Strengths** (Điểm mạnh nổi bật, icon `CheckCircle2`).
    - Cột phải (viền đỏ nhạt): **Weaknesses** (Điểm cần khắc phục, icon `AlertTriangle`).
  - **Actionable Recommendations Card:** Danh sách gợi ý cải thiện theo độ ưu tiên (`High`, `Medium`, `Low`), kèm ví dụ `Trước -> Sau` giúp sửa CV trực tiếp.

### 3.6 AI Career Coach (`/career`)
- **Configuration Card (Cây ngành nghề 3 cấp độ + Vai trò + Ngôn ngữ):**
  - **`CareerTaxonomySelector`:** Tự động nạp nhánh 3 cấp độ từ Hồ sơ cá nhân và cho phép người dùng chọn lại **Cấp 1 (Nhóm ngành lớn) → Cấp 2 (Ngành nghề) → Cấp 3 (Chuyên ngành cụ thể)** cho lộ trình chuyển đổi mục tiêu.
  - Form gồm `Current Role` (auto-fill từ Profile), mũi tên `->`, `Target Role`, bộ chọn **`OutputLanguageSelector` (`VI` | `EN`)**, và nút `Tạo 12-Month Roadmap & Skill Gap` (`Sparkles` icon).
  - **Gợi ý theo nhóm ngành (`CAREER_ROLE_PRESETS`):** Tự động lọc danh sách gợi ý lộ trình theo Nhóm ngành Cấp 1 đang chọn (hoặc hiển thị 4 gợi ý đại diện đủ 4 Nhóm ngành lớn khi chưa lọc); bấm 1 gợi ý sẽ tự điền `Current Role`, `Target Role` và cả 3 cấp mã ngành nghề.
- **Sub-tabs kết quả:**
  1. **12-Month Career Roadmap:**
     - Header hiển thị `Current Role → Target Role`, **badge breadcrumb 3 cấp độ ngành nghề**, thanh tiến độ `completed/12` và tên model AI.
     - Chia rõ 4 Quý (**Q1: Tháng 1–3**, **Q2: Tháng 4–6**, **Q3: Tháng 7–9**, **Q4: Tháng 10–12**) với tối thiểu **12 hành động cụ thể** (Tháng thực hiện, Tiêu đề, Hành động, Deliverable, Checkbox đánh dấu hoàn thành).
  2. **Skill Gap Analysis:**
     - Thanh tổng quan độ phù hợp (`Readiness Score: 0–100%`) kèm **badge ngành nghề 3 cấp độ**.
     - Phân loại **Kỹ năng đã đạt** (Badge xanh) vs **Kỹ năng còn thiếu** (`Current Level → Target Level`, nhãn ưu tiên `High`/`Medium`/`Low`, hành động thực hành cụ thể).
  3. **Certification Suggestions:**
     - Grid 2–3 cột các thẻ chứng chỉ khuyến nghị đúng chuyên ngành (Tên chứng chỉ, Đơn vị cấp, Quý mục tiêu, Độ ưu tiên, Lý do phù hợp).

### 3.7 AI Portfolio Generator (`/portfolio`)
- **Left Control Panel (40% desktop):**
  - **Chọn Template (2×2 Grid Cards):**
    1. `IT Professional` (Sạch, tập trung hệ thống/hạ tầng & uptime)
    2. `Data Analyst` (Tập trung số liệu, KPI, dashboard & tech stack dữ liệu)
    3. `Engineer` (Tập trung kiến trúc, dự án kỹ thuật, GitHub & giải pháp)
    4. `Manager` (Tập trung năng lực lãnh đạo, quy mô team, thành tựu kinh doanh)
  - **2 Tab Phiên bản độc lập (`PortfolioVersionTabs`):** Nằm ngay đầu màn hình `/portfolio`, tách bạch **`🇻🇳 Portfolio Tiếng Việt (VI)`** và **`🇬🇧 English Portfolio (EN)`** kèm badge trạng thái riêng (`Đã xuất bản` / `Chưa tạo`) và preview `/p/{slug}` — chuyển tab sẽ nạp độc lập toàn bộ mẫu giao diện, slug, preview, PDF và mã QR của đúng phiên bản đó (tuyệt đối không lẫn nội dung giữa VI và EN).
  - **Cấu hình Public URL:** Input tiền tố `careeros.ai/p/` + ô nhập `slug` (validate lowercase alphanumeric + hyphen; tự động gợi ý hậu tố `-vi` / `-en` khi bỏ trống để 2 phiên bản không bao giờ ghi đè nhau).
  - **Nút hành động chính:** `Tạo/Cập nhật Portfolio Tiếng Việt bằng AI` hoặc `Tạo/Cập nhật Portfolio Tiếng Anh bằng AI`.
- **Right Live Preview & Export Panel (60% desktop):**
  - **Action Toolbar:**
    - Badge ngôn ngữ xuất bản (`🇻🇳 VI` / `🇬🇧 EN`), nút `Copy URL`, nút `Mở Public Page` (`ExternalLink`), nút `Tải PDF` (`FileDown`), nút `QR Code` (`QrCode` mở `Dialog` hiển thị mã QR lớn + nút tải PNG).
  - **Live Preview Frame:** Khung preview responsive (chuyển đổi chế độ Desktop / Mobile) khóa cứng 100% giao diện & toàn bộ nội dung (`localized_location`, `experiences`, `educations`, `certifications`, `projects`, `badge`) theo đúng ngôn ngữ đang chọn (**Zero Mixed-Language**).
- **Public Portfolio Page (`/p/[slug]`):** Trang độc lập không có App Sidebar, tải nhanh SSR (`cache: "no-store"`), khóa cứng 100% theo `portfolio.language` (gỡ bỏ hoàn toàn nút đổi nhãn giả); khi chủ sở hữu xuất bản đủ cả 2 bản VI và EN sẽ hiển thị liên kết chuyển trang thật (`🇻🇳 Tiếng Việt` → `/p/{vi-slug}` | `🇬🇧 English` → `/p/{en-slug}`), đầy đủ **Hero Header có `<UserAvatar size="xl" />` + badge ngành nghề 3 cấp độ + địa điểm đã dịch**, Highlights, About, Core Skills, Projects, Work Experience, Education, Certifications, nút tải **PDF A4 đơn ngữ (có nhúng ảnh đại diện)** và liên kết LinkedIn/GitHub.

### 3.8 Gói dịch vụ & Thanh toán (`/billing` & Upgrade Modal)
- **Current Plan & Quota Enforcement Banner:** Hiển thị gói hiện tại, badge **`Đang bật kiểm soát hạn mức`** (`AI_QUOTA_ENFORCED=true`), thanh đo lượt dùng AI trong tháng (`X/5` hoặc `Không giới hạn`) và ngày hết hạn gói.
- **Bảng Cơ chế kiểm soát lượt dùng AI:** Minh bạch chi phí `1 lượt / lần` cho từng tác vụ (Phân tích CV/JD Match, Tạo CV ATS, Lộ trình/Thiếu hụt kỹ năng/Nháp tài liệu, Tạo Portfolio) và lịch tự làm mới ngày 01 hàng tháng.
- **3 Thẻ Gói dịch vụ (3 cột desktop):**
  1. **Gói Miễn phí (`0 VNĐ / tháng`):** 5 lượt AI/tháng có kiểm soát hạn mức tự động, Hồ sơ 3 cấp, Portfolio + Mã QR cơ bản.
  2. **Gói Săn việc Ngắn hạn (`49.000 VNĐ / 14 ngày` — `job_hunt_pass`):** Không giới hạn lượt AI suốt 14 ngày cao điểm ứng tuyển (Chấm điểm CV theo JD, Tạo CV ATS PDF+DOCX, Tạo nháp tài liệu lộ trình).
  3. **Gói Premium Tháng (`99.000 VNĐ / 30 ngày` — `monthly_premium`, Khuyên dùng):** Không giới hạn AI trọn tháng + quyền lợi **Portfolio nâng cao** (2 phiên bản VI/EN độc lập, hỗ trợ **Tên miền riêng / Custom Domain** & **Thống kê lượt xem trang & lượt quét mã QR**).
- **Checkout Panel (VNPay & MoMo) & Live Usage Log:**
  - Hiển thị **Nhật ký tiêu hao lượt AI thực tế trong tháng (`recent_ai_usage`)** đối chiếu 1:1 với thanh tiến trình `X/5` (nêu tên tác vụ, model, thời gian, `1 lượt`).
  - Lưới 3 gói đồng bộ trên cả `/billing` và Landing Page (`PricingSection`) + `UpgradePaywallModal`: **Miễn phí (`0đ`)**, **Săn việc Ngắn hạn (`49.000 VNĐ/14 ngày`)**, **Premium Tháng (`99.000 VNĐ/30 ngày`)** — gắn badge `Đang sử dụng` đúng gói hiện tại, cho phép nâng cấp từ `Săn việc Ngắn hạn` lên `Premium Tháng`.
  - Hỗ trợ **Dev Sandbox Confirmation** tại `/billing/result?mode=sandbox` trong môi trường `development` để kiểm thử chuyển đổi giữa 3 gói ngay trên trình duyệt.
  - Trên `/portfolio` (`PortfolioProPanel`) và `/dashboard`: hiển thị khóa/mở thật **2 bản Portfolio VI & EN độc lập**, cấu hình **Tên miền riêng + DNS CNAME**, và **Thống kê lượt xem trang + lượt quét mã QR (`?src=qr`)** cho gói Premium Tháng.
- **Billing History Table:** Danh sách lịch sử giao dịch (`Ngày`, `Cổng thanh toán`, `Gói dịch vụ`, `Số tiền`, `Trạng thái`).

---

## 4. Quy chuẩn trạng thái UX bắt buộc

| Trạng thái | Quy chuẩn triển khai bắt buộc |
| :--- | :--- |
| **Loading Skeleton (CRUD < 2s)** | Dùng Shadcn `Skeleton` giữ nguyên khung layout Card/Table, cấm hiện màn hình trắng hoặc spinner đơn lẻ giữa trang. |
| **AI Processing State (< 10s)** | Dùng **Multi-step Progress Stepper + Animated Skeleton** (ví dụ Resume Analysis: `Bước 1: Đọc cấu trúc CV` -> `Bước 2: Chấm điểm ATS & kỹ năng` -> `Bước 3: Hoàn thiện đề xuất`), hiển thị thông báo trung thực `"Thường mất 4–8 giây"`. |
| **Empty State** | Mọi danh sách rỗng (chưa có CV, chưa có Roadmap, chưa có Portfolio, chưa có lịch sử giao dịch) phải hiển thị Card viền nét đứt gồm: Icon Lucide `40px`, tiêu đề rõ ràng, mô tả lợi ích 1 câu và **1 Primary CTA**. |
| **Error Boundary** | Cài đặt `error.tsx` ở cấp root và cấp `(dashboard)` layout; hiển thị thông báo thân thiện (hỗ trợ VI/EN), nút `Thử lại` (`reset()`) và mã tham chiếu lỗi (Sentry Event ID). |
| **Toast Notification** | Dùng `Sonner` (tích hợp Shadcn) cố định góc dưới phải trên desktop / trên cùng trên mobile; thời gian hiển thị 4 giây (6 giây cho lỗi); dùng cho Save Profile, Upload xong, Copy Link, Lỗi API. |
| **Quota Limit Warning** | **Cảnh báo sớm:** Khi user Free còn `1/5` lượt, hiện Banner màu `warning` ở đầu trang AI. **Chặn hạn mức:** Khi đã dùng `5/5` lượt hoặc API trả HTTP `402`, mở ngay **Upgrade Paywall Modal** giải thích rõ lý do và cho chọn VNPay/MoMo trong 1 cú bấm. |
| **Mobile-first Responsive** | Dưới `1024px`: Sidebar thu gọn thành Hamburger Drawer (`Sheet`); các bảng dữ liệu (History, Billing, Skill Gap) tự chuyển thành danh sách Card dọc; thanh hành động chính ghim ở đáy màn hình khi cần. |

---

## 5. Giao diện Mở rộng Growth v2.1 (Releases 2.0 – 2.5)
- **Sidebar 2 nhóm (`DashboardShell.tsx`):** *Nền tảng Lõi* (`/dashboard`, `/profile`, `/resume`, `/career`, `/portfolio`) và *Tăng trưởng (Growth v2.1)* (`/interview`, `/salary`, `/learning`, `/analytics`, `/referral`, `/billing`).
- **`/interview` (`InterviewCoachWorkspace`):** Chọn vòng (`HR` / `Technical` / `Leadership` / `Voice`), nút đọc câu hỏi (TTS) & thu âm giọng nói (Web Speech API), thẻ Rubric 4 tiêu chí và thẻ Kế hoạch cải thiện.
- **`/salary` (`SalaryIntelligenceWorkspace`):** 4 thẻ dải lương `Min / Median / P75 / Max` (VNĐ/tháng), danh sách Skill ROI, thẻ Promotion Forecast và chuỗi xu hướng lương + kịch bản đàm phán.
- **`/resume?tab=cover-letter` (`CoverLetterPanel`) & `/profile` (`LinkedInImportCard`):** Tab tạo Thư ứng tuyển AI chuẩn Zero Hallucination + Khối tải LinkedIn PDF/Text và đồng bộ Diff 1-click ngay đầu trang Hồ sơ.
- **`/learning` (`LearningEngineWorkspace`), `/analytics` (`CareerAnalyticsWorkspace`), `/referral` (`ReferralWorkspace`) & `/billing` (4 gói gồm `Professional 299.000 VNĐ/30 ngày`):** Hoàn toàn song ngữ VI/EN, đồng bộ Shadcn/UI và responsive mobile-first.
- **Chuẩn hóa UI 4 Gói Dịch vụ Không Mơ Hồ (P8.7):**
  - `DashboardShell`: Thẻ trạng thái gói hiện tại ở chân Sidebar + badge `Premium` (`/salary`, `/learning`) và `Lite` (`/analytics`) phản ánh đúng quyền lợi tài khoản.
  - Landing Page (`PricingSection` 4 cột) và `/billing` (`BillingWorkspace` + `TierComparisonMatrix` 13 dòng × 4 cột) hiển thị nhất quán từng quyền lợi và nhật ký tiêu hao AI 1:1.
  - `TierFeatureGateCard` & `UpgradePaywallModal` (`requiredTier: "any" | "monthly_premium" | "professional"`) hiển thị rõ ràng ranh giới khóa/mở trên `/interview`, `/salary`, `/profile` (LinkedIn), `/learning`, và `/analytics` (kèm nút xuất Báo cáo Executive `.md` cho gói Professional).
- **Quy trình 5 Bước Hồ sơ Sự nghiệp (`/profile` — P8.10):**
  - `LinkedInImportCard` thu gọn dạng Collapsible Quick-Start Banner trên đầu trang; `ProfileStepperNav` hiển thị 5 bước đánh số `1 → 5` kèm trọng số (`30% / 25% / 15% / 20% / 10%`) và trạng thái khóa tuần tự (*Guided Onboarding*) hoặc mở tự do (*Free-Edit Mode*); `ProfileStepFooter` thống nhất nút `Quay lại`, `Bỏ qua bước này`, `Lưu & Tiếp tục` / `Hoàn tất & Lưu Hồ sơ`; `SkillsTab` có chip gợi ý nhanh (0 lượt AI) theo 4 Nhóm ngành lớn.
  - **P8.11 — Khóa tuần tự & chống mất dữ liệu:** Thẻ Stepper có 5 trạng thái (`Hoàn thành` xanh lá / `Đang thực hiện` xanh dương / `Đã bỏ qua` vàng + icon SkipForward / `Bị khóa` mờ + icon khóa / `Chưa điền`), kèm nhãn `Có thay đổi chưa lưu`. Bấm thẻ bị khóa → Alert vàng giải thích cần hoàn thành bước nào trước. Chuyển bước khi đang có thay đổi chưa lưu → Alert xác nhận 3 nút (*Lưu & Chuyển bước* / *Bỏ thay đổi & Chuyển* / *Ở lại bước hiện tại*). Đầu thẻ nội dung hiển thị `Bước X / 5 · Tên bước` + badge `Bắt buộc`/`Tùy chọn` + 1 dòng hướng dẫn. Guided Mode ẩn phím tắt nhảy tới bước thiếu, thay bằng dòng hướng dẫn hoàn thành tuần tự 1 → 5.
- **Quy trình 4 Bước Phân tích & Tạo CV (`/resume` — P8.12):**
  - `ResumeStepperHeader` đặt đầu trang với 2 thẻ lối vào nhanh (*Chưa có CV? Bước 1* vs *Đã có file CV? Bước 2*) và thanh tiến trình 4 bước (`1. Tạo CV chuẩn ATS` → `2. Tải lên & Chấm ATS` → `3. Chấm theo JD` → `4. Thư ứng tuyển AI`).
  - Toàn bộ ngữ cảnh (`selectedResumeId`, `targetRole`, `outputLanguage`, `jdText`, kết quả phân tích) được đồng bộ xuyên suốt 4 bước và giữ nguyên khi chuyển bước hoặc đổi `VI / EN`. `Lịch sử CV` đánh dấu bản CV `Đang chọn` và cung cấp 4 thao tác 1 chạm (`Xem lại`, `Phân tích`, `Chấm JD`, `Viết thư`).
- **Lịch sử Chấm JD & Đồng bộ vào Hồ sơ (`/resume` Bước 3 — P8.13):**
  - `JobMatchPanel` hiển thị thanh chọn *Lịch sử chấm JD đã lưu* cho CV đang chọn (mặc định tải kết quả gần nhất từ DB, không mất khi reload).
  - Mỗi thẻ gợi ý viết lại hiển thị badge đích Hồ sơ (`Đích Hồ sơ: Kinh nghiệm: ...` hoặc `Tóm tắt chuyên môn`), badge `Đã đồng bộ` + link `Xem trong Hồ sơ →` khi đã áp dụng, giữ nút `Sao chép đoạn sửa` và bổ sung nút `Đồng bộ vào Hồ sơ` mở `JdSyncDialog` (chọn mục đích, chọn chế độ `Thay thế` / `Bổ sung`, xem trước Trước → Sau trước khi xác nhận).


---
# PHỤ LỤC CR-CP-001: Enterprise Control Panel (đã được Product Owner phê duyệt chủ trương)

**Phiên bản tài liệu:** 1.2-CP | **Trạng thái:** Approved for design/implementation; chưa nghiệm thu kỹ thuật hoặc khóa Production.
**Nguyên tắc:** Nội dung gốc ở trên được bảo toàn. Đây là phần bổ sung có version; không được coi mô tả hiện trạng là bằng chứng source code đã triển khai.
**Nguồn:** PRD.md, ARCHITECTURE.md, UI_UX_SPEC.md, PLAN.md, CAREER_TAXONOMY.md, UAT_AND_DR_RUNBOOK.md; Execution Architecture 14–20.
**Ưu tiên:** CP-1 RBAC/Console/Audit/Flags; CP-2 Plan/Entitlements/Payment; CP-3 AI Governance/Master Data/Analytics. Organization/Recruitment là thiết kế dự phòng, không bật trong P0.
**Giữ nguyên:** API v1, Supabase Auth, Next.js 15, FastAPI Modular Monolith, PostgreSQL 16, migration đến 013, taxonomy 4/14/59, quy trình hồ sơ 5 bước và CV 4 bước, VI/EN.
**Quy trình thay đổi:** Chỉ dùng migration cộng thêm, feature flags mặc định tắt, giữ rollback image và kiểm thử dữ liệu v1; thay đổi giá phải tạo phiên bản mới, không cập nhật ngầm thuê bao hiện hữu.

## CR-CP-001/UI: Đặc tả trải nghiệm quản trị
### Cấu trúc điều hướng
`/admin`: Tổng quan, Người dùng & quyền, Gói & quyền lợi, Giao dịch, Đối soát, AI & quota, Cấu hình/feature flags, Danh mục, Audit. Không hiển thị menu chưa có quyền. Tuy nhiên backend vẫn kiểm tra quyền độc lập.
### Tạo gói: wizard 5 bước
1. Thông tin VI/EN, mã gói và loại thanh toán; 2. Giá/thuế/chu kỳ; 3. Quyền lợi/quota; 4. Xem trước đúng giao diện người dùng và tính thử giá; 5. Gửi phê duyệt. Mọi bước autosave draft, báo lỗi ngay tại trường, có hủy và quay lại.
### Màn hình bảng giá
Giữ 4 gói hiện hành, hiển thị giá theo 14/30 ngày, nhãn đang dùng, quyền lợi nổi bật, quota và ngày hết hạn; tránh thuật ngữ “unlimited” khi có fair-use. Mỗi gói có nút hành động duy nhất; mobile xếp dọc, không cuộn ngang.
### Thanh toán
Chọn gói → xem đơn hàng (giá, thời hạn, chính sách) → chọn cổng → thanh toán → trạng thái `Đang xác nhận/Thành công/Thất bại` → lịch sử hóa đơn. Không dùng redirect success làm chứng từ. Chuyển khoản hiển thị số tiền, nội dung định danh, QR, thời hạn và nút “Kiểm tra trạng thái”; không yêu cầu tải ảnh biên lai để tự kích hoạt.
### Quản trị
Danh sách có tìm kiếm/lọc/trang; thao tác nguy hiểm mở modal xác nhận có tóm tắt tác động; phê duyệt hai người; bảng diff giá trị cũ/mới, actor và thời điểm; cảnh báo rõ nếu rollback không khả thi. VI/EN, WCAG 2.1 AA, focus visible, label và lỗi đọc được bởi screen reader.
### Trạng thái thiết kế bắt buộc
Loading, empty, error, forbidden, pending approval, published, archived, gateway unavailable, reconciliation mismatch, quota exceeded, refund pending. QA chụp và kiểm tra từng trạng thái ở 320/768/1440px.


---
## CR-CP-002: Ưu tiên Vietcombank và chuẩn hóa song ngữ VI/EN
**Trạng thái:** Chủ dự án đã yêu cầu thay đổi; cập nhật đặc tả để triển khai. Không mặc định nhà cung cấp thanh toán đã ký hợp đồng hoặc dịch vụ dịch máy đã đạt QA.

**Chính sách thanh toán:** Ưu tiên **chuyển khoản ngân hàng tới tài khoản Vietcombank của đơn vị vận hành** (số tài khoản, tên người thụ hưởng và thông tin ngân hàng lấy từ cấu hình bảo mật được duyệt; không tự tạo giá trị). Tạo mã tham chiếu duy nhất theo đơn, số tiền cố định và QR chuyển khoản tương thích nếu được ngân hàng/đối tác hỗ trợ. Chỉ chuyển `pending` sang `paid` sau khi có dữ liệu giao dịch đáng tin cậy từ ngân hàng/đối tác đối soát hoặc nhân sự tài chính xác minh theo quy trình hai bước; tuyệt đối không dựa vào ảnh chụp hoặc browser redirect. ZaloPay, Viettel Money, VNPay, MoMo và cổng khác **mặc định tắt**; chỉ kích hoạt từng cổng sau khi có hợp đồng/merchant credentials, sandbox test, xác thực chữ ký, refund/reconciliation, QA và phê duyệt Production.

**Chính sách ngôn ngữ:** Tiếng Việt (`vi`) là ngôn ngữ nhập liệu và nội dung gốc mặc định. Với trường văn bản nghiệp vụ hỗ trợ song ngữ, khi người dùng bấm Lưu: (1) validate và lưu bản tiếng Việt ngay trong giao dịch; (2) tạo `translation_job` cho tiếng Anh (`en`); (3) dịch bất đồng bộ qua AI Gateway hoặc dịch vụ được phê duyệt; (4) kiểm tra schema, placeholder, thuật ngữ, tên riêng, số liệu; (5) lưu bản dịch tiếng Anh gắn với phiên bản nội dung nguồn; (6) khi người dùng sửa tiếng Việt, đánh dấu bản tiếng Anh `stale` và dịch lại. Không tự dịch mã định danh, email, URL, số tiền, mã chứng chỉ hoặc tên riêng.

**Lưu trữ đề xuất:** `localized_content(entity_type, entity_id, field_name, locale, value, source_version, translation_status, reviewed_at, updated_at)` với unique `(entity_type,entity_id,field_name,locale)`; `translation_jobs(id, entity_type, entity_id, source_version, target_locale, status, attempts, error_code, created_at)`; trạng thái `pending|ready|stale|failed|needs_review`. Bản gốc tiếng Việt không bị AI ghi đè. Trường nhạy cảm (CV, lương, dữ liệu cá nhân) không tự động gửi sang dịch vụ bên ngoài nếu chưa có cơ sở xử lý và sự đồng ý phù hợp.

**Hiển thị:** Locale do người dùng chọn và được lưu trong profile/cookie; mọi menu, thông báo, validation, giá, đơn vị, ngày tháng và nội dung động phải theo cùng locale. UI labels dùng i18n dictionaries (`vi.json`, `en.json`), không gửi qua AI mỗi lần render. Nội dung động chỉ hiển thị bản `ready` khớp `source_version`; nếu bản dịch chưa sẵn sàng, hiển thị trạng thái “Đang chuẩn bị bản tiếng Anh” theo locale hoặc thông báo nhất quán, không trộn đoạn tiếng Việt vào giao diện tiếng Anh. Cho phép người dùng xem trước, chỉnh sửa bản dịch và ghi audit; QA kiểm thử chuyển ngôn ngữ không reload mất trạng thái.

**Điều kiện nghiệm thu:** (a) chuyển khoản Vietcombank sai số tiền/nội dung không kích hoạt gói; (b) một giao dịch đối soát lặp không cấp quyền hai lần; (c) cổng khác không xuất hiện khi flag tắt; (d) cập nhật tiếng Việt làm bản dịch cũ mất hiệu lực; (e) UI ở `en` không có nhãn/đoạn nghiệp vụ tiếng Việt; (f) số tiền, mã, tên riêng và ngày tháng được bảo toàn/định dạng đúng; (g) bản dịch lỗi có retry, audit và không mất dữ liệu gốc.


---
## Bổ sung `P9.10` (2026-12-14): Đặc tả UI/UX Master Data Ngành nghề (`/admin/taxonomy` & App Selector)
- **Control Panel `/admin/taxonomy` (`AdminTaxonomyView.tsx`):**
  - Bố cục **Master-Detail 2 cột** chuẩn Enterprise SaaS, đạt WCAG 2.1 AA, song ngữ VI/EN:
    - Cột trái: Cây 3 cấp độ mở/đóng (L1 → L2 → L3), ô tìm nhanh theo mã/tên/alias, bộ lọc `Tất cả / Đang hiển thị / Đã ẩn`, badge đếm số hồ sơ đang dùng, nút thêm nhanh `+ L2` / `+ L3`.
    - Cột phải: Inspector & Form CRUD song ngữ VI/EN, mô tả ngắn, `legacy_user_class`, `sort_order`, công tắc Bật/Tắt hiển thị, banner cảnh báo khi `profile_usage_count > 0` (khóa xóa cứng), và khối quản lý Alias.
- **Trang Ứng dụng (`CareerTaxonomySelector.tsx`):**
  - Tích hợp **thanh Tìm nhanh chuyên ngành 1 chạm (VI / EN / Alias)** ngay trên đầu bộ chọn 3 cấp (gõ ≥ 2 ký tự → gợi ý tối đa 6 chuyên ngành → bấm 1 lần tự chọn đủ L1 + L2 + L3).
  - Hiển thị mô tả ngắn chuyên ngành đã chọn và badge `Mã lưu trữ (Lịch sử)` khi mã cũ đã bị ẩn trong Control Panel nhưng vẫn bảo toàn dữ liệu hồ sơ người dùng.


---

## Cập nhật UI/UX Enterprise Phase 10 (2026-12-15 — Commit `cdbec33`)

- **Tổng số trang Frontend:** **31 static pages build sạch** (Next.js 15 App Router, 0 lỗi TypeScript, 0 cảnh báo ESLint), gồm **10 trang Control Panel** phân quyền động trên `AdminShell.tsx`:
  - `/admin` (Tổng quan), `/admin/plans`, `/admin/reconciliations`, `/admin/revenue` *(mới)*, `/admin/ai-ops` *(mới)*, `/admin/taxonomy`, `/admin/flags`, `/admin/configs`, `/admin/users`, `/admin/audit`.
- **Các màn hình & thành phần UI mới bổ sung:**
  1. **AI Operations & FinOps (`/admin/ai-ops` — `AdminAiOpsView.tsx`):** Bộ lọc tháng `YYYY-MM`, banner cảnh báo 3 mức (`ok` / `warning ≥ 20%` / `escalation ≥ 25%`) kèm ghi chú không tự động đổi giá/cắt quyền lợi, 4 thẻ KPI (Requests, Tokens & Cost, Cost/Request & User, Latency avg/p95 + Error/Fallback), và 2 bảng phân bổ theo Model & Feature (hỗ trợ đầy đủ VI/EN).
  2. **Revenue Analytics & Finance Ledger (`/admin/revenue` — `AdminRevenueView.tsx`):** Badge múi giờ `Asia/Ho_Chi_Minh (UTC+7)`, hộp thông báo nguyên tắc kế toán, 4 thẻ KPI (Cash Collected, Recognized Revenue, Recurring MRR loại trừ gói 14 ngày, Refunds & Conversion/Churn), 2 bảng đối soát theo Gói & Cổng thanh toán, và nút tải **Xuất Finance CSV**.
  3. **Nhập sao kê CSV Vietcombank (`/admin/reconciliations` — `AdminReconciliationsView.tsx`):** Bổ sung nút tải file CSV sao kê ngân hàng và banner tổng kết số lượng khớp/lệch/trùng ngay trên giao diện đối soát.
  4. **Quản lý sự đồng ý dịch song ngữ (`/profile` — `BilingualConsentCard.tsx`):** Card giải thích rõ phạm vi dữ liệu nhạy cảm và nút bật/tắt `bilingual_auto_translate_consent` đồng bộ trực tiếp `PATCH /api/v1/i18n/preferences`.
  5. **App Brand Icon (`frontend/src/app/icon.svg`):** Khắc phục triệt để lỗi 404 `/favicon.ico` trên toàn ứng dụng (đã xác minh 0 console error qua Playwright E2E).

---

# PHẦN 4 — PLAN_CP_v1.2.md (Execution Plan & Progress)

# CareerOS AI — Iterative Execution Roadmap (PLAN)

- **Phiên bản:** MVP 1.0 + Growth v2.1 — Rev P8.13 (32 bảng DB `013_resume_jd_matches (head)` · 20 Frontend routes · 84/84 unit tests passed)
- **Nguyên tắc chia nhỏ:** Mỗi task (`- [ ]`) được thiết kế vừa gọn cho **1 phiên làm việc (1 Context Window)** của Google Antigravity Agent, có đầu ra cụ thể và tiêu chí tự kiểm chứng (Self-Verification) rõ ràng để đảm bảo chất lượng mã nguồn cao nhất và không hallucinate.

---

## Phase 1: Infrastructure, Monorepo Setup & Core Config
*Mục tiêu: Dựng khung dự án hoàn chỉnh chạy được local bằng Docker Compose với đầy đủ dịch vụ nền tảng và CI cơ bản.*

- [x] **P1.1 — Khởi tạo Monorepo & Cấu hình chung**
  - *Deliverable:* Tạo cấu trúc thư mục `frontend/`, `backend/`, `infra/`, `docs/`, `.gemini/GEMINI.md`, `.gitignore`, `.env.example` (liệt kê đủ biến Postgres, Redis, Qdrant, Cloudflare R2, Supabase Auth, AI Keys, VNPay/MoMo, Sentry).
  - *Verify:* Cấu trúc thư mục khớp 100% `ARCHITECTURE.md`; không có secret thật trong repo.

- [x] **P1.2 — Khởi tạo Frontend Skeleton (Next.js 15 + Shadcn/UI)**
  - *Deliverable:* Setup Next.js 15 App Router, TypeScript (`strict: true`), Tailwind CSS, Shadcn/UI, Lucide Icons, TanStack Query, Zod, `next/font` (`Plus Jakarta Sans` + `JetBrains Mono`), thiết lập toàn bộ Design Tokens màu sắc trong `globals.css` & `tailwind.config.ts`.
  - *Verify:* `npx tsc --noEmit`, `npm run lint`, `npm run build` pass 100%.

- [x] **P1.3 — Khởi tạo Backend Skeleton (FastAPI Modular Monolith)**
  - *Deliverable:* Setup `pyproject.toml` (FastAPI, SQLAlchemy 2.0 Async, asyncpg, Alembic, Pydantic v2, Celery, Redis, boto3, qdrant-client, ruff, pytest), `app/main.py` với `GET /api/v1/health`, `app/core/config.py`, `database.py`, `exceptions.py`, `rate_limit.py`, cấu trúc thư mục 8 modules.
  - *Verify:* `ruff check .`, `pytest` pass bài test `/api/v1/health`.

- [x] **P1.4 — Docker Compose DEV & Hạ tầng Storage/Vector/Monitoring**
  - *Deliverable:* `infra/docker-compose.dev.yml` (PostgreSQL 16, Redis 7, Qdrant, Ollama, FastAPI, Celery Worker, Next.js), kết nối Cloudflare R2 client (`core/storage.py`), Qdrant + BGE-M3 client (`core/vector.py`), tích hợp Sentry SDK & Prometheus `/metrics` endpoint + cấu hình Grafana cơ bản.
  - *Verify:* `docker compose -f infra/docker-compose.dev.yml up -d` khởi động thành công tất cả service; `/health` và `/metrics` trả HTTP 200.

- [x] **P1.5 — GitHub Actions CI Pipeline**
  - *Deliverable:* Tạo `.github/workflows/ci.yml` tự động chạy cho mọi PR: Frontend (`tsc`, `lint`, `build`) và Backend (`ruff`, `pytest`, kiểm tra Alembic migration).
  - *Verify:* Workflow YAML hợp lệ, các lệnh chạy pass ở local.

---

## Phase 2: Database Migrations (`001`->`007`) & Auth/Profile Module (`SF-01`, `SF-02`)
*Mục tiêu: Hoàn thiện toàn bộ 16 bảng PostgreSQL theo đúng thứ tự DDD v1.0, hoàn tất xác thực người dùng và quản lý hồ sơ.*

- [x] **P2.1 — SQLAlchemy Models & Alembic Migrations `001` đến `004`**
  - *Deliverable:* Khai báo models và viết 4 migration có đủ `upgrade()`/`downgrade()`: `001_users` (`users`), `002_profiles` (`user_profiles`, `experiences`, `educations`, `certifications`, `skills`, `user_skills`), `003_resume` (`resumes`, `resume_analysis`), `004_portfolio` (`portfolios`).
  - *Verify:* Chạy `alembic upgrade head` -> `alembic downgrade base` -> `alembic upgrade head` không lỗi.

- [x] **P2.2 — SQLAlchemy Models & Alembic Migrations `005` đến `007`**
  - *Deliverable:* Khai báo models và viết 3 migration tiếp theo: `005_career` (`career_roadmaps`, `skill_gaps`), `006_subscription` (`subscriptions`, `payments`), `007_audit` (`ai_usage_logs`, `audit_logs`); viết `audit/service.py` dùng chung.
  - *Verify:* Kiểm tra đủ 16 bảng, đủ UUID PK, JSONB, TIMESTAMPTZ UTC, FK và Indexes trong PostgreSQL 16; `upgrade`/`downgrade` pass.

- [x] **P2.3 — Backend SF-01 Authentication (FR-001..FR-005)**
  - *Deliverable:* Tích hợp Supabase Auth vào `modules/auth/` với đầy đủ endpoints `POST /auth/register`, `POST /auth/login`, `POST /auth/refresh`, `POST /auth/logout`, `POST /auth/verify-email`, `POST /auth/forgot-password`, `POST /auth/reset-password`; tự động khởi tạo `user_profiles` và gói `free` trong `subscriptions` khi đăng ký; áp dụng Redis Rate Limiting & ghi `audit_logs`.
  - *Verify:* Unit & Integration tests cho đủ FR-001..FR-005 pass (`pytest`).

- [x] **P2.4 — Frontend SF-01 Auth UI & API Client**
  - *Deliverable:* Xây dựng `src/lib/api-client.ts` (tự động gắn Bearer token + auto-refresh khi 401), middleware bảo vệ route `(dashboard)`, và các màn hình `/login`, `/register`, `/verify-email`, `/forgot-password` validate bằng Zod theo `UI_UX_SPEC.md`.
  - *Verify:* `tsc`, `lint` pass; test trực tiếp luồng đăng ký -> đăng nhập -> refresh -> đăng xuất trên browser.

- [x] **P2.5 — Backend SF-02 User Profile (FR-006..FR-010)**
  - *Deliverable:* Hoàn thiện `GET /api/v1/users/profile` và `PUT /api/v1/users/profile` hỗ trợ cập nhật đồng bộ thông tin cá nhân, `experiences`, `educations`, `skills`/`user_skills`, `certifications`, tự động tính `completeness_score` và chuẩn hóa tên kỹ năng.
  - *Verify:* Integration tests CRUD đầy đủ 5 phần hồ sơ, kiểm tra chống IDOR, response `< 2s`.

- [x] **P2.6 — Frontend SF-02 User Profile Builder**
  - *Deliverable:* Xây dựng màn hình `/profile` gồm Progress Bar hoàn thiện hồ sơ và 5 tab (Thông tin cá nhân, Kinh nghiệm, Học vấn, Kỹ năng, Chứng chỉ) với Shadcn Forms, Zod validation, Toast notification và Empty States.
  - *Verify:* `tsc`, `lint` pass; dữ liệu lưu và hiển thị chính xác sau reload trên cả Desktop và Mobile.

---

## Phase 3: AI Gateway & Core UI Layout
*Mục tiêu: Xây dựng hạ tầng AI Gateway chịu lỗi (Prompt Builder, Router, Fallback, Validator) và bộ khung giao diện Dashboard + Landing Page.*

- [x] **P3.1 — Backend AI Gateway Core (Prompt Builder, Router, Fallback, Validator)**
  - *Deliverable:* Xây dựng `modules/ai_gateway/`:
    - Prompt Builder chuẩn 6 phần (`ROLE`, `CONTEXT`, `TASK`, `CONSTRAINTS`, `OUTPUT_SCHEMA`, `VALIDATION`).
    - Provider Adapters cho `GPT-5`, `Claude`, `Gemini`, `Ollama`.
    - Model Router đúng bảng phân công và cơ chế **Fallback tự động (`GPT-5` lỗi/timeout -> `Claude`)**.
    - Pydantic Output Validator (JSON Output Only) + ghi log vào `ai_usage_logs`.
  - *Verify:* Unit tests mock provider thành công, mock `GPT-5` lỗi chứng minh tự động chuyển sang `Claude` và ghi `fallback_used = true` trong `ai_usage_logs`.

- [x] **P3.2 — Qdrant Vector Seeding & BGE-M3 Embedding Service**
  - *Deliverable:* Triển khai service tạo embedding BGE-M3 và script seed bộ dữ liệu chuẩn kỹ năng (`role_skill_benchmarks`) cho 5 User Classes (`IT Support`, `OT Engineer`, `Data Analyst`, `Engineer`, `IT Manager`) vào Qdrant.
  - *Verify:* Truy vấn semantic search trả về top-K kỹ năng chính xác trong `< 300ms`.

- [x] **P3.3 — Frontend Core App Shell, Shared UX Components & Landing Page**
  - *Deliverable:*
    - Landing Page (`/`) đầy đủ Hero, 4-Step Workflow, 5 User Class Tabs, Pricing Free vs 99k VNĐ.
    - `(dashboard)/layout.tsx` (Sidebar 260px + Mobile Sheet Drawer + Topbar + Quota Indicator + `error.tsx` Error Boundary).
    - Shared UX components: `AiProgressStepper`, `EmptyState`, `QuotaBanner`, `UpgradePaywallModal`.
  - *Verify:* `tsc`, `lint`, `build` pass; kiểm tra responsive Desktop/Mobile và WCAG contrast.

- [x] **P3.4 — Frontend Career Dashboard (`/dashboard`)**
  - *Deliverable:* Màn hình Dashboard tổng hợp 4 KPI Cards (Latest ATS Score, AI Quota Gauge, Career Roadmap Progress, Portfolio Status), Quick Start Checklist cho user mới và Recent Activity.
  - *Verify:* `tsc`, `lint` pass; hiển thị chuẩn cả trạng thái Skeleton, Empty State và có dữ liệu.

---

## Phase 4: Core AI Features (`SF-03`, `SF-04`, `SF-05`)
*Mục tiêu: Hiện thực hóa toàn bộ 3 tính năng AI tạo giá trị cốt lõi bám sát KPI < 10s và 3 kịch bản UAT đầu tiên.*

- [x] **P4.1 — Backend SF-03 Resume Upload & Parser (FR-011, FR-012)**
  - *Deliverable:* `POST /api/v1/resume/upload`, `GET /api/v1/resume`, `GET /api/v1/resume/{id}`; kiểm tra magic bytes PDF/DOCX (`≤ 10MB`), lưu Cloudflare R2, trích xuất text tiếng Việt/Anh bằng `pymupdf` & `python-docx`, lưu bảng `resumes`.
  - *Verify:* Integration tests với file PDF thật, DOCX thật, file quá dung lượng (413) và file giả mạo định dạng (422).

- [x] **P4.2 — Backend SF-03 AI Resume Analyzer (FR-013..FR-015)**
  - *Deliverable:* `POST /api/v1/resume/analyze` đi qua AI Gateway (`GPT-5`, fallback `Claude`), trả về `ats_score` (0–100), `score_breakdown`, `summary`, `extracted_skills`, `strengths`, `weaknesses`, `recommendations`, lưu `resume_analysis`.
  - *Verify:* Output pass strict Pydantic schema; latency `< 10s`; test đủ FR-013..FR-015.

- [x] **P4.3 — Frontend SF-03 AI Resume Analyzer (`/resume`)**
  - *Deliverable:* Dropzone Upload PDF/DOCX, bảng lịch sử CV, `AiProgressStepper`, Bento Grid kết quả (ATS Score Gauge, Summary, Extracted Skills + nút Sync to Profile, Strengths/Weaknesses, Recommendations).
  - *Verify:* `tsc`, `lint` pass; chạy end-to-end kịch bản **UAT-01**.

- [x] **P4.4 — Backend SF-04 AI Career Coach (FR-016..FR-018)**
  - *Deliverable:* `POST /api/v1/career/roadmap` (`GPT-5`, fallback `Claude`, đảm bảo **≥ 12 hành động** phân bổ 12 tháng + Certification Suggestions), `POST /api/v1/career/skill-gap` (`Gemini`, fallback `Claude`, kết hợp Qdrant + BGE-M3), `GET /api/v1/career/roadmap`, cập nhật trạng thái hoàn thành milestone.
  - *Verify:* Validator chặn nếu `< 12` hành động; latency `< 10s`; `pytest` pass đủ FR-016..FR-018.

- [x] **P4.5 — Frontend SF-04 AI Career Coach (`/career`)**
  - *Deliverable:* Form chọn Current Role -> Target Role, giao diện 12-Month Career Roadmap theo 4 Quý có checkbox tiến độ, Skill Gap Matrix (Matched vs Missing + Priority badges), thẻ Certification Suggestions.
  - *Verify:* `tsc`, `lint` pass; chạy end-to-end kịch bản **UAT-02**.

- [x] **P4.6 — Backend SF-05 Portfolio Generator, PDF & QR Code (FR-019..FR-021)**
  - *Deliverable:* `POST /api/v1/portfolio/generate` (`Claude` qua AI Gateway + fallback, hỗ trợ 4 templates: `it_professional`, `data_analyst`, `engineer`, `manager` và tùy chọn `language: "vi" | "en"`), `GET /api/v1/portfolio`, `GET /api/v1/portfolio/public/{slug}` (Public); sinh **PDF Portfolio A4** (`fpdf2` với font Unicode TTF hỗ trợ đầy đủ dấu tiếng Việt & tiêu đề mục VI/EN) và **QR Code** (`qrcode`) lưu lên Cloudflare R2 (hoặc `.local_storage/` ở dev).
  - *Verify:* Integration test tạo đủ 4 templates, kiểm tra file PDF tải mở được không lỗi font cho cả VI & EN, QR Code giải mã đúng Public URL.

- [x] **P4.7 — Frontend SF-05 Portfolio Builder (`/portfolio`) & Public Website (`/p/[slug]`)**
  - *Deliverable:* Màn hình chọn 4 Template, cấu hình slug, Live Preview Desktop/Mobile, nút Copy Public URL, Download PDF, Dialog QR Code + Download PNG; xây dựng trang Public SSR `/p/[slug]` cho cả 4 template.
  - *Verify:* `tsc`, `lint`, `build` pass; mở `/p/[slug]` ở tab ẩn danh load `< 2s`; hoàn tất kịch bản **UAT-03**.

---

## Phase 5: Billing & Quota (`SF-06 Subscription Management`)
*Mục tiêu: Hoàn thiện cơ chế kiếm tiền (Free 5 lượt/tháng vs Premium 99.000 VNĐ/tháng qua VNPay & MoMo), kiểm soát Quota chặt chẽ và bảo đảm độ tin cậy giao dịch.*

- [x] **P5.1 — Backend AI Quota Guard & Subscription Status (FR-022, FR-025)**
  - *Deliverable:* `GET /api/v1/subscription/status` và FastAPI Dependency `require_ai_quota` áp dụng lên toàn bộ AI endpoints (`SF-03`, `SF-04`, `SF-05`). Đếm chính xác lượt thành công trong tháng UTC từ `ai_usage_logs`; chặn Free user tại lượt thứ 6 bằng HTTP `402 Payment Required` (`code: "AI_QUOTA_EXCEEDED"`); cho phép Premium không giới hạn.
  - *Verify:* Integration test chứng minh user Free gọi 5 lượt thành công -> lượt 6 bị chặn HTTP 402; user Premium vượt qua lượt 6 bình thường.

- [x] **P5.2 — Backend VNPay & MoMo Checkout + Webhooks + Retry/Audit (FR-023, FR-024)**
  - *Deliverable:* `POST /api/v1/subscription/checkout`, `POST /api/v1/subscription/webhook/vnpay` (HMAC-SHA512), `POST /api/v1/subscription/webhook/momo` (HMAC-SHA256); xác minh số tiền `99000` VND, chống xử lý trùng (`idempotency_key` + row lock), Celery task retry tối đa 5 lần nếu đồng bộ lỗi, nâng cấp `subscriptions` lên `premium` (30 ngày) và ghi `audit_logs`.
  - *Verify:* Unit & Integration tests với payload mẫu VNPay/MoMo (chữ ký hợp lệ, chữ ký giả bị từ chối 403, gọi webhook lặp 2 lần vẫn idempotent).

- [x] **P5.3 — Frontend Subscription, Checkout & Quota Paywall (`/billing`, `/billing/result`)**
  - *Deliverable:* Trang `/billing` (Plan Comparison Free vs Premium 99k, chọn VNPay/MoMo, Billing History table), trang `/billing/result` (polling trạng thái giao dịch), kết nối `QuotaBanner` (cảnh báo khi còn 1/5) và `UpgradePaywallModal` (tự bật khi nhận HTTP 402).
  - *Verify:* `tsc`, `lint` pass; chạy end-to-end kịch bản **UAT-04** trên sandbox VNPay & MoMo.

---

## Phase 6: QA, Security/Performance Audit (STS v1.0) & Production Deployment (Runbook v1.0)
*Mục tiêu: Kiểm định chất lượng theo STS v1.0, đạt chuẩn bảo mật/chịu tải và triển khai Production sẵn sàng đón 1.000 người dùng đầu tiên.*

- [x] **P6.1 — Automated Test Suite & Security Audit (OWASP Top 10)**
  - *Deliverable:* Đạt độ phủ test cho toàn bộ 6 phân hệ (`SF-01..SF-06`), rà soát và kiểm thử bảo mật: JWT expiry/revocation, IDOR trên mọi resource, Rate Limiting Redis, MIME magic bytes check, CORS whitelist, Security Headers, HMAC webhook verification, không lộ secrets.
  - *Verify:* Toàn bộ `pytest`, `ruff`, `tsc`, `lint` xanh 100%; hoàn tất checklist OWASP Top 10 không còn lỗ hổng Critical/High.

- [x] **P6.2 — Performance & Load Testing (STS v1.0: 100–500 Concurrent Users)**
  - *Deliverable:* Hoàn thiện kịch bản `backend/tests/load/locustfile.py` mô phỏng 100 -> 500 concurrent users trên môi trường UAT (Hetzner VPS); tối ưu DB indexes, connection pool và Redis caching nếu p95 vượt ngưỡng.
  - *Verify:* Báo cáo Load Test đạt chuẩn: **API CRUD < 2s**, **AI Response < 10s**, **Error Rate < 1%**.

- [x] **P6.3 — UAT Sign-off (4 Core Scenarios)**
  - *Deliverable:* Thực thi và ghi biên bản kiểm thử chấp nhận cho 4 kịch bản UAT trên môi trường UAT (`UAT-01 Resume Analysis`, `UAT-02 Career Roadmap & Skill Gap`, `UAT-03 Portfolio Generation`, `UAT-04 Subscription Upgrade`) đại diện đủ 5 User Classes.
  - *Verify:* 100% Acceptance Criteria trong `PRD.md` (FR-001..FR-025) đạt trạng thái Pass.

- [x] **P6.4 — Production Infra, CI/CD Deploy & Monitoring (Hetzner + Cloudflare)**
  - *Deliverable:* `infra/docker-compose.prod.yml`, `.github/workflows/deploy.yml`, cấu hình Cloudflare CDN + WAF + TLS 1.3 Full Strict, dashboard Grafana + alert rules (Availability < 99%, Error Rate > 1%, API p95 > 2s, AI p95 > 10s), kết nối Sentry Production.
  - *Verify:* Pipeline deploy tự động lên Hetzner VPS thành công; truy cập domain production HTTPS hoạt động ổn định.

- [x] **P6.5 — Backup, Rollback & Disaster Recovery Drill (RPO 24h / RTO 4h)**
  - *Deliverable:* Kích hoạt cronjob `infra/scripts/backup_db.sh` (backup PostgreSQL hàng ngày mã hóa lên R2, retention 7 ngày), bật R2 Bucket Versioning, chạy diễn tập thực tế `restore_db.sh` trên instance staging và kiểm thử rollback Docker image + `alembic downgrade`.
  - *Verify:* Khôi phục thành công DB từ bản backup R2 trong thời gian thực tế **< 4 giờ (RTO)**, dữ liệu toàn vẹn khớp điểm backup gần nhất (**RPO ≤ 24h**).

---

## Phase 7: Local Cloud-Dev Stabilization & Live Smoke Testing (Cách B — Supabase Cloud)
*Mục tiêu: Vận hành và kiểm thử thực tế hệ thống trên máy local Windows không cài Docker (dùng Supabase Cloud Free Tier cho PostgreSQL + Auth) và hoàn thiện độ ổn định trước khi chuyển sang UAT.*

- [x] **P7.1 — GitHub Sync & Local Dev Bootstrap**
  - *Deliverable:* Đẩy toàn bộ mã nguồn MVP 1.0 (Phases 1–6) lên repository `https://github.com/kevinad2611/CareerOS_AI.git` (commit `51f5f95`), thiết lập Python venv (`backend/.venv`), Node dependencies (`frontend/node_modules`) và file cấu hình `.env`, `backend/.env`, `frontend/.env.local` (được gitignore).
  - *Verify:* Backend (`uvicorn` cổng `8000`) và Frontend (`next dev` cổng `3000`) khởi chạy ổn định; `/api/v1/health` trả về `200 OK`.

- [x] **P7.2 — Supabase Cloud Database Schema, RLS & ES256 JWKS Auth**
  - *Deliverable:* Triển khai toàn bộ 16 bảng nghiệp vụ + bảng `alembic_version` (stamped `007_audit`) lên Supabase project `CareerOS_AI` (`ap-southeast-1`), bật Row Level Security (RLS) trên toàn bộ 17 bảng `public`, nâng cấp `backend/app/core/security.py` và `backend/pyproject.toml` (`pyjwt[crypto]`) hỗ trợ xác thực JWT **ES256 JWKS** của Supabase (kèm fallback HS256 cho dev/test).
  - *Verify:* Supabase Security Advisor trả về `0` lỗi bảo mật; đăng ký (`POST /api/v1/auth/register`) và đăng nhập (`POST /api/v1/auth/login`) tạo bản ghi thực tế trong bảng `public.users` + `public.user_profiles` thành công.

- [x] **P7.3 — Cloud `DATABASE_URL` Normalization, IPv4 Session Pooler & CORS-Safe DB Error Handling**
  - *Deliverable:* Chuẩn hóa `DATABASE_URL` cho `asyncpg` + TLS SSL trong `backend/app/core/database.py`, cấu hình Supabase IPv4 Session Pooler (tránh lỗi IPv6-only của direct host trên mạng local), escape ký tự `%` -> `%%` cho `ConfigParser` trong `backend/alembic/env.py`, và bổ sung handler `SQLAlchemyError`/`OSError` -> HTTP `503 DATABASE_UNAVAILABLE` (nằm trong CORS middleware) tại `backend/app/core/exceptions.py`.
  - *Verify:* `alembic current` hiển thị `007_audit (head)`; lỗi kết nối DB trả về JSON chuẩn kèm CORS header thay vì lỗi mạng trình duyệt không rõ nguyên nhân.

- [x] **P7.4 — Dev-Safe Storage Fallback (`R2StorageClient`), Rate Limiter & Resume Upload UX Fix**
  - *Deliverable:* Bổ sung fallback lưu tệp cục bộ `backend/.local_storage/` (gitignored, mount `/api/v1/local-assets` chỉ khi `APP_ENV=development`) trong `backend/app/core/storage.py` và `backend/app/main.py` khi chưa cấu hình Cloudflare R2; hỗ trợ Upstash Redis TLS và bỏ qua an toàn khi Redis offline ở dev trong `backend/app/core/rate_limit.py`; bọc `try/catch` cho `uploadMutation.mutateAsync` tại `frontend/src/features/resume/components/ResumeAnalyzerWorkspace.tsx` để loại bỏ cảnh báo unhandled rejection (`1 Issue`) trên Next.js dev overlay.
  - *Verify:* `ruff check .`, `pytest -q`, `npx tsc --noEmit`, `npm run lint` xanh 100%; tải lên CV PDF/DOCX tại `http://localhost:3000/resume` hoạt động mượt không cần R2 ở môi trường dev.

- [x] **P7.5 — AI Provider Keys, Gemini Model Upgrade & Dashboard Live Data Sync**
  - *Deliverable:* Nâng cấp `AIGatewayService` tự động fallback sang bất kỳ provider AI nào đã cấu hình key (`GEMINI_API_KEY` / `OPENAI_API_KEY` / `ANTHROPIC_API_KEY`) kèm mã lỗi tường minh `AI_PROVIDER_NOT_CONFIGURED`; cập nhật `GEMINI_MODEL_PRIMARY=gemini-3.5-flash-lite`; nối đủ 5 query dữ liệu thật cho Dashboard (`CareerDashboard`, `DashboardKpiGrid`, `DashboardActivityPanels`) và tự động invalidate `subscription-status` sau mỗi lượt AI.
  - *Verify:* Live test Gemini trả JSON hợp lệ trong `1.83s`; Dashboard hiển thị đồng nhất ATS Score, AI Quota (`Đã dùng X/5`), Career Roadmap, Portfolio Status và Quick Start Checklist.

- [x] **P7.6 — Full Bilingual Support (Tiếng Việt / English) across UI, CV Analysis, Career Coach & Portfolio/PDF**
  - *Deliverable:* Xây dựng hệ thống i18n chuẩn TypeScript Strict đồng bộ SSR/CSR (`careeros_locale` cookie + `I18nProvider` + `LanguageSwitcher` trên Landing, Auth, Workspace, Public `/p/[slug]`); bổ sung `OutputLanguage (vi|en)` cho Backend (`resume/analyze`, `career/roadmap`, `career/skill-gap`, `portfolio/generate`, `pdf_qr.py`) và bộ chọn `OutputLanguageSelector` độc lập ngay trên form phân tích CV, Career Coach và tạo Portfolio Website + PDF A4.
  - *Verify:* `ruff check .`, `pytest -q`, `npx tsc --noEmit`, `npm run lint`, `npm run build` xanh 100%; chuyển đổi VI ↔ EN tức thì trên toàn bộ 15 routes và xuất được nội dung AI & PDF theo đúng ngôn ngữ đã chọn.

- [x] **P7.7 — Documentation Sync (`PRD`, `UI_UX_SPEC`, `ARCHITECTURE`, `UAT_AND_DR_RUNBOOK`, `PLAN`)**
  - *Deliverable:* Rà soát và đồng bộ 100% 5 tài liệu kỹ thuật trong `docs/` khớp hoàn toàn với mã nguồn hiện tại: song ngữ VI/EN (UI + CV/Career/Portfolio/PDF), Dashboard live data & quota sync, AI Gateway tertiary fallback (`gemini-3.5-flash-lite`), Supabase Cloud ES256 JWKS + RLS + IPv4 Session Pooler, `fpdf2` Unicode PDF, dev-only `.local_storage/` fallback và kết quả nghiệm thu `56/56 pytest` + `15/15` routes build.
  - *Verify:* Không còn sai lệch giữa tài liệu và mã nguồn thực tế (`git diff --stat docs/`).

- [x] **P7.8 — User Avatar Across App, CV Analyzer & Portfolio/PDF (`008_profile_avatar`)**
  - *Deliverable:* Tạo và áp dụng Alembic migration `008_profile_avatar` (`avatar_url`, `avatar_object_key` trên `user_profiles`) lên Supabase Cloud; triển khai xử lý ảnh an toàn `Pillow` (`avatar.py`: JPEG/PNG/WebP ≤ 5MB, cắt vuông `512×512`, xóa EXIF/GPS), endpoints `POST/DELETE /api/v1/users/profile/avatar`, `R2StorageClient.download_bytes()`, nhúng ảnh đại diện trực tiếp vào Header của **PDF Portfolio A4** (`pdf_qr.py`), component `UserAvatar` & `AvatarUploadCard` tích hợp xuyên suốt App Shell Topbar, Career Dashboard, User Profile, AI Resume Analyzer (`AtsScoreCard`), Portfolio Builder và Public `/p/[slug]`, đồng thời đồng bộ đầy đủ 5 tài liệu kỹ thuật trong `docs/`.
  - *Verify:* `alembic current` -> `008_profile_avatar (head)`, `ruff check .` (0 lỗi), `pytest -q` (`56/56 passed`), `tsc --noEmit` (0 lỗi), `npm run lint` (0 lỗi), `npm run build` (`15/15` routes).

- [x] **P7.9 — 3-Level Standard Career Industry Taxonomy (`009_career_taxonomy`)**
  - *Deliverable:* Xây dựng đặc tả cây ngành nghề chuẩn 3 cấp độ (`docs/CAREER_TAXONOMY.md`: **4 Nhóm ngành lớn → 14 Ngành nghề → 59 Chuyên ngành cụ thể**, song ngữ VI/EN); tạo và áp dụng migration `009_career_taxonomy` (`industry_group_code`, `industry_sector_code`, `specialization_code` + partial index trên `user_profiles`) lên Supabase Cloud; triển khai `backend/app/modules/profile/taxonomy.py`, endpoint `GET /api/v1/users/career-taxonomy`, kiểm định phân cấp 3 cấp trong `PUT /api/v1/users/profile`, nạp `career_taxonomy_path` vào AI Gateway context (`Career Coach`, `Portfolio`), component `CareerTaxonomySelector.tsx` trên `/profile`, badge phân cấp trên Dashboard & Portfolio, và đồng bộ toàn bộ 5 tài liệu trong `docs/`.
  - *Verify:* `alembic current` -> `009_career_taxonomy (head)`, `ruff check .` (0 lỗi), `pytest -q` (`57/57 passed`), `tsc --noEmit` (0 lỗi), `npm run lint` (0 lỗi), `npm run build` (`15/15` routes).

- [x] **P7.10 — AI Career Coach 3-Level Taxonomy Upgrade, Gemini 503 Resilience & Dev Quota Toggle**
  - *Deliverable:* Nâng cấp **AI Career Coach (`/career`)** tích hợp trực tiếp `CareerTaxonomySelector`, 12 gợi ý lộ trình chuyển đổi (`presets.ts`) phủ đủ **4 Nhóm ngành lớn** (tự lọc theo Cấp 1, song ngữ VI/EN), truyền `industry_group_code/industry_sector_code/specialization_code` qua `POST /api/v1/career/roadmap` & `/skill-gap`, mở rộng `ROLE_BENCHMARKS` cho đủ 4 Nhóm ngành lớn, hiển thị badge phân cấp trên Roadmap/Skill Gap; bổ sung tự động retry model dự phòng trong `GeminiProvider` khi gặp lỗi quá tải tạm thời `HTTP 503/429`; bổ sung cờ `AI_QUOTA_ENFORCED=false` (chỉ hiệu lực khi `APP_ENV=development`, UI hiện `Dev Unlimited`) và đồng bộ đầy đủ 5 tài liệu kỹ thuật (`PLAN.md`, `ARCHITECTURE.md`, `PRD.md`, `UAT_AND_DR_RUNBOOK.md`, `UI_UX_SPEC.md`).
  - *Verify:* `ruff check .` (0 lỗi), `pytest -q` (`60/60 passed`), `npx tsc --noEmit` (0 lỗi), `npm run lint` (0 lỗi), `npm run build` (`15/15` routes).

- [x] **P7.11 — Independent VI & EN Portfolios with Zero Mixed-Language Guarantee (`010_portfolio_language`)**
  - *Deliverable:* Tạo và áp dụng migration `010_portfolio_language` (`portfolios.language` + `uq_portfolios_user_language (user_id, language) WHERE deleted_at IS NULL`) lên Supabase Cloud; tách độc lập hoàn toàn 2 phiên bản Portfolio Tiếng Việt (`vi`) và Tiếng Anh (`en`) với slug (`-vi` / `-en`), Website URL, PDF A4 và QR Code riêng; nâng cấp `PortfolioContentLLMOutput`, AI Prompt & `pdf_qr.py` dịch 100% toàn bộ Địa điểm (`localized_location`), Kinh nghiệm (`experiences`), Học vấn (`educations`) và Chứng chỉ (`certifications`) kèm luật **Zero Mixed-Language**; bổ sung `PortfolioVersionTabs` trên `/portfolio`, khóa cứng đơn ngữ trên `PortfolioRenderer` & `PublicPortfolioView` (`/p/[slug]` liên kết chéo `alternate_slugs` giữa 2 trang thật), hiển thị badge `VI`/`EN` trên Dashboard và đồng bộ đầy đủ 5 tài liệu kỹ thuật.
  - *Verify:* `alembic current` -> `010_portfolio_language (head)`, `ruff check .` (0 lỗi), `pytest -q` (`60/60 passed`), `npx tsc --noEmit` (0 lỗi), `npm run lint` (0 lỗi), `npm run build` (`15/15` routes).

- [x] **P7.12 — Project-Wide 3-Level Career Taxonomy Unification (Auth, Verify, Profile, Resume & Landing)**
  - *Deliverable:* Đồng bộ **Cây ngành nghề chuẩn 3 cấp độ (`4 → 14 → 59`)** xuyên suốt toàn bộ hệ thống: thay dropdown 5 nhóm IT cũ trên `/register` bằng `CareerTaxonomySelector layout="stacked"` (bắt buộc Cấp 1), mở rộng `POST /api/v1/auth/register` & `POST /api/v1/auth/login` lưu/trả 3 mã taxonomy kèm tự suy diễn `user_class` tương thích ngược (`derive_legacy_user_class`), hiển thị badge ngành nghề trên `/verify-email` và thông điệp đa ngành ở `AuthSplitShell`; gỡ bỏ dropdown 5 nhóm IT trùng lặp trên `/profile` (`PersonalInfoTab`); nạp `career_taxonomy_path` vào AI Prompt đa ngành của `ResumeService` và hiển thị badge ngành trên `/resume`; nâng cấp Landing Page (`/`, `TargetRolesTabs`) sang 4 Nhóm ngành chuẩn (song ngữ VI/EN) và đồng bộ 5 tài liệu cốt lõi.
  - *Verify:* `ruff check .` (0 lỗi), `pytest -q` (`61/61 passed`), `npx tsc --noEmit` (0 lỗi), `npm run lint` (0 lỗi), `npm run build` (`15/15` routes).

- [x] **P7.13 — Zero-Hallucination ATS CV Generator from User Profile (PDF A4 + Word DOCX)**
  - *Deliverable:* Xây dựng động cơ chống ảo giác 3 lớp (`backend/app/modules/resume/cv_builder.py`) và endpoint `POST /api/v1/resume/generate-from-profile` (tái sử dụng bảng `resumes`, không cần migration DB): khóa cứng ngày tháng/liên hệ từ DB theo `source_index`, neo kỹ năng theo `source_index` để dịch chuẩn 100% đơn ngữ (`VI|EN`) mà vẫn chặn kỹ năng bịa đặt, tích hợp **Zero Mixed-Language Repair Gate** (`find_mixed_language_leaks` + tự dịch sửa rò rỉ ngôn ngữ), quét/lọc số liệu ảo, bỏ qua mục trống (`422 PROFILE_DATA_INSUFFICIENT` nếu hồ sơ rỗng), xuất đồng thời **PDF A4 1 cột căn lề trái (`fpdf2`)** và **Word `.docx` (`python-docx`)** chuẩn 8 tiêu chí ATS (ảnh đại diện mặc định TẮT); xây dựng `ProfileCvGeneratorPanel.tsx` & `AtsCvPreviewCard.tsx` trên `/resume` kèm nút tải PDF/DOCX và **Chấm điểm ATS ngay**; đồng bộ đầy đủ 5 tài liệu kỹ thuật.
  - *Verify:* `ruff check .` (0 lỗi), `pytest -q` (`63/63 passed`), `npx tsc --noEmit` (0 lỗi), `npm run lint` (0 lỗi), `npm run build` (`15/15` routes).

- [x] **P7.14 — UI/UX Quick Wins Across All Pages (100% VI System Labels, Badge No-Wrap CSS & Dashboard Portfolio Quick Share)**
  - *Deliverable:* Việt hóa 100% toàn bộ nhãn hệ thống khi ở chế độ `[VI]` xuyên suốt 8 từ điển (`common`, `dashboard`, `profile`, `resume`, `career`, `portfolio`, `billing`, `marketing`) và các component (`BillingWorkspace`, `CareerCoachWorkspace`, `RoadmapTimelineTab`, `DashboardKpiGrid`) — chỉ giữ thuật ngữ kỹ thuật quốc tế bắt buộc (`ATS`, `CV`, `PDF`, `DOCX`, `QR`, `AI`, `VNPay`, `MoMo`); thêm `whitespace-nowrap shrink-0` vào `Badge`, `DashboardActivityPanels` (`Q1 · T1..T12`) và `RoadmapTimelineTab` chống gãy dòng lệch hàng; bổ sung 2 nút **Sao chép link** (`Copy`) và **Tải QR** (mở `QrCodeDialog` trực tiếp) ngay trên thẻ **Trạng thái Portfolio** ở Dashboard; đồng bộ `UI_UX_SPEC.md` và `PLAN.md`.
  - *Verify:* `npx tsc --noEmit` (0 lỗi), `npm run lint` (0 lỗi), `npm run build` (`15/15` routes) và xác minh live `http://localhost:3000/dashboard`.

- [x] **P7.15 — Dashboard Clarity, Bilingual Roadmap Actionability, CV-vs-JD Matching & Structured Billing/Quota Control**
  - *Deliverable:* (1) Dashboard: chuẩn hóa `/p/{slug}` không khoảng trắng thừa, giải thích & tooltip phân biệt `12/12` mốc lộ trình vs `Mức độ sẵn sàng %`, thay banner Portfolio trùng lặp ở cuối trang bằng gợi ý hành động tiếp theo thông minh (`JD Match` / phiên bản ngôn ngữ còn thiếu); (2) Đồng bộ dịch song ngữ VI/EN cho tiêu đề & sản phẩm đầu ra các mốc lộ trình (`roadmap-i18n.ts`); (3) Nút **Tạo nháp tài liệu** trên từng mốc ở Dashboard & `/career` nối `POST /api/v1/career/roadmap/{id}/draft-deliverable` + `DeliverableDraftModal` (sao chép & tải `.md`); (4) Tab **Chấm điểm CV theo JD** (`POST /api/v1/resume/match-jd` + `JobMatchPanel.tsx`) trả `%` độ phù hợp, từ khóa khớp/thiếu & gợi ý sửa từng đoạn không bịa kinh nghiệm; (5) Bật lại `AI_QUOTA_ENFORCED=true` trong `backend/.env`, mở rộng `billing_tier` (`job_hunt_pass` 49k/14 ngày & `monthly_premium` 99k/30 ngày kèm quyền lợi Portfolio nâng cao) + bảng minh bạch cơ chế kiểm soát lượt dùng AI trên `/billing`; đồng bộ đầy đủ 5 tài liệu cốt lõi.
  - *Verify:* `ruff check .` (0 lỗi), `pytest -q` (`66/66 passed`), `npx tsc --noEmit` (0 lỗi), `npm run lint` (0 lỗi), `npm run build` (`15/15` routes).
- [x] **P7.16 (3-Tier Plan Operations, Exact 1:1 Billable AI Quota & Portfolio Pro Analytics):**
  - **Database Migration `011_tiers_portfolio_analytics`:** Thêm `subscriptions.billing_tier` (`free` | `job_hunt_pass` | `monthly_premium`), `ai_usage_logs.billable` (index `idx_ai_usage_user_month_billable`), và `portfolios.custom_domain`, `view_count`, `qr_scan_count`, `last_viewed_at` trên Supabase PostgreSQL.
  - **Cơ chế đếm lượt AI chính xác 1:1:** `AIGatewayService.execute(..., billable=bool)` tách biệt lượt tính phí và bước nội bộ (*CV Language Repair Gate* và *Skill Gap* cặp liền *Roadmap* mới trong 120s đặt `billable=False` — không trừ đúp 2 lượt); `count_monthly_ai_usage` chỉ đếm `status='succeeded' AND billable=true`; thêm `AIFeature.RESUME_JD_MATCH` & `DELIVERABLE_DRAFT` và trả `recent_ai_usage` ngay trong `GET /api/v1/subscription/status`.
  - **Phân quyền vận hành thật cho 3 gói & Dev Sandbox Checkout:** Phân biệt rõ `free` (5 lượt/tháng, 1 Portfolio), `job_hunt_pass` (49.000đ/14 ngày, AI không giới hạn, 1 Portfolio, cho phép nâng cấp lên `monthly_premium`), và `monthly_premium` (99.000đ/30 ngày, AI không giới hạn, 2 Portfolio VI & EN độc lập, `PATCH /api/v1/portfolio/{id}/custom-domain`, đếm thật `view_count` & `qr_scan_count` qua `?src=qr` trong `GET /portfolio/public/{slug}`); thêm `POST /api/v1/subscription/dev/complete-payment` (chặn `403` ngoài `development`) để kiểm thử chuyển gói ngay trên trình duyệt.
  - **Đồng bộ giao diện toàn dự án:** Landing Page (`PricingSection` 3 cột), `UpgradePaywallModal` (chọn 49k/99k + chế độ khóa tính năng Premium), `BillingWorkspace` (nhật ký tiêu hao AI thực tế 1:1 + badge gói đang dùng), `PaymentResultCard` (Dev Sandbox confirm), `DashboardKpiGrid` (badge 3 gói + lượt xem/QR), `PortfolioBuilderWorkspace` + `PortfolioProPanel` (khóa song ngữ, Custom Domain + DNS CNAME, Pro Analytics).
  - *Verify:* `alembic upgrade head -> 011_tiers_portfolio_analytics (head)`, `ruff check .` (0 lỗi), `pytest -q` (`68/68 passed`), `npx tsc --noEmit` (0 lỗi), `npm run lint` (0 lỗi), `npm run build` (`15/15` routes).

---

## Phase 8: Growth v2.1 Enterprise-Ready Platform (Releases 2.0 – 2.5 theo `docs/07`–`docs/13`)
- [x] **P8.1 (Database Migration `012_growth_v21_platform` & 30-Table DDD Compliance):**
  - Tạo mới 14 bảng chuẩn DDD (`interview_sessions`, `interview_questions`, `interview_answers`, `salary_reports`, `skill_roi_items`, `cover_letters`, `linkedin_imports`, `career_health_scores`, `career_goals`, `analytics_events`, `learning_plans`, `learning_items`, `referral_accounts`, `referrals`) + bổ sung `subscriptions.bonus_ai_credits` & gói `professional` (`299.000 VNĐ/30 ngày`).
- [x] **P8.2 (Release 2.0 — AI Interview Coach | FR-101..105):**
  - Backend `backend/app/modules/interview/` (`POST/GET /interview/sessions`, `/answers`, `/complete`, tính đúng 1 lượt AI cho cả phiên); Frontend `/interview` hỗ trợ HR / Technical / Leadership / Voice (Web Speech API đọc câu hỏi & nhận giọng nói), Rubric 4 tiêu chí và Kế hoạch cải thiện.
- [x] **P8.3 (Release 2.1 — Salary Intelligence | FR-201..204):**
  - Backend `backend/app/modules/salary/` (`POST /salary/analyze`, `GET /salary/reports`); Frontend `/salary` hiển thị khung lương `Min/Median/P75/Max` VNĐ, Skill ROI, Promotion Forecast, Compensation Trends 2024–2028 và Kịch bản đàm phán.
- [x] **P8.4 (Release 2.2 — AI Cover Letter & Release 2.3 — LinkedIn Profile Import | FR-301..303):**
  - Backend `POST/GET /resume/cover-letter(s)` + Frontend tab thứ 4 **`Thư ứng tuyển AI`** trong `/resume` (Zero Hallucination, sao chép & tải `.md`).
  - Backend `backend/app/modules/linkedin/` (`POST /linkedin/import-text`, `/import-pdf`, `/sync/{id}`) + Frontend `LinkedInImportCard` ngay trên `/profile` (chuẩn hóa, hiển thị Diff và đồng bộ 1-click).
- [x] **P8.5 (Release 2.4 — Career Analytics | FR-401..404 & Learning Recommendation Engine):**
  - Backend `backend/app/modules/analytics/` (`GET /analytics/overview`, `POST/PATCH/DELETE /analytics/goals`, `POST /analytics/events`) tính Career Health Score (5 trụ cột), Career Success Score (4 trụ cột), North Star Metric (*Monthly Career Growth Sessions*) và Career Alerts; Frontend `/analytics`.
  - Backend `backend/app/modules/learning/` (`POST /learning/recommendations`, `GET /learning/plans`, `PATCH /learning/items/{id}`) gợi ý khóa học/chứng chỉ từ Microsoft Learn, Coursera, Udemy, AWS Skill Builder, Google Career Certificates; Frontend `/learning`.
- [x] **P8.6 (Release 2.5 — Referral Program & Professional Tier 299k):**
  - Backend `backend/app/modules/referral/` (`GET /referral/me`, `POST /referral/apply`) + tích hợp `?ref=` trên `/register` tự động thưởng `+7 ngày Premium` & `+5 lượt AI` cho người mời, `+3 lượt AI` cho người được mời; Frontend `/referral` & bổ sung gói **Professional (299.000 VNĐ/30 ngày)** trên `/billing`.
  - *Verify:* `alembic upgrade head -> 012_growth_v21_platform (head)`, `ruff check .` (0 lỗi), `pytest -q` (`72/72 passed`), `npx tsc --noEmit` (0 lỗi), `npm run lint` (0 lỗi), `npm run build` (`20/20` routes).
- [x] **P8.7 (Chuẩn hóa Phân quyền & Giao diện 4 Gói Dịch vụ Không Mơ Hồ — Free / Săn việc 49k / Premium Tháng 99k / Professional 299k):**
  - **Backend Single-Source-of-Truth (`subscription/quota.py`, `subscription/schemas.py`):** Mở rộng `EntitlementsSummary` đủ 14 cờ quyền lợi rõ ràng và bổ sung helper `require_entitlement(...)` (HTTP `402` với mã `FEATURE_REQUIRES_PREMIUM` / `FEATURE_REQUIRES_PROFESSIONAL`). Thực thi nghiêm ngặt trên toàn bộ Growth API:
    + **Miễn phí (`0đ`):** 5 lượt AI/tháng (+ Referral), trải nghiệm lõi (CV ATS, JD Match, Cover Letter, Lộ trình 12T, Phỏng vấn HR/Tech văn bản), 1 Portfolio, xem trước Career Health Score & Referral.
    + **Săn việc Ngắn hạn (`49.000đ/14 ngày`):** AI không giới hạn 14 ngày cho toàn bộ luồng Săn việc lõi + 1 Portfolio (khóa Growth Premium+: 2 bản Portfolio, Custom Domain, LinkedIn Sync, Learning Engine, Salary Intelligence, Full Career Analytics).
    + **Premium Tháng (`99.000đ/30 ngày`):** Toàn bộ Săn việc 30 ngày + 2 bản Portfolio VI & EN + Custom Domain + Pro Analytics + LinkedIn Sync + Learning Engine + Salary Intelligence (`Junior → Lead`: Benchmark/Skill ROI/Trends) + Full Career Analytics (Health, Success, Alerts, Goals).
    + **Professional (`299.000đ/30 ngày`):** Toàn bộ Premium Tháng + Phỏng vấn Leadership & Voice + cấp bậc `Manager / Director` + Khung lương `Manager / Director` + Promotion Forecast + Negotiation Playbook + Xuất Báo cáo Executive Career Analytics (`.md`).
  - **Frontend UI & UX Đồng bộ 4 Gói:**
    + `DashboardShell.tsx`: Thẻ trạng thái gói đang dùng tại chân Sidebar + badge `Premium` / `Lite` trên menu Growth.
    + `UpgradePaywallModal.tsx` + `TierFeatureGateCard.tsx`: Hỗ trợ phân tầng `any` / `monthly_premium` / `professional` và hiển thị thẻ khóa quyền lợi nhất quán.
    + `PricingSection.tsx` (Landing Page 4 cột) & `BillingWorkspace.tsx` + `TierComparisonMatrix.tsx`: Bảng so sánh chi tiết 13 dòng quyền lợi × 4 gói + danh mục tiêu hao 1:1 bao phủ toàn bộ Growth v2.1.
    + Gắn nhãn/khóa đúng gói trên 5 trang Growth: `/interview` (Leadership/Voice/Manager -> Pro), `/salary` (Free/Job-Hunt -> Premium gate; Premium -> Pro gate cho Manager/Director, Promotion Forecast & Negotiation), `/profile` LinkedIn (Premium gate), `/learning` (Premium gate), `/analytics` (Preview Health Score cho Free/Job-Hunt; Full cho Premium; nút xuất Báo cáo Executive `.md` cho Professional).
  - *Verify:* `ruff check .` (0 lỗi), `pytest -q` (`75/75 passed`), `npx tsc --noEmit` (0 lỗi), `npm run lint` (0 lỗi), `npm run build` (`20/20` routes).
- [x] **P8.8 (Automated Full-App Chrome E2E QA Audit, Bugfixes & QA Testing Skills Setup):**
  - **Cài đặt QA Skills chính chủ (`.agents/skills/`):** `webapp-testing` (`anthropics/skills@webapp-testing`) và `playwright-cli` (`microsoft/playwright-cli@playwright-cli`), kết hợp plugin `Chrome DevTools`.
  - **Backend Fixes:** Sửa lỗi Critical `500` tại `GET /api/v1/referral/me` (`settings.app_public_url` → `settings.public_web_url`); bảo mật Server-side cho `GET /api/v1/analytics/overview` (ẩn `success_score`, `success_breakdown`, `alerts`, `goals` khi `career_analytics_full=False` với cờ `analytics_full_locked=True`); bổ sung unit tests cho cả 2 endpoint.
  - **Frontend UI/UX, Consistency, i18n & WCAG Fixes:** Sửa tràn ngang desktop `/analytics` (`stacked` `TierFeatureGateCard`), tràn ngang mobile `/dashboard` (wrap taxonomy badge) và `/billing` (`overflow-hidden`); bổ sung trạng thái lỗi + nút Thử lại trong `ReferralWorkspace`; làm rõ nhãn Sidebar (`Còn 4/5 lượt AI` / `4/5 AI left`) khớp 100% KPI Dashboard; Việt hóa 100% H1/subtitle 5 trang Growth qua `LocalizedPageHeader` và gỡ mã dev nội bộ (`Growth v2.1`/`R2.3`); sửa 12 cảnh báo WCAG DevTools (`OutputLanguageSelector` `aria-labelledby`, `<Textarea>` `id`/`name` trên `/interview`); đồng bộ `<title>` đa ngành + `BƯỚC 01..04` trên Landing và prefill `target_role` Tab 1 `/resume`.
  - *Verify:* `ruff check .` (0 lỗi), `pytest -q` (`78/78 passed`), `npx tsc --noEmit` (0 lỗi), `npm run lint` (0 lỗi), `npm run build` (`20/20` routes), và re-verify trực tiếp trên Chrome (Desktop 1200px & Mobile 390px).
- [x] **P8.9 (Full 14-Route Bilingual VI/EN, Font/Typography, Mobile 390px & WCAG 2.1 AA Polish):**
  - **Mobile 390×844 (14/14 routes 0px tràn ngang):** Sửa tràn ngang badge ngành nghề trên `/profile` (`CareerTaxonomySelector.tsx`, `PersonalInfoTab.tsx`), nút submit `/portfolio`, badge chuyên mục `/interview`, và badge Hero trên Landing Page `/`.
  - **Song ngữ VI ↔ EN triệt để & đồng bộ `document.title`:** Sửa sót `"Premium Tháng+"` ở chế độ `[EN]` (`LinkedInImportCard.tsx`), Việt hóa placeholder tab Kinh nghiệm & Chứng chỉ (`VD: ...`), Việt hóa tùy chọn độ khó `/interview`, gỡ nhãn `"MVP 1.0"` ở Auth và đồng bộ `document.title` live theo nút `VI | EN` trên toàn bộ 14 trang.
  - **Font & WCAG 2.1 AA:** Xác minh `Plus Jakarta Sans` & `JetBrains Mono` tải đủ 100% dấu tiếng Việt; nâng tương phản `--color-text-muted` (`#94A3B8` → `#64748B`, `4.76:1`), chỉnh badge Sidebar sang `text-text-secondary` (`6.9:1`), và gắn đầy đủ `htmlFor`/`id`/`name` cho toàn bộ 45 ô nhập liệu trên `/profile` (`0` ô thiếu nhãn).
  - *Verify:* `npx tsc --noEmit` (0 lỗi), `npm run lint` (0 lỗi), `npm run build` (`20/20` routes), Chrome re-verify 100% PASS.
- [x] **P8.10 (Quy trình 5 Bước Hồ sơ Sự nghiệp `/profile` + Sửa lỗi 500 LinkedIn Sync):**
  - **Backend Fixes:** Sửa lỗi `AttributeError` 500 tại `LinkedInService.sync_to_profile` (`ProfileService.upsert_profile` → `ProfileService.update_full_profile`); chuẩn hóa trọng số `calculate_completeness_score()` 5 bước (`30% / 25% / 15% / 20% / 10%`, cộng `+5%` cho `industry_group_code` không tụt điểm từ `15%` khởi tạo); bổ sung unit tests (`80/80 passed`).
  - **Frontend 5-Step Profile Wizard (`ProfileStepperNav`, `ProfileStepFooter`, `useProfileWizard`):**
    + Hỗ trợ 2 chế độ tự động: **Guided Onboarding Mode** (khóa tuần tự khi tài khoản mới chưa xong Bước 1) và **Free-Edit Mode** (mở tự do cả 5 bước khi đã có dữ liệu Bước 2–5), kèm thanh trọng số `%` từng bước và nút nhảy nhanh tới mục còn thiếu (`+20% để đạt 100%`).
    + Chống mất dữ liệu bằng cờ `isDirty` (upload Avatar / refetch không ghi đè form), tự động lưu/khôi phục bản nháp `localStorage`, validate theo phạm vi bước hiện tại song ngữ VI/EN (khớp `expiry_date >= issue_date` & max length Backend), và invalidate `["analytics-overview"]` ngay sau khi lưu.
    + Nâng cấp `SkillsTab` (bổ sung `category`, chip gợi ý kỹ năng nhanh **0 lượt AI** theo 4 Nhóm ngành lớn, cảnh báo nhẹ BR-03 khi đổi ngành nghề ở Bước 1) và `LinkedInImportCard` dạng Collapsible Quick-Start Banner gọn gàng.
  - *Verify:* `ruff check .` (0 lỗi), `pytest -q` (`80/80 passed`), `npx tsc --noEmit` (0 lỗi), `npm run lint` (0 lỗi), `npm run build` (`20/20` routes), Chrome E2E verify Desktop & Mobile 390px.

- [x] **P8.11 (Siết khóa tuần tự 5 bước `/profile` — chống nhảy bước & mất dữ liệu):**
  - **Khóa tuần tự chặt (BR-01/BR-02):** Tài khoản mới chỉ mở Bước `N+1` sau khi Bước `N` được *Lưu & Tiếp tục* hoặc *Bỏ qua* (Bước 1 bắt buộc: `Họ và tên` ≥ 2 ký tự + `Nhóm ngành Cấp 1` + `Vị trí mục tiêu`). Free-Edit Mode chỉ mở khi đã có nền tảng + dữ liệu Bước 2–5, hoặc đã *Hoàn tất* Bước 5 (ghi nhớ bằng `careeros_profile_onboarded_v1`). Đã loại bỏ lỗ hổng cũ: chỉ cần lưu Bước 1 là mở cả 5 bước.
  - **Bước bị khóa vẫn bấm được nhưng hiển thị lý do** (`lockedReason`) thay vì `disabled` im lặng.
  - **Chặn mất dữ liệu khi chuyển bước:** so sánh dữ liệu bước hiện tại với `serverSnapshot` (`isCurrentStepDirty`); nếu có thay đổi chưa lưu khi bấm Stepper / `Quay lại` / `Bỏ qua` → hộp xác nhận 3 lựa chọn: *Lưu & Chuyển bước* / *Bỏ thay đổi & Chuyển* / *Ở lại*.
  - **Trạng thái Stepper 5 loại:** `Hoàn thành` / `Đang thực hiện` / `Đã bỏ qua` / `Bị khóa` / `Chưa điền` + nhãn `Có thay đổi chưa lưu`; điểm từng bước tính từ dữ liệu đã lưu nên tổng luôn khớp thanh `%` đầu trang.
  - **Tiêu đề bước hiện tại:** `Bước X / 5 · Tên bước · Bắt buộc/Tùy chọn` + hướng dẫn ngắn song ngữ VI/EN.
  - **BR-03:** Đổi `Nhóm ngành` hoặc `Vị trí mục tiêu` ở Bước 1 → luôn bật nhắc rà soát Bước 4 (giữ nguyên dữ liệu các bước sau).
  - *Verify:* `npx tsc --noEmit` (0 lỗi), `npm run lint` (0 lỗi), Chrome Desktop & Mobile 390px VI/EN.

- [x] **P8.12 (Quy trình 4 Bước Tạo & Phân tích CV `/resume` thân thiện người mới + Context Carry-over):**
  - **2 lối vào nhanh & Stepper 4 bước (`ResumeStepperHeader`):** Mặc định mở **Bước 1: Tạo CV chuẩn ATS từ Hồ sơ** cho người mới kèm 2 thẻ lối vào rõ ràng (*Chưa có CV? Bắt đầu ở Bước 1* / *Đã có file CV? Đi tới Bước 2*), nối tiếp 4 bước `1. Tạo CV` → `2. Tải lên & Chấm ATS` → `3. Chấm theo JD (Tùy chọn)` → `4. Thư ứng tuyển AI & Lịch sử CV`.
  - **Context Carry-over xuyên suốt 4 bước:** Nâng trạng thái `selectedResumeId`, `targetRole`, `outputLanguage`, `jdText`, `companyName`, `generatedCv`, `activeAnalysis`, `jdMatchResult` lên `ResumeAnalyzerWorkspace` — tự động mang ngữ cảnh qua các bước, không mất dữ liệu khi chuyển bước hoặc đổi ngôn ngữ `VI / EN` trên header.
  - **Điều hướng thông minh & Chặn nhảy bước thiếu CV:** Bước 1 có tóm tắt danh tính Hồ sơ + nút cập nhật `/profile` nếu thiếu dữ kiện + CTA `Tiếp tục sang Bước 2: Chấm điểm ATS với CV này →`; Bước 2 cho tải file hoặc chọn nhanh CV từ Lịch sử + CTA sang Bước 3 / Bước 4 sau chấm ATS; Bước 3 hiện hướng dẫn 1 chạm quay về Bước 1/2 nếu chưa có CV + CTA mang JD sang Bước 4; Bước 4 hiện thanh ngữ cảnh đã kế thừa và `Lịch sử CV` có đủ 4 nút thao tác (`Xem lại`, `Phân tích`, `Chấm JD`, `Viết thư`).
  - *Verify:* `npx tsc --noEmit` (0 lỗi), `npm run lint` (0 lỗi).

- [x] **P8.13 (Lưu trữ DB Lịch sử Chấm JD & Đồng bộ đoạn viết lại vào Hồ sơ cá nhân):**
  - **Database Migration `013_resume_jd_matches` (Supabase head, 32 tables):** Thêm 2 bảng `resume_jd_matches` (lưu `match_score`, `summary`, `matched_keywords`, `missing_keywords`, `job_title`, `job_description`, `language`, `model_used`, `latency_ms`) và `resume_jd_suggestions` (lưu từng gợi ý sửa đoạn kèm `target_profile_section`, `target_item_id`, `target_label`, `sync_status`, `sync_mode`, `synced_at`).
  - **Backend API & Deterministic Target Resolution (0 AI cost):**
    + `POST /api/v1/resume/match-jd` tự động lưu kết quả vào DB và ánh xạ deterministic tới `Kinh nghiệm làm việc` (so khớp chuỗi con / token overlap ≥ 60%) hoặc `Tóm tắt chuyên môn`.
    + Thêm `GET /api/v1/resume/{resume_id}/jd-matches`, `GET /api/v1/resume/jd-matches/{match_id}`, và `POST /api/v1/resume/jd-matches/{match_id}/suggestions/{suggestion_id}/sync` (hỗ trợ chế độ `replace` thay đúng đoạn tại chỗ hoặc `append` nối cuối an toàn, kiểm tra giới hạn độ dài `bio ≤ 3000` / `description ≤ 4000`, ghi `audit_logs`, 0 lượt AI).
  - **Frontend UI (`JobMatchPanel`, `JdSyncDialog`):** Thanh chọn *Lịch sử chấm JD đã lưu* theo CV (tự tải lần gần nhất, không mất khi reload / đổi ngôn ngữ), hiển thị badge đích Hồ sơ & trạng thái `Đã đồng bộ`, giữ nguyên `Sao chép đoạn sửa` và thêm nút `Đồng bộ vào Hồ sơ` mở modal chọn đích + chế độ Thay thế/Bổ sung + xem trước Trước → Sau trước khi lưu.
  - *Verify:* `alembic upgrade head` (`013_resume_jd_matches`), `alembic check` sạch, `ruff check .` (0 lỗi), `pytest -q` (`84/84 passed`), `npx tsc --noEmit` + `npm run lint` + `npm run build`.


---
# PHỤ LỤC CR-CP-001: Enterprise Control Panel (đã được Product Owner phê duyệt chủ trương)

**Phiên bản tài liệu:** 1.2-CP | **Trạng thái:** Approved for design/implementation; chưa nghiệm thu kỹ thuật hoặc khóa Production.
**Nguyên tắc:** Nội dung gốc ở trên được bảo toàn. Đây là phần bổ sung có version; không được coi mô tả hiện trạng là bằng chứng source code đã triển khai.
**Nguồn:** PRD.md, ARCHITECTURE.md, UI_UX_SPEC.md, PLAN.md, CAREER_TAXONOMY.md, UAT_AND_DR_RUNBOOK.md; Execution Architecture 14–20.
**Ưu tiên:** CP-1 RBAC/Console/Audit/Flags; CP-2 Plan/Entitlements/Payment; CP-3 AI Governance/Master Data/Analytics. Organization/Recruitment là thiết kế dự phòng, không bật trong P0.
**Giữ nguyên:** API v1, Supabase Auth, Next.js 15, FastAPI Modular Monolith, PostgreSQL 16, migration đến 013, taxonomy 4/14/59, quy trình hồ sơ 5 bước và CV 4 bước, VI/EN.
**Quy trình thay đổi:** Chỉ dùng migration cộng thêm, feature flags mặc định tắt, giữ rollback image và kiểm thử dữ liệu v1; thay đổi giá phải tạo phiên bản mới, không cập nhật ngầm thuê bao hiện hữu.

## Phase 9: Enterprise Control Panel & Commercial Operations (CR-CP-001)
**Không xây lại Phase 1–8.** Trước mỗi Story, đối chiếu code và DB hiện hữu; trạng thái “đã triển khai” trong tài liệu không thay cho kiểm thử thực tế.
| Sprint | Hạng mục | Owner | Phụ thuộc | Trạng thái | Điều kiện hoàn thành |
|---|---|---|---|---|---|
| P9.1 | Kiểm kê code/schema/router, snapshot backup | Architect+Dev | v1 baseline | `[x]` Done | `GAP_REPORT.md`, `IMPLEMENTATION_BACKLOG.md`, `ARCHITECTURE_DECISIONS.md` + baseline `84/84` pass |
| P9.2 | RBAC permissions/scope/MFA | Dev | P9.1 | `[x]` Done | Migration `014_control_panel_rbac_config`, 6 roles / 21 permissions, `CP-T01`/`CP-T02` pass |
| P9.3 | Admin shell và audit | Dev | P9.2 | `[x]` Done | `/admin` (5 trang VI/EN, WCAG 2.1 AA, 403 guard) + `admin_audit_events` append-only redacted |
| P9.4 | Config/feature flags versioning | Dev | P9.3 | `[x]` Done | 7 default flags (`vietcombank=true`, cổng khác `false`), `config_versions`, rollback `CP-T14` pass |
| P9.5 | Plan Catalog/approval | Dev | P9.2 | `[x]` Done | Migration `015_plan_entitlements_catalog`, 4 gói `v1` chuẩn giá, 4-eyes approval (`CP-T04`/`CP-T05`/`CP-T06`) + Wizard 5 bước `/admin/plans` |
| P9.6 | Entitlement/quota ledger | Dev | P9.5 | `[x]` Done | `quota_reservations` + `SELECT ... FOR UPDATE` + `idempotency_key` (`CP-T07` pass: retry không trừ trùng) |
| P9.7 | Payment Adapter VNPay/MoMo | Dev | P9.5 | `[x]` Done | `PaymentGatewayAdapter` chuẩn hóa 5 cổng, feature flags `vnpay/momo/zalopay/viettel_money=false` (`CR-CP-002 (c)`) |
| P9.8 | Bank transfer + reconciliation | Dev | P9.7 | `[x]` Done | Migration `016_vietcombank_payments`, Vietcombank P0 secret-only (`VCB_*`), đối soát 2 bước + idempotent (`CR-CP-002 (a),(b)`) + `/admin/reconciliations` |
| P9.9 | ZaloPay/Viettel Money adapters | Dev | P9.7 | `[x]` Done | Khung `ZaloPayAdapter` & `ViettelMoneyAdapter` tắt mặc định, chặn checkout `403 GATEWAY_DISABLED` đến khi có duyệt Production |
| P9.10 | AI Ops + master data | Dev | P9.4 | `[x]` Done | Migration `018_taxonomy_master_data` (51 bảng, seed 77 node), CRUD `/api/v1/admin/taxonomy/*`, UI `/admin/taxonomy` + `CareerTaxonomySelector` tìm nhanh 1 chạm (`116/116 pytest`, `28/28 routes`) |
| P9.11 | Security/performance/DR/UAT | QA+Architect | P9.1–10 | `[x]` Done | `110/110 pytest`, `ruff 0`, `alembic check` sạch (`017`), `tsc/lint 0`, `next build 27/27`, 0 Critical/High |
| P9.12 | Canary release & handover | Dev+QA+PO | P9.11 | `[x]` Ready | Xuất `docs/RELEASE_READINESS_v1.2.md` & quy trình Rollback — chờ ký duyệt Go-Live Production |

### Thứ tự ưu tiên thực tế
CP-1: P9.1–4 (6–8 tuần); CP-2: P9.5–8 (6–8 tuần); CP-3: P9.9–12 (4–6 tuần, phụ thuộc khả năng đối tác). Không cam kết tất cả trong một sprint.
### Antigravity workflow
Mỗi task: đọc baseline → liệt kê file sẽ sửa → xác định migration/API/test → triển khai một lát cắt → chạy lint/test/build → báo diff và bằng chứng → chờ review. Không tự sửa các tài liệu baseline cũ.


---
## CR-CP-002: Ưu tiên Vietcombank và chuẩn hóa song ngữ VI/EN
**Trạng thái:** Chủ dự án đã yêu cầu thay đổi; cập nhật đặc tả để triển khai. Không mặc định nhà cung cấp thanh toán đã ký hợp đồng hoặc dịch vụ dịch máy đã đạt QA.

**Chính sách thanh toán:** Ưu tiên **chuyển khoản ngân hàng tới tài khoản Vietcombank của đơn vị vận hành** (số tài khoản, tên người thụ hưởng và thông tin ngân hàng lấy từ cấu hình bảo mật được duyệt; không tự tạo giá trị). Tạo mã tham chiếu duy nhất theo đơn, số tiền cố định và QR chuyển khoản tương thích nếu được ngân hàng/đối tác hỗ trợ. Chỉ chuyển `pending` sang `paid` sau khi có dữ liệu giao dịch đáng tin cậy từ ngân hàng/đối tác đối soát hoặc nhân sự tài chính xác minh theo quy trình hai bước; tuyệt đối không dựa vào ảnh chụp hoặc browser redirect. ZaloPay, Viettel Money, VNPay, MoMo và cổng khác **mặc định tắt**; chỉ kích hoạt từng cổng sau khi có hợp đồng/merchant credentials, sandbox test, xác thực chữ ký, refund/reconciliation, QA và phê duyệt Production.

**Chính sách ngôn ngữ:** Tiếng Việt (`vi`) là ngôn ngữ nhập liệu và nội dung gốc mặc định. Với trường văn bản nghiệp vụ hỗ trợ song ngữ, khi người dùng bấm Lưu: (1) validate và lưu bản tiếng Việt ngay trong giao dịch; (2) tạo `translation_job` cho tiếng Anh (`en`); (3) dịch bất đồng bộ qua AI Gateway hoặc dịch vụ được phê duyệt; (4) kiểm tra schema, placeholder, thuật ngữ, tên riêng, số liệu; (5) lưu bản dịch tiếng Anh gắn với phiên bản nội dung nguồn; (6) khi người dùng sửa tiếng Việt, đánh dấu bản tiếng Anh `stale` và dịch lại. Không tự dịch mã định danh, email, URL, số tiền, mã chứng chỉ hoặc tên riêng.

**Lưu trữ đề xuất:** `localized_content(entity_type, entity_id, field_name, locale, value, source_version, translation_status, reviewed_at, updated_at)` với unique `(entity_type,entity_id,field_name,locale)`; `translation_jobs(id, entity_type, entity_id, source_version, target_locale, status, attempts, error_code, created_at)`; trạng thái `pending|ready|stale|failed|needs_review`. Bản gốc tiếng Việt không bị AI ghi đè. Trường nhạy cảm (CV, lương, dữ liệu cá nhân) không tự động gửi sang dịch vụ bên ngoài nếu chưa có cơ sở xử lý và sự đồng ý phù hợp.

**Hiển thị:** Locale do người dùng chọn và được lưu trong profile/cookie; mọi menu, thông báo, validation, giá, đơn vị, ngày tháng và nội dung động phải theo cùng locale. UI labels dùng i18n dictionaries (`vi.json`, `en.json`), không gửi qua AI mỗi lần render. Nội dung động chỉ hiển thị bản `ready` khớp `source_version`; nếu bản dịch chưa sẵn sàng, hiển thị trạng thái “Đang chuẩn bị bản tiếng Anh” theo locale hoặc thông báo nhất quán, không trộn đoạn tiếng Việt vào giao diện tiếng Anh. Cho phép người dùng xem trước, chỉnh sửa bản dịch và ghi audit; QA kiểm thử chuyển ngôn ngữ không reload mất trạng thái.

**Điều kiện nghiệm thu:** (a) chuyển khoản Vietcombank sai số tiền/nội dung không kích hoạt gói; (b) một giao dịch đối soát lặp không cấp quyền hai lần; (c) cổng khác không xuất hiện khi flag tắt; (d) cập nhật tiếng Việt làm bản dịch cũ mất hiệu lực; (e) UI ở `en` không có nhãn/đoạn nghiệp vụ tiếng Việt; (f) số tiền, mã, tên riêng và ngày tháng được bảo toàn/định dạng đúng; (g) bản dịch lỗi có retry, audit và không mất dữ liệu gốc.

---
## Nhật ký Tiến độ Thực thi `v1.2-CP` (Đã kiểm chứng thực tế)
- [x] **Phase 0 — System Discovery (`P9.1` | 2026-12-14):** Đọc đủ 8 tài liệu `*_CP_v1.2.md`, kiểm kê 10 hạng mục hệ thống live (`013_resume_jd_matches`, 32 bảng, 12 routers, 20 routes), chạy baseline (`84/84 pytest`, `ruff 0`, `tsc/lint 0`) và xuất bản `docs/GAP_REPORT.md`, `docs/IMPLEMENTATION_BACKLOG.md`, `docs/ARCHITECTURE_DECISIONS.md`.
- [x] **Phase 1 — Enterprise Control Panel (`P9.2` – `P9.4` | 2026-12-14):**
  - **Database Migration `014_control_panel_rbac_config (head)` (40 bảng):** Thêm 8 bảng additive (`roles`, `permissions`, `role_permissions`, `role_assignments`, `admin_audit_events`, `feature_flags`, `config_versions`, `approval_requests`); seed 6 vai trò RBAC, 21 mã quyền, và 7 feature flags mặc định (`payment.gateway.vietcombank=true`, các cổng khác `false`) qua `python -m app.modules.admin.bootstrap_admin`.
  - **Backend `/api/v1/admin/*`:** `require_permission` (deny-by-default), chặn tự nâng quyền & cấp `super_admin` trái phép, Dashboard 8 KPI (chỉ tính doanh thu `succeeded`), Feature Flags + rollback không cần deploy, Dynamic Config versioning + rollback, Append-only Audit Logs tự động che dữ liệu nhạy cảm.
  - **Frontend `/admin` (5 trang song ngữ VI/EN):** `/admin`, `/admin/flags`, `/admin/configs`, `/admin/users`, `/admin/audit`, bảo vệ route trong `middleware.ts`, màn hình `403 Forbidden` cho tài khoản không có vai trò quản trị.
  - *Verify:* `alembic current -> 014_control_panel_rbac_config (head)`, `alembic check` sạch, `ruff check .` (0 lỗi), `pytest -q` (`91/91 passed`), `npx tsc --noEmit` (0 lỗi), `npm run lint` (0 lỗi), `npm run build` (`25/25` routes).
- [x] **Phase 2 — Plan Catalog & Centralized Entitlement Engine (`P9.5` – `P9.6` | 2026-12-14):**
  - **Database Migration `015_plan_entitlements_catalog (head)` (43 bảng):** Thêm 3 bảng additive (`plan_versions`, `plan_entitlements`, `quota_reservations`); seed đủ 4 gói `v1 (published)` đúng giá đã duyệt (`free` 0đ, `job_hunt_pass` 49.000đ/14 ngày, `monthly_premium` 99.000đ/30 ngày, `professional` 299.000đ/30 ngày) qua `python -m app.modules.admin.bootstrap_admin`.
  - **Backend `/api/v1/catalog/plans` & `/api/v1/admin/plans/*`:** Quản lý vòng đời `draft → pending_approval → published → archived`; chặn sửa trực tiếp phiên bản không còn `draft` (`409 PLAN_VERSION_IMMUTABLE`), bắt buộc 4-eyes maker ≠ checker (`403 SELF_APPROVAL_FORBIDDEN`), không đổi giá thuê bao cũ; `quota_ledger.py` dùng `SELECT ... FOR UPDATE` + `quota_reservations(idempotency_key)` đảm bảo retry không trừ trùng quota (`CP-T07`).
  - **Frontend `/admin/plans` (song ngữ VI/EN):** Danh sách phiên bản gói theo trạng thái + nút thao tác vòng đời (`Gửi duyệt`, `Phê duyệt`, `Xuất bản`, `Lưu trữ`) + Wizard 5 bước tạo gói nháp có autosave `localStorage` và màn hình xem trước trực tiếp Pricing card.
  - *Verify:* `alembic current -> 015_plan_entitlements_catalog (head)`, `alembic check` sạch, `ruff check .` (0 lỗi), `pytest -q` (`96/96 passed`), `npx tsc --noEmit` (0 lỗi), `npm run lint` (0 lỗi), `npm run build` (`26/26` routes).
- [x] **Phase 3 — Vietcombank Payment (P0) & Reconciliation (`P9.7` – `P9.9` | 2026-12-14):**
  - **Database Migration `016_vietcombank_payments (head)` (47 bảng):** Thêm 4 bảng additive (`orders`, `payment_attempts`, `payment_webhook_inbox`, `reconciliation_items`), giữ nguyên 100% bảng `payments` lịch sử.
  - **Backend `/api/v1/billing/*` & `/api/v1/admin/payment-reconciliations/*`:**
    + `VietcombankTransferAdapter` đọc cấu hình hoàn toàn từ secret `VCB_*` (không hardcode STK), tự sinh mã tham chiếu duy nhất `COS...` và VietQR URL khi cấu hình đủ.
    + Chuẩn hóa `PaymentGatewayAdapter` cho `vietcombank`, `vnpay`, `momo`, `zalopay`, `viettel_money`; cổng ngoài Vietcombank mặc định tắt (`403 GATEWAY_DISABLED`, ẩn khỏi checkout — `CR-CP-002 (c)`).
    + Quy trình đối soát 2 bước (`verify` → `approve`): sai tiền/sai mã tham chiếu đánh dấu `mismatch` và chặn kích hoạt (`CR-CP-002 (a)`); duyệt lặp trên đơn đã `paid` là idempotent không cộng trùng hạn gói (`CR-CP-002 (b)`); hỗ trợ `reject` & `refund` có audit đầy đủ.
  - **Frontend `/billing` & `/admin/reconciliations` (song ngữ VI/EN):**
    + `/billing` (`VietcombankCheckoutCard`): chỉ hiển thị phương thức đang bật (`Vietcombank P0`), tạo đơn, sao chép STK/Số tiền/Nội dung `COS...`, hiển thị VietQR hoặc cảnh báo chờ secret `VCB_*`, nút *Kiểm tra trạng thái*.
    + `/admin/reconciliations` (`AdminReconciliationsView`): lọc theo trạng thái, nhập sao kê đối chiếu Bước 1, Duyệt & Kích hoạt Bước 2, Từ chối, Hoàn tiền có kiểm toán.
  - *Verify:* `alembic current -> 016_vietcombank_payments (head)`, `alembic check` sạch, `ruff check .` (0 lỗi), `pytest -q` (`102/102 passed`), `npx tsc --noEmit` (0 lỗi), `npm run lint` (0 lỗi), `npm run build` (`27/27` routes).
- [x] **Phase 4 — Bilingual Content Engine (`vi → en` Async + Versioning | 2026-12-14):**
  - **Database Migration `017_bilingual_content_engine (head)` (49 bảng):** Thêm 2 bảng additive (`localized_content`, `translation_jobs`) và 2 cột trên `user_profiles` (`preferred_locale`, `bilingual_auto_translate_consent`).
  - **Backend `/api/v1/i18n/*` & Celery Worker (`backend/app/modules/i18n/`):**
    + `BilingualContentService`: lưu bản gốc tiếng Việt ngay trong transaction (`source_version` tự tăng), đánh dấu bản EN cũ `stale` (`CR-CP-002 (d)`), tạo `translation_job` bất đồng bộ (chạy qua `translate_content_job_task` Celery với retry & backoff).
    + `TranslationValidator`: bắt buộc bảo toàn 100% UUID, email, URL, số tiền/phần trăm, mã chứng chỉ/ngành (`AZ-104`, `ISO-27001`), mã giao dịch (`ORD-...`, `COS...`), tên riêng (`CR-CP-002 (f)`) và chặn rò rỉ dấu tiếng Việt trong bản EN (`CR-CP-002 (e)`).
    + Bảo vệ dữ liệu nhạy cảm: nội dung nhạy cảm (`is_sensitive=true`) chưa có `bilingual_auto_translate_consent=true` không gửi ra AI (`needs_review` + `CONSENT_REQUIRED`). Lỗi dịch/timeout tăng `attempts`, ghi `audit_logs` và tuyệt đối không mất bản gốc tiếng Việt (`CR-CP-002 (g)`).
  - *Verify:* `alembic current -> 017_bilingual_content_engine (head)`, `alembic check` sạch, `ruff check .` (0 lỗi), `pytest -q` (`107/107 passed`).
- [x] **Phase 5 — VI/EN User Interface & Locale Persistence (`CP-5.1` – `CP-5.2` | 2026-12-14):**
  - **Đồng bộ `preferred_locale` xuống PostgreSQL không mất state (`context.tsx`):** Khi chuyển `VI ↔ EN` qua `LanguageSwitcher`, cập nhật ngay React state + Cookie + `localStorage` + `document.documentElement.lang` (không reload trang nên giữ nguyên 100% form data, wizard progress, selected plan, payment state), đồng thời đồng bộ nền xuống `PATCH /api/v1/i18n/preferences` khi người dùng đã đăng nhập; cung cấp sẵn `bilingualConsent` & `setBilingualConsent`.
  - **Hiển thị nội dung động không trộn ngôn ngữ (`BilingualContentDisplay.tsx`) & chuẩn hóa từ điển Admin (`admin.ts`):** Ở chế độ `en`, chỉ hiển thị bản dịch đã `ready` khớp `source_version`; nếu bản dịch chưa sẵn sàng hoặc `stale`, hiển thị badge trạng thái chuẩn bằng tiếng Anh (`English translation in progress`) + hỗ trợ chỉnh sửa/duyệt EN tại chỗ (`PUT /api/v1/i18n/content/.../en`), tuyệt đối không trộn câu tiếng Việt; gom từ điển `reconciliations` của `/admin/reconciliations` vào `admin.ts`.
  - *Verify:* `npx tsc --noEmit` (0 lỗi), `npm run lint` (0 lỗi, 0 cảnh báo), `npm run build` (`27/27` routes).
- [x] **P9.10 — Master Data Career Taxonomy CRUD & UI/UX Optimization (2026-12-14):**
  - **Migration `018_taxonomy_master_data (head)` (51 bảng):** Thêm `taxonomy_nodes` & `taxonomy_aliases`; seed đủ 77 node gốc (`4 L1 / 14 L2 / 59 L3`) qua `bootstrap_admin.py`.
  - **Backend `/api/v1/admin/taxonomy/*` & Dynamic `/api/v1/users/career-taxonomy`:** Đầy đủ CRUD an toàn (`master_data:read` / `master_data:write`), đếm `profile_usage_count`, khóa bất biến `code`, chặn xóa khi còn nhánh con (`409 TAXONOMY_HAS_CHILDREN`) hoặc đang có hồ sơ tham chiếu (`409 TAXONOMY_IN_USE`), hỗ trợ quản lý alias và ghi `admin_audit_events`.
  - **Frontend `/admin/taxonomy` & `CareerTaxonomySelector.tsx`:** Bố cục Master-Detail 2 cột CRUD cây 3 cấp trong Control Panel; nâng cấp bộ chọn ngành ứng dụng đọc động từ API (`useCareerTaxonomyQuery`) kèm **ô tìm nhanh chuyên ngành 1 chạm (VI / EN / Alias)** và xử lý mượt mã lưu trữ.
  - *Verify:* `alembic check` sạch, `ruff check .` (0 lỗi), `pytest -q` (`116/116 passed`), `npx tsc --noEmit` + `npm run lint` (0 lỗi), `npm run build` (`28/28` routes).
- [x] **Phase 6 — Full Regression/Security QA (`CP-T01..CP-T16` + `CR-CP-002 (a)-(g)`) & Controlled Release (`P9.11` – `P9.12` | 2026-12-14):**
  - Bổ sung `backend/tests/unit/test_phase6_security_regression.py` (chống IDOR trên đơn hàng, kiểm định che dữ liệu nhạy cảm `account_number`/`secret`/`api_key` trong `admin_audit_events`, kiểm định OpenAPI schema toàn hệ thống tương thích ngược `/api/v1` + v1.2).
  - Chạy nghiệm thu toàn diện: `alembic current -> 017_bilingual_content_engine (head)` (**49 bảng**), `alembic check` sạch, `ruff check .` (**0 lỗi**), `pytest -q` (**110/110 passed**), `npx tsc --noEmit` (**0 lỗi**), `npm run lint` (**0 lỗi**), `npm run build` (**27/27 routes**).
  - Xuất bản hồ sơ nghiệm thu Controlled Release tại `docs/RELEASE_READINESS_v1.2.md` kèm Pre-Go-Live Gate và Rollback Playbook (không tự deploy Production).


---

## Cập nhật Tiến độ Enterprise Phase 10 (`P10.1` – `P10.10` — 2026-12-15, Commit `cdbec33`)

- [x] **P10.1 — Baseline Reconciliation & Read-Only Audit:** Hoàn tất 11 báo cáo kiểm toán & hợp nhất tại `docs/phase10/P10.1_FULL_AUDIT_REPORT.md` (PO đã phê duyệt).
- [x] **Group A — Security Hardening (`A1`–`A5`):** Maker-Checker `FOR UPDATE`, Step-Up MFA `aal2`, Production JWT `iss`/`aud` & `preflight_prod.py`, Dynamic Rate Limiting, Dev Payment Endpoint Guard (`11/11` security tests PASS).
- [x] **Group B — Production Readiness (`B1`, `B2`, `B4` DONE; `B3` Script Ready / Pending Staging):** Alembic head `018_taxonomy_master_data` sạch, Prometheus metrics & 6 alert rules, `GET /api/v1/health/dependencies`, kịch bản DR cách ly `infra/scripts/rehearse_dr_isolated.sh`.
- [x] **Group C — Vietcombank Payment Acceptance (`C1`–`C3` DONE; `C4` Pending Finance Real-Money):** Nhập sao kê CSV + UI, 8/8 kịch bản thanh toán kiểm soát PASS.
- [x] **Group D — Bilingual Acceptance (`D1`–`D4` DONE Local):** Hook Profile VI → `BilingualContentService`, API retry job, `BilingualConsentCard` + audit log, Playwright E2E local **3/3 PASS (2.9s)**.
- [x] **Group E — AI FinOps (`E1`–`E3` DONE):** Hợp nhất `quota_ledger.py` vào `require_ai_quota`, Dashboard `/admin/ai-ops`, cảnh báo `20%` / `25%` doanh thu (`auto_action_disabled=True`).
- [x] **Group F — Revenue Analytics (DONE):** Dashboard `/admin/revenue` (Cash Collected, Recognized Revenue, MRR loại trừ gói 14 ngày, Refunds, Conversion, Churn) & Finance CSV Export múi giờ `Asia/Ho_Chi_Minh`.
- [x] **Group G — Organization Foundation Design (DONE — Design Only):** `docs/phase10/P10_ORG_FOUNDATION.md` (8 thực thể, ERD, Tenant Isolation, Candidate Data Sovereignty).
- [x] **P10.10 — Final Architecture Review & Release Gate (DONE):** Xuất `P10_FINAL_ARCHITECTURE_REVIEW.md`, `P10_RELEASE_READINESS_REPORT.md`, `P10_GO_NO_GO.md`.
- **Bằng chứng kiểm thử tổng hợp tại commit `cdbec33`:** Backend **139/139 pytest PASS**, `ruff check` 0 lỗi; Frontend `tsc`/`lint` 0 lỗi, `npm run build` **31/31 trang**; Playwright local E2E **3/3 PASS**.
- **Trạng thái Release Gate:** **GO FOR STAGING (`v1.2.0-rc1`)** · **CONDITIONAL NO-GO FOR PRODUCTION** cho đến khi hoàn tất diễn tập DR (`B3`) trên Staging/VPS và nghiệm thu tiền thật Vietcombank + ký duyệt Finance (`C4`).

---

# PHẦN 5 — CAREER_TAXONOMY_CP_v1.2.md (Master Data Career Taxonomy)

# CareerOS AI — Cấu trúc Cây Ngành nghề Chuẩn 3 Cấp độ (Career Industry Taxonomy)

- **Phiên bản:** v1.0 (Đồng bộ Migration `009_career_taxonomy` & API `GET /api/v1/users/career-taxonomy`)
- **Quy mô phân cấp:** **4 Nhóm ngành lớn (Level 1)** → **14 Ngành nghề (Level 2)** → **59 Chuyên ngành cụ thể (Level 3)**
- **Hỗ trợ ngôn ngữ:** Song ngữ chuẩn **Tiếng Việt (`vi`)** & **English (`en`)**
- **Tương thích ngược MVP 1.0:** Ánh xạ linh hoạt với 5 `user_class` cốt lõi (`it_support`, `ot_engineer`, `data_analyst`, `engineer`, `it_manager`) trong bảng `users`, lưu trữ phân cấp chi tiết tại `user_profiles` (`industry_group_code`, `industry_sector_code`, `specialization_code`).

---

## 1. Sơ đồ Cây Thư mục Ngành nghề 3 Cấp độ

```text
career-taxonomy/
├── tech-data/                                 # [L1] Công nghệ & Dữ liệu (Technology & Data)
│   ├── it-software/                           # [L2] Công nghệ thông tin (IT) & Phần mềm
│   │   ├── software-development               # [L3] Phát triển phần mềm
│   │   ├── systems-administration             # [L3] Quản trị hệ thống
│   │   ├── network-infrastructure             # [L3] Hạ tầng mạng
│   │   └── technical-operations               # [L3] Vận hành kỹ thuật
│   ├── ai-data-science/                       # [L2] Trí tuệ nhân tạo (AI) & Khoa học dữ liệu
│   │   ├── ai-model-engineering               # [L3] Xây dựng mô hình AI
│   │   ├── big-data-analytics                 # [L3] Phân tích dữ liệu lớn (Data Analytics)
│   │   └── process-automation                 # [L3] Tự động hóa quy trình
│   └── cybersecurity-fintech/                 # [L2] An ninh mạng & Công nghệ tài chính (Fintech)
│       ├── information-security               # [L3] Bảo mật thông tin
│       ├── digital-payments                   # [L3] Thanh toán số
│       └── digital-banking                    # [L3] Ngân hàng số
│
├── business-marketing-supply-chain/           # [L1] Kinh doanh, Marketing & Chuỗi cung ứng
│   ├── sales-ecommerce/                       # [L2] Kinh doanh, Bán hàng & Thương mại điện tử
│   │   ├── sales-consulting                   # [L3] Tư vấn bán hàng
│   │   ├── business-development               # [L3] Phát triển thị trường
│   │   ├── affiliate-marketing                # [L3] Affiliate Marketing
│   │   └── omnichannel-sales                  # [L3] Bán hàng đa kênh
│   ├── marketing-digital-media/               # [L2] Marketing & Truyền thông số
│   │   ├── digital-marketing                  # [L3] Digital Marketing
│   │   ├── seo                                # [L3] SEO
│   │   ├── content-creation                   # [L3] Sáng tạo nội dung
│   │   ├── advertising                        # [L3] Quảng cáo
│   │   ├── public-relations                   # [L3] PR
│   │   └── event-management                   # [L3] Tổ chức sự kiện
│   ├── logistics-supply-chain/                # [L2] Logistics & Quản lý chuỗi cung ứng
│   │   ├── transportation-coordination        # [L3] Điều phối vận tải
│   │   ├── warehouse-management               # [L3] Quản lý kho bãi
│   │   ├── import-export                      # [L3] Xuất nhập khẩu
│   │   └── supply-chain-optimization          # [L3] Tối ưu chuỗi cung ứng
│   └── finance-banking-accounting-hr/         # [L2] Tài chính, Ngân hàng, Kế toán & Nhân sự
│       ├── financial-management               # [L3] Quản trị tài chính
│       ├── investment                         # [L3] Đầu tư
│       ├── auditing                           # [L3] Kiểm toán
│       ├── insurance                          # [L3] Bảo hiểm
│       └── human-resources-management         # [L3] Quản trị nguồn nhân lực
│
├── engineering-manufacturing-construction/    # [L1] Kỹ thuật, Sản xuất & Xây dựng
│   ├── mechanical-automotive-automation/      # [L2] Cơ khí, Ô tô & Tự động hóa
│   │   ├── automotive-engineering             # [L3] Kỹ thuật ô tô
│   │   ├── mechanical-manufacturing           # [L3] Chế tạo máy
│   │   ├── production-line-operations         # [L3] Vận hành dây chuyền
│   │   └── industrial-production-systems      # [L3] Hệ thống sản xuất công nghiệp (OT/SCADA)
│   ├── architecture-construction-environment/ # [L2] Kiến trúc, Xây dựng & Môi trường
│   │   ├── architectural-design               # [L3] Thiết kế kiến trúc
│   │   ├── civil-construction                 # [L3] Thi công xây dựng
│   │   ├── construction-project-management    # [L3] Quản lý dự án
│   │   └── environmental-engineering          # [L3] Kỹ thuật môi trường
│   └── agriculture-forestry-fisheries-biotech/# [L2] Nông, Lâm, Thủy sản & Công nghệ sinh học
│       ├── modern-agriculture                 # [L3] Sản xuất nông nghiệp hiện đại
│       ├── food-processing                    # [L3] Chế biến thực phẩm
│       └── biotechnology                      # [L3] Công nghệ sinh học
│
└── health-education-services/                 # [L1] Sức khỏe, Giáo dục & Dịch vụ
    ├── healthcare-pharmacy-wellness/          # [L2] Y tế, Dược & Chăm sóc sức khỏe
    │   ├── physician                          # [L3] Bác sĩ
    │   ├── pharmacist                         # [L3] Dược sĩ
    │   ├── nursing                            # [L3] Điều dưỡng
    │   ├── clinical-laboratory                # [L3] Xét nghiệm
    │   ├── medical-technology                 # [L3] Công nghệ y tế
    │   └── beauty-aesthetics                  # [L3] Làm đẹp – Thẩm mỹ
    ├── education-training-languages/          # [L2] Sư phạm, Giáo dục & Ngôn ngữ
    │   ├── school-teaching                    # [L3] Giảng dạy các cấp
    │   ├── skills-training                    # [L3] Đào tạo kỹ năng
    │   ├── translation-interpretation         # [L3] Biên phiên dịch
    │   └── foreign-languages                  # [L3] Ngoại ngữ
    ├── hospitality-tourism-culinary/          # [L2] Du lịch, Nhà hàng, Khách sạn & Ẩm thực
    │   ├── travel-management                  # [L3] Quản trị lữ hành
    │   ├── hotel-lodging                      # [L3] Lưu trú
    │   ├── food-beverage-service              # [L3] Dịch vụ ăn uống
    │   └── hospitality-events                 # [L3] Sự kiện (Du lịch/Khách sạn)
    └── law-admin-psychology-social/           # [L2] Luật, Hành chính, Tâm lý & Khoa học xã hội
        ├── legal-compliance                   # [L3] Pháp lý
        ├── office-administration              # [L3] Hành chính văn phòng
        ├── psychology                         # [L3] Tâm lý học
        ├── journalism                         # [L3] Báo chí
        └── social-work                        # [L3] Công tác xã hội
```

---

## 2. Bảng Tổng hợp Song ngữ (4 Nhóm → 14 Ngành → 59 Chuyên ngành)

| # | Cấp 1 (`industry_group_code`) | Cấp 2 (`industry_sector_code`) | Số chuyên ngành (Cấp 3) | Nhóm `user_class` gợi ý |
| :--- | :--- | :--- | :---: | :--- |
| 1 | `tech-data` — Công nghệ & Dữ liệu | `it-software` — Công nghệ thông tin (IT) & Phần mềm | 4 | `engineer` / `it_support` |
| 2 | `tech-data` — Công nghệ & Dữ liệu | `ai-data-science` — Trí tuệ nhân tạo (AI) & Khoa học dữ liệu | 3 | `data_analyst` / `engineer` |
| 3 | `tech-data` — Công nghệ & Dữ liệu | `cybersecurity-fintech` — An ninh mạng & Công nghệ tài chính (Fintech) | 3 | `engineer` / `it_manager` |
| 4 | `business-marketing-supply-chain` — Kinh doanh, Marketing & Chuỗi cung ứng | `sales-ecommerce` — Kinh doanh, Bán hàng & Thương mại điện tử | 4 | `it_manager` |
| 5 | `business-marketing-supply-chain` — Kinh doanh, Marketing & Chuỗi cung ứng | `marketing-digital-media` — Marketing & Truyền thông số | 6 | `data_analyst` / `it_manager` |
| 6 | `business-marketing-supply-chain` — Kinh doanh, Marketing & Chuỗi cung ứng | `logistics-supply-chain` — Logistics & Quản lý chuỗi cung ứng | 4 | `it_manager` / `ot_engineer` |
| 7 | `business-marketing-supply-chain` — Kinh doanh, Marketing & Chuỗi cung ứng | `finance-banking-accounting-hr` — Tài chính, Ngân hàng, Kế toán & Nhân sự | 5 | `data_analyst` / `it_manager` |
| 8 | `engineering-manufacturing-construction` — Kỹ thuật, Sản xuất & Xây dựng | `mechanical-automotive-automation` — Cơ khí, Ô tô & Tự động hóa | 4 | `ot_engineer` / `engineer` |
| 9 | `engineering-manufacturing-construction` — Kỹ thuật, Sản xuất & Xây dựng | `architecture-construction-environment` — Kiến trúc, Xây dựng & Môi trường | 4 | `engineer` / `it_manager` |
| 10 | `engineering-manufacturing-construction` — Kỹ thuật, Sản xuất & Xây dựng | `agriculture-forestry-fisheries-biotech` — Nông, Lâm, Thủy sản & Công nghệ sinh học | 3 | `engineer` |
| 11 | `health-education-services` — Sức khỏe, Giáo dục & Dịch vụ | `healthcare-pharmacy-wellness` — Y tế, Dược & Chăm sóc sức khỏe | 6 | `engineer` |
| 12 | `health-education-services` — Sức khỏe, Giáo dục & Dịch vụ | `education-training-languages` — Sư phạm, Giáo dục & Ngôn ngữ | 4 | `it_manager` |
| 13 | `health-education-services` — Sức khỏe, Giáo dục & Dịch vụ | `hospitality-tourism-culinary` — Du lịch, Nhà hàng, Khách sạn & Ẩm thực | 4 | `it_manager` |
| 14 | `health-education-services` — Sức khỏe, Giáo dục & Dịch vụ | `law-admin-psychology-social` — Luật, Hành chính, Tâm lý & Khoa học xã hội | 5 | `it_manager` |
| **Tổng** | **4 Nhóm ngành lớn** | **14 Ngành nghề** | **59 Chuyên ngành** | **100% tương thích 5 User Classes** |

---

## 3. Quy tắc Xác thực & Sử dụng trong Hệ thống
1. **Ràng buộc phân cấp (Hierarchical Integrity):**
   - Nếu chọn `specialization_code` (Cấp 3) thì bắt buộc phải có `industry_sector_code` (Cấp 2) và `industry_group_code` (Cấp 1) tương ứng đúng nhánh.
   - Nếu chọn `industry_sector_code` (Cấp 2) thì bắt buộc `industry_group_code` (Cấp 1) phải là cha hợp lệ. Sai phân cấp trả về HTTP `422 VALIDATION_ERROR`.
2. **Nguồn dữ liệu chuẩn (Single Source of Truth):**
   - Backend định nghĩa tại `backend/app/modules/profile/taxonomy.py` và cung cấp qua `GET /api/v1/users/career-taxonomy`.
   - Frontend đồng bộ kiểu chặt tại `frontend/src/features/profile/taxonomy.ts` và render qua `CareerTaxonomySelector.tsx` xuyên suốt `/register`, `/verify-email`, `/profile` (Bước 1 — bắt buộc Cấp 1 trong Guided Mode), đồng thời cấp danh sách chip gợi ý kỹ năng nhanh **0 lượt AI** theo 4 Nhóm ngành lớn tại Bước 4 (`SkillsTab.tsx`), hiển thị breadcrumb trên `/dashboard`, `/resume`, `/career`, `/portfolio`, `/p/[slug]` và Landing Page (`/`).
3. **Làm giàu AI Gateway Context:**
   - Đường dẫn phân cấp `career_taxonomy_path` (VD: `Công nghệ & Dữ liệu / Công nghệ thông tin (IT) & Phần mềm / Quản trị hệ thống`) được tự động nạp vào block `CONTEXT` của toàn bộ tác vụ AI đa ngành (**AI Resume Analyzer, ATS CV Generator, CV-vs-JD Match, Cover Letter, AI Career Coach, AI Portfolio Generator, AI Interview Coach, Salary Intelligence & Learning Engine**).


---
# PHỤ LỤC CR-CP-001: Enterprise Control Panel (đã được Product Owner phê duyệt chủ trương)

**Phiên bản tài liệu:** 1.2-CP | **Trạng thái:** Approved for design/implementation; chưa nghiệm thu kỹ thuật hoặc khóa Production.
**Nguyên tắc:** Nội dung gốc ở trên được bảo toàn. Đây là phần bổ sung có version; không được coi mô tả hiện trạng là bằng chứng source code đã triển khai.
**Nguồn:** PRD.md, ARCHITECTURE.md, UI_UX_SPEC.md, PLAN.md, CAREER_TAXONOMY.md, UAT_AND_DR_RUNBOOK.md; Execution Architecture 14–20.
**Ưu tiên:** CP-1 RBAC/Console/Audit/Flags; CP-2 Plan/Entitlements/Payment; CP-3 AI Governance/Master Data/Analytics. Organization/Recruitment là thiết kế dự phòng, không bật trong P0.
**Giữ nguyên:** API v1, Supabase Auth, Next.js 15, FastAPI Modular Monolith, PostgreSQL 16, migration đến 013, taxonomy 4/14/59, quy trình hồ sơ 5 bước và CV 4 bước, VI/EN.
**Quy trình thay đổi:** Chỉ dùng migration cộng thêm, feature flags mặc định tắt, giữ rollback image và kiểm thử dữ liệu v1; thay đổi giá phải tạo phiên bản mới, không cập nhật ngầm thuê bao hiện hữu.

## CR-CP-001/TAX: Quản trị taxonomy không phá dữ liệu *(Đã triển khai thực tế — P9.10 | Migration `018_taxonomy_master_data`)*
Giữ nguyên 4 nhóm ngành, 14 ngành và 59 chuyên ngành (**77 node gốc** được seed tự động idempotent qua `bootstrap_admin.py`), giữ nguyên `industry_group_code`, `industry_sector_code`, `specialization_code` đang lưu.
- **Lưu trữ Master Data (`018_taxonomy_master_data` — 51 bảng):**
  - `taxonomy_nodes(id, code UNIQUE, level 1|2|3, parent_code FK, name_vi, name_en, description_vi, description_en, legacy_user_class, sort_order, is_active, version, effective_at, deleted_at, created_at, updated_at)`.
  - `taxonomy_aliases(id, old_code UNIQUE, canonical_code FK, alias_vi, alias_en, reason, effective_at, created_by, created_at)`.
- **API CRUD & Public:**
  - Public: `GET /api/v1/users/career-taxonomy` đọc cây đang `is_active = true` từ PostgreSQL (kèm mô tả & alias tìm kiếm; fallback an toàn về hằng số 4/14/59).
  - Admin (`/api/v1/admin/taxonomy/*` — RBAC `master_data:read` / `master_data:write`): `GET ""` (kèm `profile_usage_count`), `POST /nodes`, `PATCH /nodes/{id}` (tăng `version`, khóa bất biến `code`), `DELETE /nodes/{id}` (chặn `409 TAXONOMY_HAS_CHILDREN` hoặc `409 TAXONOMY_IN_USE`, chỉ soft-delete khi chưa có hồ sơ tham chiếu), `POST /aliases`, `DELETE /aliases/{id}`. Mọi thay đổi đều ghi `admin_audit_events`.
- **UI/UX đồng bộ:**
  - Control Panel `/admin/taxonomy` (`AdminTaxonomyView.tsx`): bố cục Master-Detail 2 cột, cây 3 cấp mở/đóng, lọc trạng thái, huy hiệu số hồ sơ đang dùng, CRUD VI/EN + Alias.
  - Ứng dụng (`useCareerTaxonomyQuery()` + `CareerTaxonomySelector.tsx`): tải động từ API Master Data, tích hợp **ô tìm nhanh 1 chạm (VI / EN / Alias)** tự điền đủ L1 → L2 → L3, hiển thị mô tả chuyên ngành và giữ nhãn *(Mã lưu trữ)* nếu mã cũ bị ẩn.
### Kiểm chứng thực tế (`P9.10`)
`alembic current -> 018_taxonomy_master_data (head)` (51 bảng), `alembic check` sạch, `ruff check .` (0 lỗi), `pytest -q` (`116/116 passed`, gồm `test_taxonomy_master_data.py`), `npx tsc --noEmit` + `npm run lint` (0 lỗi), `npm run build` (`28/28` routes).


---
## CR-CP-002: Ưu tiên Vietcombank và chuẩn hóa song ngữ VI/EN
**Trạng thái:** Chủ dự án đã yêu cầu thay đổi; cập nhật đặc tả để triển khai. Không mặc định nhà cung cấp thanh toán đã ký hợp đồng hoặc dịch vụ dịch máy đã đạt QA.

**Chính sách thanh toán:** Ưu tiên **chuyển khoản ngân hàng tới tài khoản Vietcombank của đơn vị vận hành** (số tài khoản, tên người thụ hưởng và thông tin ngân hàng lấy từ cấu hình bảo mật được duyệt; không tự tạo giá trị). Tạo mã tham chiếu duy nhất theo đơn, số tiền cố định và QR chuyển khoản tương thích nếu được ngân hàng/đối tác hỗ trợ. Chỉ chuyển `pending` sang `paid` sau khi có dữ liệu giao dịch đáng tin cậy từ ngân hàng/đối tác đối soát hoặc nhân sự tài chính xác minh theo quy trình hai bước; tuyệt đối không dựa vào ảnh chụp hoặc browser redirect. ZaloPay, Viettel Money, VNPay, MoMo và cổng khác **mặc định tắt**; chỉ kích hoạt từng cổng sau khi có hợp đồng/merchant credentials, sandbox test, xác thực chữ ký, refund/reconciliation, QA và phê duyệt Production.

**Chính sách ngôn ngữ:** Tiếng Việt (`vi`) là ngôn ngữ nhập liệu và nội dung gốc mặc định. Với trường văn bản nghiệp vụ hỗ trợ song ngữ, khi người dùng bấm Lưu: (1) validate và lưu bản tiếng Việt ngay trong giao dịch; (2) tạo `translation_job` cho tiếng Anh (`en`); (3) dịch bất đồng bộ qua AI Gateway hoặc dịch vụ được phê duyệt; (4) kiểm tra schema, placeholder, thuật ngữ, tên riêng, số liệu; (5) lưu bản dịch tiếng Anh gắn với phiên bản nội dung nguồn; (6) khi người dùng sửa tiếng Việt, đánh dấu bản tiếng Anh `stale` và dịch lại. Không tự dịch mã định danh, email, URL, số tiền, mã chứng chỉ hoặc tên riêng.

**Lưu trữ đề xuất:** `localized_content(entity_type, entity_id, field_name, locale, value, source_version, translation_status, reviewed_at, updated_at)` với unique `(entity_type,entity_id,field_name,locale)`; `translation_jobs(id, entity_type, entity_id, source_version, target_locale, status, attempts, error_code, created_at)`; trạng thái `pending|ready|stale|failed|needs_review`. Bản gốc tiếng Việt không bị AI ghi đè. Trường nhạy cảm (CV, lương, dữ liệu cá nhân) không tự động gửi sang dịch vụ bên ngoài nếu chưa có cơ sở xử lý và sự đồng ý phù hợp.

**Hiển thị:** Locale do người dùng chọn và được lưu trong profile/cookie; mọi menu, thông báo, validation, giá, đơn vị, ngày tháng và nội dung động phải theo cùng locale. UI labels dùng i18n dictionaries (`vi.json`, `en.json`), không gửi qua AI mỗi lần render. Nội dung động chỉ hiển thị bản `ready` khớp `source_version`; nếu bản dịch chưa sẵn sàng, hiển thị trạng thái “Đang chuẩn bị bản tiếng Anh” theo locale hoặc thông báo nhất quán, không trộn đoạn tiếng Việt vào giao diện tiếng Anh. Cho phép người dùng xem trước, chỉnh sửa bản dịch và ghi audit; QA kiểm thử chuyển ngôn ngữ không reload mất trạng thái.

**Điều kiện nghiệm thu:** (a) chuyển khoản Vietcombank sai số tiền/nội dung không kích hoạt gói; (b) một giao dịch đối soát lặp không cấp quyền hai lần; (c) cổng khác không xuất hiện khi flag tắt; (d) cập nhật tiếng Việt làm bản dịch cũ mất hiệu lực; (e) UI ở `en` không có nhãn/đoạn nghiệp vụ tiếng Việt; (f) số tiền, mã, tên riêng và ngày tháng được bảo toàn/định dạng đúng; (g) bản dịch lỗi có retry, audit và không mất dữ liệu gốc.


---

## Cập nhật Đồng bộ sau Enterprise Phase 10 (2026-12-15 — Commit `cdbec33`)

- **Trạng thái Database & Migration:** `018_taxonomy_master_data` tiếp tục là **Alembic head duy nhất** toàn hệ thống (không phát sinh schema drift trong suốt Phase 10), giữ nguyên 77 node chuẩn (`4 L1 / 14 L2 / 59 L3`) và bảng alias đa ngôn ngữ.
- **Độ ổn định CI & Fallback:** Endpoint `GET /api/v1/users/career-taxonomy` đã được xác nhận fallback an toàn về cây taxonomy tĩnh 4/14/59 khi DB tạm gián đoạn hoặc trong môi trường CI không nối DB live.
- **Chuẩn bị tích hợp Đa tổ chức tương lai (Group G):** Trong đặc tả `docs/phase10/P10_ORG_FOUNDATION.md`, bảng `organizations` đã thiết kế trường `industry_code` tham chiếu logic trực tiếp tới `career_taxonomy_nodes.code` để đồng bộ hóa phân loại ngành nghề từ cấp cá nhân lên cấp doanh nghiệp ở giai đoạn sau Gate 3/4.

---

# PHẦN 6 — UAT_AND_DR_RUNBOOK_CP_v1.2.md (UAT, DR & Release Runbook)

# CareerOS AI — UAT Sign-off, Performance & Disaster Recovery Runbook (MVP 1.0)

Tài liệu đối chiếu nghiệm thu **STS v1.0** và quy trình vận hành thực tế theo **Deployment Runbook v1.0** trước và sau khi Go-Live trên **Hetzner VPS + Cloudflare CDN**.

---

## 1. Bảng nghiệm thu 4 Kịch bản UAT cốt lõi (5 User Classes)

| Kịch bản | Nhóm người dùng đại diện | Phạm vi FR | Trạng thái Automated Test |
| :--- | :--- | :--- | :--- |
| **UAT-01: Resume Analysis & ATS CV Builder** | Đa ngành (4 Nhóm ngành) | `FR-011` – `FR-015b` (+ VI/EN PDF/DOCX) | Pass (`test_uat01_resume_upload_and_ai_ats_analysis` + `test_cv_builder_enforces_zero_hallucination_and_renders_ats_pdf_docx` + Live Gemini `1.83s`) |
| **UAT-02: Career Roadmap & Skill Gap** | Đa ngành (4 Nhóm ngành) | `FR-016` – `FR-018` (+ VI/EN, Taxonomy 3 cấp) | Pass (`test_uat02_career_roadmap_12_actions` + taxonomy roadmap test) |
| **UAT-03: Portfolio Generation (VI/EN độc lập)** | Đa ngành (4 Nhóm ngành) | `FR-019` – `FR-021` (+ VI/EN tách biệt + PDF/QR) | Pass (`test_uat03_portfolio_generation_and_assets` + `test_fr019_separate_vi_and_en_slug_collision_and_public_alternate_links`) |
| **UAT-04: Subscription Upgrade (VNPay/MoMo)** | IT Support (Free -> Premium 99k) | `FR-022` – `FR-025` | Pass (`test_uat04_free_quota_402_then_vnpay_upgrade_unlocks_premium`) |

### 1.1 Kết quả kiểm định Local Cloud-Dev, Song ngữ VI/EN, Ảnh đại diện, Cây ngành nghề 3 cấp & Portfolio Độc lập VI/EN (Phase 7)
- **Automated Test Suite:** Backend `66/66 passed` (`pytest -q`, `ruff check .` 0 lỗi — bao gồm unit test `POST /career/roadmap/{id}/draft-deliverable`, `POST /resume/match-jd`, `billing_tier="job_hunt_pass"` 49k/14 ngày, chống ảo giác 3 lớp & xuất PDF/DOCX chuẩn ATS đọc được bằng `pypdf`/`python-docx`, từ chối hồ sơ trống `422`, đăng ký bằng cây ngành nghề 3 cấp + suy diễn `user_class`, ảnh đại diện `Pillow`, tách biệt 2 phiên bản Portfolio VI/EN độc lập + `alternate_slugs` + PDF A4 đơn ngữ nhúng ảnh, cây ngành nghề chuẩn 3 cấp `4 → 14 → 59`, `GeminiProvider` tự retry khi gặp `HTTP 503`, và bật lại kiểm soát quota thực tế `AI_QUOTA_ENFORCED=true`); Frontend `tsc --noEmit` 0 lỗi, `npm run lint` 0 lỗi/0 cảnh báo, `npm run build` biên dịch thành công `15/15` routes.
- **Supabase Cloud (`ap-southeast-1`) Security & Migration Check:** `alembic current` đạt **`010_portfolio_language (head)`** (`portfolios.language` + partial unique index `uq_portfolios_user_language (user_id, language) WHERE deleted_at IS NULL`, cùng `user_profiles` gồm `avatar_url`, `avatar_object_key`, `industry_group_code`, `industry_sector_code`, `specialization_code`); toàn bộ 16 bảng nghiệp vụ + `alembic_version` đã bật **RLS** (`Supabase Security Advisor: 0 errors`), xác thực JWT **ES256 JWKS** hoạt động thực tế qua IPv4 Session Pooler.
- **Live AI Gateway Check:** Kiểm thử thực tế với `GEMINI_API_KEY` (`gemini-3.5-flash-lite` + auto-retry sang `gemini-flash-lite-latest` / `gemini-3.5-flash` khi gặp `503/429`) đạt latency **`1.83s`** (vượt chuẩn KPI `< 10s`), vượt qua kiểm định Pydantic `ATSAnalysisLLMOutput`.
- **Dashboard, Avatar, AI Career Coach Taxonomy & Dual VI/EN Portfolio Smoke Test:**
  - Dashboard đồng bộ dữ liệu thật từ 5 query (`profile`, `subscription`, `resumes`, `career`, `portfolios`), hiển thị badge phiên bản Portfolio đã xuất bản (`VI` / `EN`), tự động cập nhật bộ đếm AI Quota sau mỗi lượt AI, và hiển thị `Dev Unlimited` khi bật `AI_QUOTA_ENFORCED=false` ở `development`.
  - Ảnh đại diện tải lên từ `/profile` hiển thị đồng bộ ngay lập tức trên Topbar (`DashboardShell`), Dashboard, CV Analyzer (`AtsScoreCard`), Portfolio Builder, Public `/p/[slug]` và được nhúng trực tiếp vào file PDF Portfolio A4.
  - Cây ngành nghề 3 cấp độ (`CareerTaxonomySelector`: 4 Nhóm → 14 Ngành → 59 Chuyên ngành, xem [CAREER_TAXONOMY.md](./CAREER_TAXONOMY.md)) đã đồng bộ xuyên suốt toàn dự án: **Đăng ký (`/register`)**, **Chứng thực (`/verify-email`)**, **Đăng nhập (`POST /auth/login`)**, **Hồ sơ cá nhân (`/profile`, bỏ dropdown 5 nhóm IT cũ)**, **AI Resume Analyzer (`/resume`, nạp `career_taxonomy_path` vào AI prompt đa ngành)**, **AI Career Coach (`/career`)**, **Portfolio (`/portfolio`, `/p/[slug]`)**, **Dashboard (`/dashboard`)** và **Landing Page (`/`, 4 Nhóm ngành chuẩn)**.
  - **Portfolio VI / EN tách biệt 100% (Zero Mixed-Language):** Màn hình `/portfolio` tách 2 tab độc lập (`🇻🇳 Portfolio Tiếng Việt (VI)` & `🇬🇧 English Portfolio (EN)`) với slug, Website URL, PDF A4 và QR riêng; toàn bộ Địa điểm, Kinh nghiệm, Học vấn & Chứng chỉ được AI dịch trọn vẹn theo đúng ngôn ngữ đã chọn; trang công khai `/p/[slug]` khóa cứng 100% đơn ngữ và liên kết chéo sang đúng URL của phiên bản còn lại khi xuất bản đủ cả 2 bản.
  - **Tạo CV chuẩn ATS & Chấm điểm CV theo JD:** Màn hình `/resume` gồm 3 chế độ (`Tải lên & Phân tích CV`, `Tạo CV chuẩn ATS từ Hồ sơ` với chống ảo giác 3 lớp + Zero Mixed-Language Repair Gate, và `Chấm điểm CV theo JD` qua `POST /api/v1/resume/match-jd` trả về `%` phù hợp, từ khóa khớp/thiếu & gợi ý sửa từng đoạn).
  - **Tạo nháp tài liệu Lộ trình & Bật kiểm soát Quota thực tế:** Từng mốc lộ trình trên Dashboard & `/career` hiển thị song ngữ VI/EN (`roadmap-i18n.ts`) kèm nút **Tạo nháp tài liệu** (`POST /api/v1/career/roadmap/{id}/draft-deliverable`, sao chép & tải `.md`); `AI_QUOTA_ENFORCED=true` được kích hoạt lại cùng 3 gói dịch vụ rõ ràng trên `/billing` (Miễn phí 5 lượt/tháng, Săn việc 14 ngày 49k, Premium 30 ngày 99k kèm quyền lợi Portfolio nâng cao).
  - Nút chuyển đổi `VI | EN` hoạt động tức thì trên toàn bộ 15 routes (Landing, Auth, Workspace), giữ trạng thái qua SSR cookie `careeros_locale`.

### 1.2 Kết quả kiểm định hiện tại (Growth v2.1 & P8.8 – P8.13)
- **Automated Test Suite:** Backend **`84/84 passed`** (`pytest -q`, `ruff check .` `0` lỗi — gồm kiểm định 32 bảng DDD, 4 gói dịch vụ & 14 cờ entitlements, sửa lỗi 500 LinkedIn Sync, công thức điểm 5 bước Hồ sơ `30/25/15/20/10%`, lưu trữ lịch sử chấm JD vào DB, ánh xạ deterministic đích Hồ sơ và đồng bộ `replace`/`append` có kiểm tra giới hạn ký tự); Frontend `npx tsc --noEmit` (`0` lỗi), `npm run lint` (`0` lỗi/cảnh báo), `npm run build` (**`20/20` routes** biên dịch thành công).
- **Supabase Cloud (`ap-southeast-1`) Migration State:** `alembic current` đạt **`013_resume_jd_matches (head)`** (`32` bảng nghiệp vụ: 16 MVP + 14 Growth v2.1 + 2 P8.13 JD Match), `alembic check` xác nhận không còn sai lệch schema.
- **UI/UX & Accessibility QA:** Đạt chuẩn tương phản **WCAG 2.1 AA** (`--color-text-muted: #64748B`), `0px` tràn ngang trên Mobile `390×844` ở toàn bộ trang, đồng bộ live `document.title` song ngữ `VI / EN`.

---

## 2. Quy trình Load Test trên UAT (`STS v1.0`: 100 – 500 Concurrent Users)

```bash
pip install locust
export LOADTEST_BEARER_TOKEN="<uat_jwt_token>"
export LOADTEST_PUBLIC_SLUG="demo-engineer"

# Giai đoạn 1: 100 concurrent users (5 phút)
locust -f backend/tests/load/locustfile.py --host https://uat.careeros.ai \
  --users 100 --spawn-rate 10 --run-time 5m --headless

# Giai đoạn 2: 500 concurrent users (5 phút)
locust -f backend/tests/load/locustfile.py --host https://uat.careeros.ai \
  --users 500 --spawn-rate 25 --run-time 5m --headless
```

**Tiêu chí Pass bắt buộc:**
- API CRUD p95 **< 2.000 ms**
- AI Endpoints p95 **< 10.000 ms**
- Error Rate **< 1.0%** (`locustfile.py` tự động trả exit code `1` nếu vi phạm SLA).

---

## 3. Lịch Backup tự động, Rollback & Diễn tập DR (`RPO ≤ 24h`, `RTO ≤ 4h`)

### 3.1 Crontab Backup PostgreSQL 16 hàng ngày (`02:00 UTC`, lưu giữ 7 ngày trên Cloudflare R2)
```cron
0 2 * * * set -a && . /opt/careeros/.env && set +a && /opt/careeros/infra/scripts/backup_db.sh >> /var/log/careeros-backup.log 2>&1
```
- Bật **Bucket Versioning** trên Cloudflare R2 cho bucket `careeros-assets` (CV, PDF Portfolio, QR Code) và `careeros-backups`.

### 3.2 Quy trình Rollback khẩn cấp (< 5 phút)
```bash
# Rollback ứng dụng về Docker Image SHA ổn định trước đó
bash /opt/careeros/infra/scripts/rollback_release.sh <PREVIOUS_COMMIT_SHA>

# Rollback kèm 1 bước Alembic migration nếu release có thay đổi schema
bash /opt/careeros/infra/scripts/rollback_release.sh <PREVIOUS_COMMIT_SHA> --downgrade-db
```

### 3.3 Quy trình Diễn tập Disaster Recovery (`RTO ≤ 4h`, `RPO ≤ 24h`)
1. Khởi tạo Hetzner VPS dự phòng (Ubuntu 24.04 + Docker Engine + Docker Compose) (~15 phút).
2. Clone repository, khôi phục file `.env` từ vault bảo mật (~10 phút).
3. Khởi động `postgres`, `redis`, `qdrant` bằng `docker compose -f infra/docker-compose.prod.yml up -d postgres redis qdrant` (~5 phút).
4. Chạy `bash infra/scripts/restore_db.sh postgres/careeros_<LATEST_TIMESTAMP>.dump.enc` để giải mã AES-256 và khôi phục PostgreSQL (~10–20 phút).
5. Khởi chạy `backend`, `celery_worker`, `frontend`, `nginx`, `prometheus`, `grafana` và seed lại Qdrant benchmarks (`python -m app.modules.ai_gateway.seed_benchmarks`) (~10 phút).
6. Cập nhật bản ghi DNS A Record trên Cloudflare CDN trỏ về IP VPS mới (Cloudflare Proxy cập nhật < 2 phút).
7. Xác minh `GET https://careeros.ai/api/v1/health` trả `200 OK` và đăng nhập thành công -> Tổng thời gian thực tế dự kiến **< 1 giờ** (đạt chuẩn `RTO ≤ 4h`).

---

## 5. Kịch bản Kiểm thử 3 Gói Dịch vụ & Cơ chế Đếm Lượt AI 1:1 (P7.16)

1. **Đếm lượt AI chính xác 1:1 (Free Plan — 5 lượt/tháng):**
   - Thực hiện lần lượt 1 lần Tạo CV ATS (có Repair Gate) + 1 lần Tạo Lộ trình 12 tháng & Skill Gap (combo) + 1 lần Chấm CV theo JD + 1 lần Tạo nháp tài liệu + 1 lần Tạo Portfolio VI -> kiểm tra `/billing` hiển thị đúng **`5/5`** và **Nhật ký tiêu hao AI** liệt kê đúng 5 dòng tương ứng (không bị trừ đúp).
   - Bấm gọi AI lần thứ 6 -> nhận HTTP `402` và bật `UpgradePaywallModal` cho chọn `49.000đ/14 ngày` hoặc `99.000đ/30 ngày`.
2. **Nâng cấp Free → Gói Săn việc Ngắn hạn (`49.000đ/14 ngày`):**
   - Chọn gói 14 ngày tại `/billing` -> xác nhận tại `/billing/result?mode=sandbox` -> Dashboard & Billing hiển thị badge **`Săn việc 14 ngày` (`Còn 14 ngày`)**, AI không giới hạn (`∞`); thử tạo bản Portfolio ngôn ngữ thứ 2 hoặc gắn Tên miền riêng trả `402 FEATURE_REQUIRES_PREMIUM`.
3. **Nâng cấp Gói Săn việc Ngắn hạn → Gói Premium Tháng (`99.000đ/30 ngày`):**
   - Chọn `Premium Tháng` tại `/billing` -> xác nhận thành công -> mở khóa đồng thời 2 bản Portfolio VI & EN, lưu được `Tên miền riêng` (`PATCH /portfolio/{id}/custom-domain`), mở `/p/{slug}` và `/p/{slug}?src=qr` xác nhận `view_count` và `qr_scan_count` tăng chính xác 1:1 trên `/portfolio` và `/dashboard`.

---

## 6. Kịch bản Kiểm thử Growth v2.1 (Releases 2.0 – 2.5)
1. **AI Interview Coach (`/interview`):** Tạo phiên 5 câu (1 lượt AI) → trả lời bằng bàn phím hoặc Micro (Voice) → nhận điểm Rubric 4 tiêu chí (không trừ thêm lượt) → bấm Tổng kết để nhận Kế hoạch cải thiện & điểm sẵn sàng phỏng vấn.
2. **Salary Intelligence (`/salary`):** Chạy phân tích cho vị trí/cấp bậc/khu vực → xác nhận hiển thị `Min/Median/P75/Max` VNĐ, Skill ROI, Promotion Forecast và Trends 2024–2028.
3. **AI Cover Letter (`/resume?tab=cover-letter`) & LinkedIn Import (`/profile`):** Sinh thư ứng tuyển từ Hồ sơ + JD, sao chép/tải `.md`; dán hồ sơ hoặc tải LinkedIn PDF trên `/profile`, xem Diff và đồng bộ 1-click.
4. **Learning (`/learning`), Career Analytics (`/analytics`), Referral (`/referral`) & Kiểm thử 4 Gói Dịch vụ (`/billing` — P8.7):**
   - **Tài khoản Miễn phí (`0đ`):** Kiểm tra Sidebar hiển thị thẻ `Miễn phí · 5/5 lượt AI`, dùng được HR/Technical Interview & xem Career Health Score preview tại `/analytics`; kiểm tra `/salary`, `/learning`, LinkedIn card và mục Career Goals hiển thị thẻ khóa `Premium Tháng (99k)`.
   - **Nâng cấp Săn việc Ngắn hạn (`49.000đ/14 ngày` qua Dev Sandbox):** Kiểm tra AI không giới hạn cho CV/JD/Cover Letter/Roadmap/HR-Tech Interview; vẫn giữ khóa 2 Portfolio, LinkedIn Sync, Learning, Salary & Full Analytics.
   - **Nâng cấp Premium Tháng (`99.000đ/30 ngày`):** Kiểm tra mở khóa ngay 2 Portfolio VI & EN, Custom Domain, LinkedIn Sync, Learning Engine, Salary (`Junior → Lead`, hiển thị thẻ khóa `Professional` cho Promotion Forecast & Manager/Director), và Full Career Analytics (Success Score, Alerts, Goals).
   - **Nâng cấp Professional (`299.000đ/30 ngày`):** Kiểm tra mở khóa toàn diện Leadership & Voice Interview (Mic bật), Salary `Manager / Director` + Promotion Forecast + Negotiation Playbook, và tải xuống Báo cáo Executive Career Analytics (`.md`) tại `/analytics`.

---

## 7. Kịch bản Kiểm thử Quy trình 5 Bước Hồ sơ (`/profile`) & 4 Bước CV / Đồng bộ JD (`/resume` — P8.10 – P8.13)
1. **Quy trình 5 bước Hồ sơ (`/profile` — P8.10–P8.11):**
   - Tài khoản mới bắt đầu ở chế độ **Khởi tạo 5 bước**: chỉ mở Bước 1, bấm Bước 3–5 hiển thị cảnh báo lý do cần hoàn thành bước trước; lưu Bước 1 hợp lệ (`Họ và tên` + `Nhóm ngành Cấp 1` + `Vị trí mục tiêu`) chỉ mở tiếp Bước 2.
   - Đang sửa dở một ô rồi bấm chuyển bước / `Quay lại` / `Bỏ qua`: hiển thị hộp xác nhận 3 nút (*Lưu & Chuyển bước* / *Bỏ thay đổi & Chuyển* / *Ở lại*); kiểm tra điểm tổng 5 bước luôn khớp 1:1 thanh `%` đầu trang.
2. **Quy trình 4 bước CV thân thiện người mới (`/resume` — P8.12):**
   - Mặc định mở Bước 1 (*Tạo CV chuẩn ATS*) kèm 2 lối vào nhanh (*Chưa có CV? Bước 1* vs *Đã có file CV? Bước 2*).
   - Kiểm tra **Context Carry-over**: tạo CV ở Bước 1 → bấm sang Bước 2 thấy sẵn CV đó → chấm ATS → sang Bước 3 dán JD → sang Bước 4 thấy sẵn CV, Vị trí mục tiêu và nội dung JD; đổi `VI ↔ EN` trên header không mất dữ liệu đang nhập.
3. **Lưu trữ DB Lịch sử Chấm JD & Đồng bộ vào Hồ sơ (`/resume` Bước 3 → `/profile` — P8.13):**
   - Chấm độ phù hợp theo JD → bấm `F5` reload trang → quay lại Bước 3 thấy kết quả vừa chấm tự động tải lại từ DB (`resume_jd_matches` / `resume_jd_suggestions`); chấm thêm JD thứ 2 để kiểm tra dropdown chọn lại lịch sử các lần chấm cũ.
   - Bấm **`Đồng bộ vào Hồ sơ`** trên 1 thẻ gợi ý → chọn mục đích (`Tóm tắt chuyên môn` hoặc mục `Kinh nghiệm làm việc` cụ thể) và chế độ `Thay thế` / `Bổ sung` → xem trước Trước → Sau → xác nhận → thẻ chuyển sang badge **`Đã đồng bộ`**, không trừ lượt AI, sang `/profile` thấy nội dung mới đúng vị trí.


---
# PHỤ LỤC CR-CP-001: Enterprise Control Panel (đã được Product Owner phê duyệt chủ trương)

**Phiên bản tài liệu:** 1.2-CP | **Trạng thái:** Approved for design/implementation; chưa nghiệm thu kỹ thuật hoặc khóa Production.
**Nguyên tắc:** Nội dung gốc ở trên được bảo toàn. Đây là phần bổ sung có version; không được coi mô tả hiện trạng là bằng chứng source code đã triển khai.
**Nguồn:** PRD.md, ARCHITECTURE.md, UI_UX_SPEC.md, PLAN.md, CAREER_TAXONOMY.md, UAT_AND_DR_RUNBOOK.md; Execution Architecture 14–20.
**Ưu tiên:** CP-1 RBAC/Console/Audit/Flags; CP-2 Plan/Entitlements/Payment; CP-3 AI Governance/Master Data/Analytics. Organization/Recruitment là thiết kế dự phòng, không bật trong P0.
**Giữ nguyên:** API v1, Supabase Auth, Next.js 15, FastAPI Modular Monolith, PostgreSQL 16, migration đến 013, taxonomy 4/14/59, quy trình hồ sơ 5 bước và CV 4 bước, VI/EN.
**Quy trình thay đổi:** Chỉ dùng migration cộng thêm, feature flags mặc định tắt, giữ rollback image và kiểm thử dữ liệu v1; thay đổi giá phải tạo phiên bản mới, không cập nhật ngầm thuê bao hiện hữu.

## CR-CP-001/UAT: Ma trận kiểm thử bổ sung
| ID | Kịch bản | Kết quả kỳ vọng |
|---|---|---|
| CP-T01 | Candidate gọi admin API | 403, không lộ dữ liệu |
| CP-T02 | Operator tự gán Super Admin | Bị từ chối, audit |
| CP-T03 | User A đọc order User B | 403/404 không tiết lộ |
| CP-T04 | Tạo gói thiếu chu kỳ | 422, không publish |
| CP-T05 | Admin tự phê duyệt giá mình tạo | Từ chối |
| CP-T06 | Sửa giá sau khi đã bán | Tạo version mới, order cũ không đổi |
| CP-T07 | Quota gọi đồng thời 20 lần | Không vượt giới hạn hoặc trừ trùng |
| CP-T08 | Callback giả chữ ký | Không ghi paid |
| CP-T09 | Callback hợp lệ gửi lặp 10 lần | Một giao dịch, một entitlement |
| CP-T10 | Redirect success nhưng webhook thất bại | Giữ pending |
| CP-T11 | Chuyển khoản sai nội dung/số tiền | Vào hàng đợi đối soát, không auto paid |
| CP-T12 | Refund sau khi kích hoạt | Áp dụng policy, ghi ledger và audit |
| CP-T13 | Kill switch cổng lỗi | Ngừng tạo giao dịch mới, đơn cũ vẫn truy vấn |
| CP-T14 | Rollback feature flag | Hiệu lực không deploy, audit đủ |
| CP-T15 | Đổi taxonomy label | Mã và hồ sơ cũ giữ nguyên |
| CP-T16 | Migration từ snapshot v1 | Không mất bảng/row, ứng dụng v1 vẫn chạy |

### DR và go-live
Backup trước migration, xác minh checksum, thử restore ở môi trường cách ly; RPO ≤24h, RTO ≤4h là mục tiêu cần chứng minh. Canary 5%→25%→100%; theo dõi error rate, paid-vs-settled mismatch, duplicate webhook, audit failures. Rollback image/flag trước; không tự downgrade schema phá dữ liệu. P0/P1 phải hết trước go-live.
### Ký nghiệm thu
Product Owner: phê duyệt giá/quyền lợi; Architect: bảo mật/schema; QA: bằng chứng test; Finance: đối soát; Operations: DR và giám sát. Chưa ký thì trạng thái vẫn là `Implementation approved; production pending verification`.


---
## CR-CP-002: Ưu tiên Vietcombank và chuẩn hóa song ngữ VI/EN
**Trạng thái:** Chủ dự án đã yêu cầu thay đổi; cập nhật đặc tả để triển khai. Không mặc định nhà cung cấp thanh toán đã ký hợp đồng hoặc dịch vụ dịch máy đã đạt QA.

**Chính sách thanh toán:** Ưu tiên **chuyển khoản ngân hàng tới tài khoản Vietcombank của đơn vị vận hành** (số tài khoản, tên người thụ hưởng và thông tin ngân hàng lấy từ cấu hình bảo mật được duyệt; không tự tạo giá trị). Tạo mã tham chiếu duy nhất theo đơn, số tiền cố định và QR chuyển khoản tương thích nếu được ngân hàng/đối tác hỗ trợ. Chỉ chuyển `pending` sang `paid` sau khi có dữ liệu giao dịch đáng tin cậy từ ngân hàng/đối tác đối soát hoặc nhân sự tài chính xác minh theo quy trình hai bước; tuyệt đối không dựa vào ảnh chụp hoặc browser redirect. ZaloPay, Viettel Money, VNPay, MoMo và cổng khác **mặc định tắt**; chỉ kích hoạt từng cổng sau khi có hợp đồng/merchant credentials, sandbox test, xác thực chữ ký, refund/reconciliation, QA và phê duyệt Production.

**Chính sách ngôn ngữ:** Tiếng Việt (`vi`) là ngôn ngữ nhập liệu và nội dung gốc mặc định. Với trường văn bản nghiệp vụ hỗ trợ song ngữ, khi người dùng bấm Lưu: (1) validate và lưu bản tiếng Việt ngay trong giao dịch; (2) tạo `translation_job` cho tiếng Anh (`en`); (3) dịch bất đồng bộ qua AI Gateway hoặc dịch vụ được phê duyệt; (4) kiểm tra schema, placeholder, thuật ngữ, tên riêng, số liệu; (5) lưu bản dịch tiếng Anh gắn với phiên bản nội dung nguồn; (6) khi người dùng sửa tiếng Việt, đánh dấu bản tiếng Anh `stale` và dịch lại. Không tự dịch mã định danh, email, URL, số tiền, mã chứng chỉ hoặc tên riêng.

**Lưu trữ đề xuất:** `localized_content(entity_type, entity_id, field_name, locale, value, source_version, translation_status, reviewed_at, updated_at)` với unique `(entity_type,entity_id,field_name,locale)`; `translation_jobs(id, entity_type, entity_id, source_version, target_locale, status, attempts, error_code, created_at)`; trạng thái `pending|ready|stale|failed|needs_review`. Bản gốc tiếng Việt không bị AI ghi đè. Trường nhạy cảm (CV, lương, dữ liệu cá nhân) không tự động gửi sang dịch vụ bên ngoài nếu chưa có cơ sở xử lý và sự đồng ý phù hợp.

**Hiển thị:** Locale do người dùng chọn và được lưu trong profile/cookie; mọi menu, thông báo, validation, giá, đơn vị, ngày tháng và nội dung động phải theo cùng locale. UI labels dùng i18n dictionaries (`vi.json`, `en.json`), không gửi qua AI mỗi lần render. Nội dung động chỉ hiển thị bản `ready` khớp `source_version`; nếu bản dịch chưa sẵn sàng, hiển thị trạng thái “Đang chuẩn bị bản tiếng Anh” theo locale hoặc thông báo nhất quán, không trộn đoạn tiếng Việt vào giao diện tiếng Anh. Cho phép người dùng xem trước, chỉnh sửa bản dịch và ghi audit; QA kiểm thử chuyển ngôn ngữ không reload mất trạng thái.

**Điều kiện nghiệm thu:** (a) chuyển khoản Vietcombank sai số tiền/nội dung không kích hoạt gói; (b) một giao dịch đối soát lặp không cấp quyền hai lần; (c) cổng khác không xuất hiện khi flag tắt; (d) cập nhật tiếng Việt làm bản dịch cũ mất hiệu lực; (e) UI ở `en` không có nhãn/đoạn nghiệp vụ tiếng Việt; (f) số tiền, mã, tên riêng và ngày tháng được bảo toàn/định dạng đúng; (g) bản dịch lỗi có retry, audit và không mất dữ liệu gốc.


---
## Bổ sung `P9.10` (2026-12-14): UAT & Rollback cho Master Data Career Taxonomy (`018_taxonomy_master_data`)
- **Kịch bản Kiểm thử Nghiệm thu (`backend/tests/unit/test_taxonomy_master_data.py` — PASS 116/116):**
  1. Seed idempotent đủ **77 node gốc (`4 L1 / 14 L2 / 59 L3`)** không thiếu/trùng.
  2. Tạo mới node L3 dưới L2 hợp lệ, cập nhật nhãn VI/EN tăng `version` và ghi `admin_audit_events`.
  3. Chặn xóa cứng node đang có hồ sơ tham chiếu (`409 TAXONOMY_IN_USE`) và node còn nhánh con (`409 TAXONOMY_HAS_CHILDREN`).
  4. Chặn trùng alias (`409 ALIAS_ALREADY_EXISTS`); ẩn node (`is_active=false`) loại khỏi lựa chọn mới nhưng hồ sơ lịch sử vẫn hiển thị bình thường.
- **Quy trình Rollback `018 → 017`:**
  ```bash
  cd backend
  alembic downgrade 017_bilingual_content_engine
  ```
  *(Xóa sạch 2 bảng additive `taxonomy_aliases` & `taxonomy_nodes`; `GET /api/v1/users/career-taxonomy` tự động fallback về cây chuẩn 4/14/59 tĩnh, không ảnh hưởng dữ liệu `user_profiles`.)*


---

## Cập nhật UAT, DR & Release Gate sau Enterprise Phase 10 (2026-12-15 — Commit `cdbec33`)

### 1. Bộ Kiểm thử Nghiệm thu tự động (139/139 Backend + 3/3 Playwright Local E2E)
- **Group A (`test_phase10_group_a_security.py` — 11 tests):** Maker-Checker chặn tự duyệt (`403 SELF_APPROVAL_FORBIDDEN`), Step-Up MFA `aal2` cho `plans:publish`/`payments:refund`/`rbac.roles:assign`, kiểm tra JWT `iss`/`aud`, Rate Limit Admin & Billing, chặn dev payment endpoint trên Production.
- **Group B (`test_phase10_group_b_readiness.py` — 2 tests):** Kiểm chứng `GET /api/v1/health/dependencies` và Prometheus metrics.
- **Group C (`test_phase10_group_c_vietcombank.py` — 8 kịch bản):** Thanh toán đúng, sai số tiền, sai mã tham chiếu, thiếu thông tin, trùng `bank_txn_id`, thanh toán chậm sau hạn, đơn hết hạn, hoàn tiền.
- **Group D (`test_phase10_group_d_bilingual.py` + `frontend/e2e/bilingual.spec.ts`):** Lưu VI không mất dữ liệu khi lỗi dịch, audit `i18n.consent.updated`, chặn retry sensitive chưa consent (`403`), Playwright E2E xác minh 0 lỗi console & 0 lọt chữ Việt khi chuyển sang EN.
- **Group E (`test_phase10_group_e_ai_finops.py`):** Idempotent quota reservation không trừ trùng, tự hoàn lượt khi lỗi, KPI `/admin/ai-ops/summary` và ngưỡng cảnh báo 20% / 25% (`auto_action_disabled=True`).
- **Group F (`test_phase10_group_f_revenue.py`):** Xác minh loại trừ `pending`/`refunded` khỏi thực thu, loại trừ gói 14 ngày `job_hunt_pass` khỏi MRR, và xuất Finance CSV đúng múi giờ `Asia/Ho_Chi_Minh` (`+07:00`) + UTC.

### 2. Quy trình Pre-flight & Diễn tập Backup/Restore DR (B3)
- **Kiểm tra trước triển khai Production:**
  ```bash
  python infra/scripts/preflight_prod.py
  ```
- **Diễn tập Backup & Restore trên Staging/VPS Linux (bắt buộc trước Go-Live Production):**
  ```bash
  bash infra/scripts/rehearse_dr_isolated.sh
  ```
  - Mục tiêu nghiệm thu: `RPO ≤ 24 giờ`, `RTO ≤ 4 giờ`, kiểm tra toàn vẹn số bảng & `alembic_version = 018_taxonomy_master_data` trên DB khôi phục cách ly.

### 3. Trạng thái Release Gate hiện hành (`docs/phase10/P10_GO_NO_GO.md`)
- **Staging (`v1.2.0-rc1`):** **GO** (đủ bằng chứng kiểm thử kỹ thuật).
- **Production:** **CONDITIONAL NO-GO** cho tới khi hoàn tất 2 hạng mục vận hành: **(1) Log diễn tập DR (`B3`) trên Staging/VPS** và **(2) Giao dịch thử nghiệm Vietcombank thật + phê duyệt Finance (`C4`)**.

