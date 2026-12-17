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
