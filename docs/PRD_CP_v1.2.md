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
