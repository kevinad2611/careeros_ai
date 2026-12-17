# P0.1 — PROJECT AUDIT REPORT (CAREEROS AI CROSS-INDUSTRY v2.0)

**Chế độ thực thi:** STRICTLY READ-ONLY AUDIT  
**Ngày kiểm toán:** 2026-12-16  
**Repository:** `https://github.com/kevinad2611/careeros_ai.git`  
**Branch / HEAD:** `main` @ `cdbec33249f00a393cac8ffbc069c0ad47e1fc5d`  
**Git Tags:** Chưa có tag nào được tạo (`git tag --list` rỗng; `v1.2.0-rc1` chưa gắn).  
**Working Tree so với `cdbec33`:** Có 10 file tài liệu trong `docs/` chưa commit (6 file `*CP_v1.2.md` đã cập nhật + 4 file mới: `CAREEROS_CP_v1.2_MASTER_CONSOLIDATED.md`, `CAREEROS_PROJECT_MASTER_DOSSIER.md`, `DATABASE_SCHEMA_CURRENT.md`, `database_schema_current.sql`). **0 thay đổi source code runtime**.

---

## 1. Xác minh Bộ Tài liệu Baseline Bắt buộc (Mục 2)

| Tài liệu được yêu cầu đối chiếu | Tồn tại trong repo? | Đường dẫn thực tế / Ghi chú |
|---|---|---|
| `CAREEROS_PROJECT_MASTER_DOSSIER.md` | **CÓ (Verified)** | `docs/CAREEROS_PROJECT_MASTER_DOSSIER.md` |
| `DATABASE_SCHEMA_CURRENT.md` | **CÓ (Verified)** | `docs/DATABASE_SCHEMA_CURRENT.md` |
| `CAREER_TAXONOMY.md` / `CAREER_TAXONOMY_CP_v1.2.md` | **CÓ (Verified)** | `docs/CAREER_TAXONOMY.md`, `docs/CAREER_TAXONOMY_CP_v1.2.md` |
| `P10_ORG_FOUNDATION.md` (Phase 11 Multi-Org) | **CÓ (Verified)** | `docs/phase10/P10_ORG_FOUNDATION.md` |
| `CareerOS_AI_Production_Career_Database_Design_v2.0.md` | **KHÔNG TỒN TẠI** | **GAP-DOC-01 (High):** Chưa được nạp vào `docs/`; chỉ có yêu cầu tóm tắt trong Master Prompt. |
| `CareerOS_AI_Control_Panel_UIUX_Detailed_Specification_v1.0.md` | **KHÔNG TỒN TẠI** | **GAP-DOC-02 (Medium):** Chưa có trong `docs/`. |
| `CareerOS_AI_Control_Panel_Review_UIUX_Implementation_Plan_v1.0.md` | **KHÔNG TỒN TẠI** | **GAP-DOC-03 (Medium):** Chưa có trong `docs/`. |
| `CareerOS_AI_Enterprise_Cross_Industry_Consolidation_Proposal_v2.0.md` | **KHÔNG TỒN TẠI** | **GAP-DOC-04 (High):** Chưa có trong `docs/`. |

> **Kết luận trung thực:** 4 tài liệu đề xuất v2.0 chưa có trong repository. Không được coi đề xuất ngoài repo là đặc tả đã khóa; PO cần cung cấp hoặc phê duyệt đặc tả rút gọn từ `P0_DATABASE_GAP_ANALYSIS.md` và `P0_IMPLEMENTATION_BACKLOG.md` trước khi chạy Wave 1.

---

## 2. Xác minh Tình trạng Skill UI/UX Pro Max & Superpowers (Read-Only)

| Công cụ / Skill | Trạng thái hiện tại | Bằng chứng |
|---|---|---|
| Node.js / npm | **Sẵn sàng** | `Node v26.14.0`, `npm 12.2.3` |
| `uipro` CLI (UI/UX Pro Max) | **Chưa cài đặt** | `Get-Command uipro` = `False` |
| `ui-ux-pro-max` skill (Global & Repo) | **Chưa cài đặt** | Không tồn tại ở `C:\Users\admin-kevin\.gemini\config\skills\ui-ux-pro-max` và `.agents\skills\ui-ux-pro-max` |
| `superpowers` skill/plugin (Global & Repo) | **Chưa cài đặt** | Không tồn tại ở global/repo (có sẵn trên Marketplace: `antigravity-plugins-partners/plugin/superpowers`) |

*(Tuân thủ nghiêm ngặt P0 Read-Only: KHÔNG chạy `npm install` hay `uipro init` trong bước P0.)*

---

## 3. Phát hiện Trọng yếu về Hardcoded IT/OT & Rào cản Đa ngành

| Mã | Mức độ | File & Dòng / Symbol | Bằng chứng thực tế | Tác động | Đề xuất xử lý |
|---|---|---|---|---|---|
| **P0-IT-01** | **CRITICAL** | `frontend/src/features/auth/schemas.ts:3-17` (`USER_CLASS_OPTIONS`), `backend/app/modules/auth/models.py:26` (`User.user_class`) | `USER_CLASS_OPTIONS` hardcode đúng 5 persona IT/OT (`it_support`, `ot_engineer`, `data_analyst`, `engineer`, `it_manager`). | Người lao động phổ thông, điều dưỡng, giáo viên, đầu bếp, sinh viên bị ép chọn persona IT/OT sai thực tế. | Bổ sung `career_goal_intent` & `career_stage` configuration-driven; giữ cột `user_class` tương thích ngược (default `general`). |
| **P0-IT-02** | **CRITICAL** | `frontend/src/features/auth/schemas.ts:31-34` (`registerFormSchema.industry_group_code`) | `industry_group_code.min(1, "Vui lòng chọn Nhóm ngành nghề (Cấp 1)")` bắt buộc chọn ngành ngay lúc đăng ký. | Vi phạm trải nghiệm Step 1: người chưa biết bắt đầu từ đâu hoặc học sinh/sinh viên bị kẹt ở màn hình đăng ký. | Cho phép đăng ký nhanh theo 4 mục tiêu (`tìm việc / phát triển / chuyển nghề / chưa rõ`), không bắt buộc chọn ngành ngay. |
| **P0-IT-03** | **HIGH** | `backend/app/modules/ai_gateway/seed_benchmarks.py:86` (`ROLE_BENCHMARKS`) | Benchmark ngành `business-marketing-supply-chain` (`Digital Marketing / Growth Manager`) vẫn bị gán cứng `"user_class": "it_manager"`; nhiều kỹ năng mẫu vẫn nghiêng về `Kubernetes`, `CKAD`, `Azure`. | Sai lệch ngữ cảnh RAG/benchmark cho nhóm phi công nghệ. | Chuyển sang `occupation_id` + `role_skills` configuration-driven theo L4. |
| **P0-IT-04** | **HIGH** | `backend/app/modules/analytics/service.py:122,275-294` (`NO_ATS_SCORE`, `LOW_ATS_SCORE`) | `Career Health Score` lấy trực tiếp `ats_score` (ngưỡng 75) làm thước đo bắt buộc cho mọi ngành nghề. | Lao động phổ thông, đầu bếp, điều dưỡng, giáo viên không tuyển qua ATS doanh nghiệp IT bị đánh giá sai năng lực. | Tách `profile_readiness_score` theo cấu hình `occupation` (ATS chỉ là 1 trong nhiều rubric tùy nghề). |
| **P0-IT-05** | **HIGH** | `backend/app/modules/portfolio/service.py:103`, `backend/app/core/i18n.py:21` | Prompt AI hardcode ví dụ thuật ngữ IT (`Microsoft 365, Azure AD, Power BI, SQL, AWS, Cisco, ITIL, Kubernetes, CISSP`). | AI có xu hướng thiên vị văn phong IT khi sinh Portfolio hoặc dịch nội dung cho ngành Y tế, Giáo dục, Ẩm thực. | Chuyển sang truyền `occupation_glossary` động từ dữ liệu nghề L4. |
| **P0-IT-06** | **MEDIUM** | `frontend/src/features/growth/components/CareerAnalyticsWorkspace.tsx:430-431`, `frontend/src/features/career/roadmap-i18n.ts:46` | Placeholder cứng `"VD: Thăng chức IT Manager / Đạt mức lương 65 triệu..."` và từ điển lộ trình có mục cứng `"interactive power bi it operations dashboard (.pbix file)"`. | Gây cảm giác sản phẩm chỉ dành cho dân IT khi người dùng ngành khác mở trang. | Dùng placeholder và mẫu lộ trình thích ứng theo `occupation_id` / ngành đang chọn. |
| **P0-IT-07** | **MEDIUM** | `backend/app/modules/profile/models.py:51-52` (`linkedin_url`, `github_url`), `frontend/src/features/profile/` | Trường `github_url` và `LinkedInImportCard` hiển thị nổi bật cho mọi tài khoản, kể cả người không làm phần mềm. | Gây nhiễu UX cho lao động tay nghề, điều dưỡng, giáo viên, nhân viên kinh doanh. | Ẩn/hiện trường `github_url`, `linkedin_url`, `education` theo cấu hình `occupation.profile_fields_config`. |

---

## 4. Trạng thái Hạ tầng & Kiểm thử Baseline (Đã xác minh)
- **Backend:** 135 file `.py`, 19 modules, 110 API ops / 98 paths, **139/139 pytest PASS**, `ruff check` 0 lỗi.
- **Frontend:** 170 file `.ts/.tsx`, 28 `page.tsx`, **31 static pages build PASS**, `tsc`/`lint` 0 lỗi, **3/3 Playwright local E2E PASS**.
- **Database Live:** PostgreSQL `17.12`, 52 bảng (`51` nghiệp vụ + `alembic_version`), head `018_taxonomy_master_data`, **0 Schema Drift**, **77 taxonomy nodes** (`4 L1 / 14 L2 / 59 L3`), hiện có `1` user, `1` profile, `3` resumes, `1` roadmap, `0` salary_reports.
- **Rủi ro Production Phase 10 còn mở:** B3 (DR rehearsal trên VPS Linux) và C4 (giao dịch thật Vietcombank + ký duyệt Finance) vẫn ở trạng thái **Pending Staging/Finance**.
