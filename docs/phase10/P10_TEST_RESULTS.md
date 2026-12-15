# P10.1 — Báo cáo Kết quả Chạy Kiểm thử Thực tế (`P10_TEST_RESULTS.md`)

- **Nguyên tắc:** 100% số liệu dưới đây được chạy trực tiếp trong phiên kiểm toán P10.1 trên cùng trạng thái mã nguồn (không sửa source code, không dùng lại kết quả lịch sử).
- **Git SHA:** `6eec20a78738d29194ebc6dc02b50da451197428` (branch `main`, dirty working tree — xem `P10_GIT_AUDIT.md`)
- **Môi trường:** Windows 11 · Python `3.15.2` (`.venv`) · Node.js `22` / Next.js `15.5.29` · PostgreSQL `17.12` (Supabase live)
- **Thời điểm thực thi:** `2026-12-15 09:02–09:04 +07:00`

## 1. Bảng Tổng hợp Kết quả Kiểm thử

| Hạng mục | Lệnh thực thi | Exit Code | Passed | Failed | Skipped | Duration |
|---|---|---:|---:|---:|---:|---|
| **Backend Lint** | `ruff check .` | `0` | All checks passed | 0 | 0 | < 1s |
| **Backend Tests** (Unit + Integration + Security) | `pytest -q` | `0` | **116** | **0** | **0** | `3.03s` |
| **Alembic Heads** | `alembic heads` | `0` | 1 head (`018_taxonomy_master_data`) | 0 | 0 | ~1s |
| **Alembic Current** | `alembic current` | `0` | `018_taxonomy_master_data (head)` | 0 | 0 | ~2s |
| **Alembic Drift Check** | `alembic check` | `0` | `No new upgrade operations detected.` | 0 | 0 | ~8s |
| **Frontend TypeScript** | `npx tsc --noEmit` | `0` | 0 errors | 0 | 0 | ~8s |
| **Frontend ESLint** | `npm run lint` | `0` | `No ESLint warnings or errors` | 0 | 0 | ~7s |
| **Frontend Production Build** | `npm run build` | `0` | `28/28` static pages / `27` routes | 0 | 0 | ~51s |
| **Frontend E2E (Playwright)** | *(Chưa cấu hình)* | N/A | 0 | 0 | 0 | Không tồn tại `playwright.config.*` hoặc `*.spec.ts` |

## 2. Phạm vi Đã kiểm thử vs Chưa kiểm thử
- **Đã kiểm thử tự động (`116/116 pytest`):**
  - OWASP & UAT (`9` tests): JWT expiry/tampering, IDOR resume/roadmap, CORS/security headers, webhook HMAC & amount tampering, UAT-01..UAT-04.
  - Control Panel RBAC & Dynamic Config (`7` tests): 6 roles, 21 permissions, `403` candidate/self-escalation, feature flag & config rollback, audit redaction.
  - Plan Catalog & Quota Ledger (`5` tests): 4-eyes approval, immutable published version, retry-safe quota reservation.
  - Vietcombank Billing (`6` tests): unconfigured `VCB_*` guard, VietQR payload, disabled gateways `403`, mismatch blocks activation, idempotent approve, audited refund.
  - Bilingual Engine (`5` tests): protected token preservation, Vietnamese leakage rejection, stale invalidation, timeout retry & VI preservation, sensitive consent guard.
  - Taxonomy Master Data (`6` tests): 4/14/59=77 counts, CRUD L3, immutable code, `409 TAXONOMY_IN_USE`, `409 TAXONOMY_HAS_CHILDREN`, `409 ALIAS_ALREADY_EXISTS`.
  - Phase 6 Security & OpenAPI (`3` tests) + MVP & Growth v2.1 unit tests (`75` tests).
- **Chưa có kiểm thử tự động (chuyển P10.2–P10.6):**
  - Playwright E2E full-route VI/EN (`P10.6`).
  - Diễn tập restore PostgreSQL & đo RTO/RPO (`P10.2`).
  - Test tải Locust/k6 đo API p95 < 2s trên staging (`P10.2`).
  - Test giao dịch chuyển khoản Vietcombank giá trị nhỏ thật (`P10.3`).
