# CareerOS AI — Enterprise Cross-Industry Consolidation Proposal v2.0

**Phiên bản:** 2.0 (PO Approved — 2026-12-16)  
**Phạm vi:** Chuyển hóa CareerOS AI từ nền tảng có các giả định IT/OT sang **Personal Career Operating System đa ngành nghề** phục vụ mọi nhóm người lao động (chưa có tay nghề, có tay nghề, học sinh/sinh viên, chuyên viên, kỹ sư, chuyên gia IC, quản lý, lãnh đạo, người chuyển nghề).

---

## 1. 4 Trụ cột Hợp nhất v2.0
1. **Configuration-Driven Career Domain (L1–L4):** 1 kiến trúc dữ liệu duy nhất điều khiển linh hoạt trường hồ sơ (`profile_config_json`), tiêu chí đánh giá (`rubric_config_json`), thuật ngữ chuyên ngành (`glossary_json`), và yêu cầu pháp lý (`is_regulated`) thay vì hardcode theo IT/OT.
2. **Trải nghiệm Đơn giản cho Người dùng Phổ thông:**
   - **Bước 1 (Bắt đầu):** Chọn 1 trong 4 mục tiêu (*Tìm việc / Phát triển nghề hiện tại / Chuyển nghề / Chưa biết bắt đầu từ đâu*) — không ép chọn nghề ngay lúc đăng ký.
   - **Bước 2 (Hồ sơ):** Adaptive Profile Wizard — không bắt buộc GitHub, LinkedIn hay bằng đại học cho mọi nghề.
   - **Bước 3–4 (CV & Kiểm tra CV):** 2 lối vào rõ (*Tạo CV từ hồ sơ* vs *Tải CV sẵn*) + rubric đánh giá thích ứng theo nghề (không lấy ATS Score làm thước đo duy nhất).
   - **Bước 5–6 (Kế hoạch & Phát triển):** Hiển thị 3 hành động ưu tiên tiếp theo, lộ trình đa nhánh (IC / Quản lý / Chuyển nghề).
3. **Bảo toàn 100% Nền tảng Đã Kiểm chứng:** Giữ nguyên Modular Monolith, 4 gói thương mại (`0 / 49k / 99k / 299k`), Vietcombank P0 + Maker-Checker, RBAC + Step-Up MFA `aal2`, AI FinOps, Revenue Analytics, và Bilingual Engine.
4. **Kiểm chứng Thực tế trên 7 Persona Đại diện:** Lao động phổ thông, Kỹ thuật viên OT, Nhân viên kinh doanh, Điều dưỡng, Giáo viên, Đầu bếp, và Sinh viên chưa có kinh nghiệm (dữ liệu mẫu luôn gắn cờ `draft` / `unverified` cho tới khi qua thẩm định 2 người).
