# BÁO CÁO RÀ SOÁT, ĐỒNG NHẤT DỮ LIỆU ĐỘNG & TỐI ƯU GIAO DIỆN `/dashboard` — `/career`

- **Dự án:** CareerOS AI
- **Phạm vi:** Trang Tổng quan (`/dashboard`), Cố vấn Sự nghiệp AI (`/career`), Backend `career` module & Banner hạn mức AI dùng chung
- **Ngày thực hiện:** 2026-12-20
- **Trạng thái nghiệm thu:** **PASS (5/5 kiểm chứng trình duyệt thực tế Desktop 1280×800 & Mobile 375×812 · 172/172 Backend Pytest PASS · 36/36 Next.js Build PASS · 0 ESLint warnings/errors)**

---

## 1. Hiện trạng & Vấn đề cốt lõi đã kiểm toán

Qua kiểm toán trực tiếp trên trình duyệt (`http://localhost:3000/dashboard`, `http://localhost:3000/career`) và đối chiếu mã nguồn backend/frontend, phát hiện **5 vấn đề cốt lõi**:

| # | Mức độ | Vấn đề phát hiện | Tác động thực tế tới người dùng |
|---|---|---|---|
| **1** | **P0 (Dữ liệu)** | `CareerService.generate_roadmap()` và `analyze_skill_gap()` tạo thêm bản ghi mới vào `career_roadmaps` / `skill_gaps` thay vì ghi đè lộ trình cũ. | Khi người dùng tạo lộ trình mới, dữ liệu cũ vẫn tồn tại; nếu `analyze_skill_gap` chưa chạy hoặc lỗi, `get_latest_career_state()` có thể ghép lộ trình mới với `SkillGap` của mục tiêu cũ. |
| **2** | **P0 (Nghiệp vụ)** | `Danh sách khởi động nhanh` trên `/dashboard` hiển thị sai thứ tự (`CV` trước `Hồ sơ`) và báo `100%` (gạch ngang toàn bộ `4/4`) ngay cả khi lộ trình mới tích `0/12` mốc và CV mới nhất chưa chấm điểm ATS. | Người dùng có cảm giác đã hoàn tất `100%` dù thực tế còn việc cần làm (`CV mới nhất chưa chấm ATS`, `0/12 mốc lộ trình`). |
| **3** | **P1 (UX/Tương tác)** | Nút hình tròn (`○`) bên cạnh mỗi mốc trong khối `Hành động Lộ trình sự nghiệp` trên `/dashboard` chỉ là icon tĩnh bên trong thẻ `<Link href="/career">`. | Người dùng bấm vào hình tròn để tích hoàn thành mốc nhưng bị chuyển trang sang `/career` thay vì lưu trạng thái ngay. |
| **4** | **P1 (Đồng nhất)** | Banner cảnh báo lượt AI trên cả `/dashboard` và `/career` vẫn ghi `"qua VNPay / MoMo"` dù hệ thống đã chuyển sang thanh toán `VietQR tự động (payOS)`. | Gây mâu thuẫn thông tin giữa `/dashboard`, `/career` và `/billing`. |
| **5** | **P2 (Bố cục & Mobile)** | KPI Card 3 cắt chữ `Giám đốc CNTT` thành `Giá...`; trên Mobile `375px`, 3/4 dòng Khởi động nhanh bị cắt dấu `...` và tab `"Chứng chỉ gợi ý"` trên `/career` bị tràn khỏi khung nhìn (`right: 449px`). | Giảm khả năng quan sát tiến độ trực quan trên màn hình hẹp. |

---

## 2. Các thay đổi kỹ thuật đã triển khai

### 2.1. Backend — Đảm bảo nguyên tắc "1 Lộ trình hoạt động duy nhất (Ghi đè nguyên tử)"
- **[`backend/app/modules/career/service.py`](../backend/app/modules/career/service.py):**
  - Trong `CareerService.generate_roadmap()`: trước khi lưu lộ trình mới, thực thi xóa nguyên tử (`DELETE`) các bản ghi `SkillGap` và `CareerRoadmap` cũ của `user.id` trong cùng một giao dịch PostgreSQL, đồng thời ghi `replaced_roadmaps_count` và `replaced_skill_gaps_count` vào Audit Log.
  - Trong `CareerService.analyze_skill_gap()`: tự động liên kết `roadmap_id` với lộ trình duy nhất đang hoạt động của người dùng (nếu `payload.roadmap_id` chưa truyền) và ghi đè `SkillGap` cũ của `user.id`.
  - Trong `CareerService.get_latest_career_state()`: ràng buộc chặt `latest_skill_gap` phải khớp `roadmap.id` (hoặc khớp `target_role` nếu là bản ghi độc lập chưa gắn `roadmap_id`), loại bỏ hoàn toàn nguy cơ hiển thị chéo giữa lộ trình mới và điểm sẵn sàng cũ.
- **[`backend/tests/unit/test_career_module.py`](../backend/tests/unit/test_career_module.py) & [`backend/tests/integration/test_uat_scenarios.py`](../backend/tests/integration/test_uat_scenarios.py):**
  - Bổ sung unit test `test_single_active_roadmap_overwrites_previous_roadmap_and_skill_gap` kiểm chứng `DELETE FROM skill_gaps`, `DELETE FROM career_roadmaps`, và chỉ có đúng 1 `CareerRoadmap` được lưu sau mỗi lần tạo mới.

### 2.2. Frontend — Khởi động nhanh động 100%, Bố cục trực quan & Tích mốc trực tiếp
- **[`frontend/src/features/dashboard/components/CareerDashboard.tsx`](../frontend/src/features/dashboard/components/CareerDashboard.tsx):**
  - Sắp xếp lại **4 bước Khởi động nhanh** theo đúng trình tự sự nghiệp chuẩn:
    1. **Bước 1 — Hoàn thiện Hồ sơ cá nhân (`/profile`):** `%` lấy trực tiếp từ `profile.completeness_score` + trạng thái gắn Nghề L4 (`occupation_explicitly_set`).
    2. **Bước 2 — CV chuẩn ATS (`/resume`):** `100%` nếu CV mới nhất đã chấm điểm ATS; `75%` kèm cảnh báo nhẹ nếu đã có CV chấm trước đó nhưng CV mới nhất chưa chấm; `50%` nếu mới tải file; `0%` nếu chưa có CV.
    3. **Bước 3 — Lộ trình 12 tháng duy nhất & Thực thi mốc (`/career`):** `0%` nếu chưa tạo; giới hạn `50%` kèm cảnh báo nếu lệch mục tiêu mới (`roadmap_out_of_sync`); khi đồng bộ tính **`20%` (đã khởi tạo + Skill Gap) + `80% × (mốc đã xong / tổng số mốc)`** (ví dụ `0/12 = 20%`, `1/12 = 27%`, `12/12 = 100%`). Tự động cập nhật tức thì khi tích mốc hoặc khi tạo lộ trình mới ghi đè.
    4. **Bước 4 — Website Portfolio + PDF + Mã QR (`/portfolio`):** `100%` khi đã xuất bản và đồng bộ; `75%` khi cần đồng bộ chức danh mới (`portfolio_out_of_sync`); `50%` khi bản nháp; `0%` khi chưa tạo.
  - Tự động gắn nhãn **`Tiếp theo`** và dòng gợi ý hành động cho bước đầu tiên chưa đạt `100%`.
  - Bố cục lưới `xl:grid-cols-4` / `sm:grid-cols-2` / 1 cột trên Mobile, chữ xuống dòng tự nhiên (**0 cắt chữ `...`**).
- **[`frontend/src/features/dashboard/components/DashboardActivityPanels.tsx`](../frontend/src/features/dashboard/components/DashboardActivityPanels.tsx):**
  - Đưa **`Hành động Lộ trình sự nghiệp`** lên **cột trái (vị trí trọng tâm)** kèm badge `X/12` trực tiếp; đưa **`Lịch sử phân tích CV`** sang cột phải.
  - Gắn `useToggleMilestoneMutation()` trực tiếp vào nút hình tròn của từng mốc hành động để người dùng **tích hoàn thành mốc ngay trên `/dashboard`** (`PATCH /api/v1/career/roadmap/{id}/milestones`) mà không bị chuyển trang.
- **[`frontend/src/features/dashboard/components/DashboardKpiGrid.tsx`](../frontend/src/features/dashboard/components/DashboardKpiGrid.tsx):**
  - Bổ sung thanh tiến trình trực quan trong KPI Card 3 (`Lộ trình sự nghiệp`) và hiển thị đầy đủ chuỗi `Chuyên viên Công nghệ Thông tin → Giám đốc CNTT` (`line-clamp-2`, không còn cắt thành `Giá...`).
- **[`frontend/src/features/career/hooks/use-career.ts`](../frontend/src/features/career/hooks/use-career.ts):**
  - Khi tạo lộ trình mới, phân tích Skill Gap hoặc tích mốc, đồng bộ invalidate thêm `CAREER_CONTEXT_KEY` để `CareerContextBar`, `/dashboard` và `/career` cập nhật cùng lúc.
- **[`frontend/src/features/career/components/CareerCoachWorkspace.tsx`](../frontend/src/features/career/components/CareerCoachWorkspace.tsx) & [`frontend/src/lib/i18n/dictionaries/common.ts`](../frontend/src/lib/i18n/dictionaries/common.ts):**
  - Cho thanh 3 tab trên `/career` tự xuống dòng (`flex-wrap`) trên Mobile `375px` để không bị cắt khuất tab `"Chứng chỉ gợi ý"`.
  - Cập nhật nội dung `QuotaBanner` (VI & EN) từ `"qua VNPay / MoMo"` thành `"qua VietQR tự động"` / `"via instant VietQR"`.

---

## 3. Bằng chứng kiểm thử & Nghiệm thu thực tế

| Hạng mục kiểm thử | Lệnh / Phạm vi | Kết quả |
|---|---|---|
| **Backend Ruff & Pytest** | `ruff check` + `pytest -q` (toàn bộ repo) | **PASS — 172/172 passed** (bao gồm `test_single_active_roadmap_overwrites_previous_roadmap_and_skill_gap`) |
| **Frontend TypeScript, ESLint & Build** | `npx tsc --noEmit` + `npm run lint` + `npm run build` | **PASS — 0 errors, 0 ESLint warnings, 36/36 trang** |
| **Live Browser E2E — Banner & Copy** | `/dashboard` & `/career` | **PASS** — Hiển thị `"qua VietQR tự động"`, `0` xuất hiện `"VNPay / MoMo"` |
| **Live Browser E2E — Khởi động nhanh động** | `/dashboard` Desktop `1280×800` & Mobile `375×812` | **PASS** — Thứ tự `1. Hồ sơ (100%) → 2. CV ATS (75%, Tiếp theo) → 3. Lộ trình (20%, 0/12 mốc) → 4. Portfolio (100%)` · Tổng `2/4 hoàn tất · 74%` · **0 cắt chữ trên Mobile** |
| **Live Browser E2E — Tích mốc trực tiếp & đồng bộ chéo** | Bấm mốc `Q1 · T1` ngay trên `/dashboard` | **PASS** — Gọi `PATCH .../milestones [200]` tại chỗ (không chuyển trang), KPI nhảy `0/12 → 1/12`, Bước 3 Khởi động nhanh nhảy `20% → 27%`, sau đó bỏ tích lại về `0/12` (`20%`) đồng bộ 100% giữa `/career` và `/dashboard` |
| **Live Browser E2E — Mobile & Console** | `/dashboard` & `/career` ở `1280×800` và `375×812` | **PASS** — `scrollWidth <= innerWidth`, tab `/career` gọn trong `375px`, **0 console errors/warnings** |
