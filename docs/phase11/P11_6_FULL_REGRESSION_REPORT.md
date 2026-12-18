# P11.6.1–P11.6.2 — BÁO CÁO KIỂM THỬ HỒI QUY TOÀN HỆ THỐNG (FULL REGRESSION)

**Baseline SHA:** `c933e34` + `test_phase11_wave_c_payment_acceptance.py`  
**Ngày thực thi:** 2026-12-18  
**Trạng thái:** **`PASS`** (Backend, Frontend, Playwright E2E, Live Browser QA, Database Schema)

---

## Tổng hợp Kết quả Hồi quy Thực tế

| Nhóm kiểm thử | Lệnh / Công cụ | Kết quả thực tế | Exit Code | Trạng thái |
|---|---|---|---:|---|
| **Backend Ruff Lint** | `ruff check .` | `All checks passed!` (`0` lỗi) | `0` | `PASS` |
| **Backend Pytest Suite (`WC-019`)** | `pytest -q` | **`171/171 PASSED`** (`30.45s`, +4 test Wave C payment idempotency) | `0` | `PASS` |
| **PostgreSQL Schema Integrity (`WC-026`)** | `python scripts/verify_schema_integrity.py` + `alembic check` | `021_career_governance_reviews`, `67` bảng, `91` FKs, `0` drift, `0` orphans | `0` | `PASS` |
| **Frontend Typecheck & Lint** | `npx tsc --noEmit && npm run lint` | `0` lỗi TypeScript · `0` lỗi ESLint | `0` | `PASS` |
| **Frontend Production Build (`WC-020`)** | `npm run build` | **`36/36` trang tĩnh PASS** | `0` | `PASS` |
| **Playwright E2E (`WC-021..WC-023`)** | `npm run test:e2e` (`bilingual.spec.ts`) | **`4/4 PASSED`** (`3.6s`) — VI↔EN không trộn nhãn, form giữ nguyên, 8 route bảo vệ redirect sạch, mobile `375px` 0 overflow | `0` | `PASS` |
| **Live Browser QA (`/profile` & `/resume`)** | Chrome DevTools Audit | **5/5 PASSED** — 11/11 Nghề L4 + 9/9 Cấp bậc UUID thật, `CareerContextBar` đồng bộ, 0px tràn nút, CV có tiền tố `YYYYMMDD_HHMM_` | `0` | `PASS` |
