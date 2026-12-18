# P11 WAVE C — BÁO CÁO MA TRẬN KIỂM THỬ WC-001 → WC-030

**Ngày thực thi:** 2026-12-18 · **Môi trường:** Local Isolated + Read-Only Audit (0 tác động Production)

| Test ID | Nội dung | Môi trường | Kết quả thực tế | Exit Code | Bằng chứng | Trạng thái |
|---|---|---|---|---:|---|---|
| **WC-001** | Wave A Acceptance | Repo / GitHub | Wave A = `BLOCKED` (`P11.1.6` & PR runner) | N/A | `P11_WAVE_A_ACCEPTANCE_REPORT.md` | **`BLOCKED`** |
| **WC-002** | Wave B Acceptance | Repo / VPS | Wave B = `BLOCKED` (Chưa có Linux VPS/TLS) | N/A | `P11_WAVE_B_ACCEPTANCE_REPORT.md` | **`BLOCKED`** |
| **WC-003** | Payment Gateway Configuration | Local API `:8000` | `payos` Primary P0, `ready=True`, `0` secret lộ | `0` | `P11_5_PAYOS_PRODUCTION_CONFIGURATION.md` | `PASS` |
| **WC-004** | payOS Merchant Verification | Live API `#37246` | Create & Cancel link VietQR thật `CODE: 00` | `0` | `P11_5_PAYOS_PRODUCTION_CONFIGURATION.md` | `PASS` *(API)* |
| **WC-005** | HTTPS Webhook | Chưa có Domain Prod | Chờ cấp phát VPS & TLS Production | N/A | `P11_3_NETWORK_TLS_SECURITY_REPORT.md` | **`BLOCKED`** |
| **WC-006** | Webhook Registration | Chưa có Domain Prod | Chờ phê duyệt & đăng ký trên `my.payos.vn` | N/A | `P11_5_PAYOS_PRODUCTION_CONFIGURATION.md` | **`BLOCKED`** |
| **WC-007** | Valid Signature | Pytest Isolated | HMAC-SHA256 hợp lệ kích hoạt `status='paid'` | `0` | `test_payos_payment_gateway.py` | `PASS` |
| **WC-008** | Invalid / Missing Signature | Pytest Isolated | Trả `401 PAYOS_INVALID_SIGNATURE`, `0` kích hoạt | `0` | `test_phase11_wave_c_payment_acceptance.py` | `PASS` |
| **WC-009** | Modified Payload | Pytest Isolated | Payload bị sửa `amount` bị từ chối `401` | `0` | `test_phase11_wave_c_payment_acceptance.py` | `PASS` |
| **WC-010** | Amount Mismatch | Pytest Isolated | Thiếu tiền bị chặn, `0` kích hoạt `Subscription` | `0` | `test_payos_payment_gateway.py` | `PASS` |
| **WC-011** | Unknown Order | Pytest Isolated | `orderCode` lạ trả không khớp, `0` kích hoạt | `0` | `test_phase11_wave_c_payment_acceptance.py` | `PASS` |
| **WC-012** | Duplicate Webhook (10x tuần tự) | Pytest Isolated | `1` lần `paid`, `9` lần `already_processed` | `0` | `test_phase11_wave_c_payment_acceptance.py` | `PASS` |
| **WC-013** | Concurrent Webhooks (20x song song) | Pytest Async | `1` lần `paid`, `19` lần `already_processed`, `0` double activation | `0` | `test_phase11_wave_c_payment_acceptance.py` | `PASS` |
| **WC-014** | Subscription Activation | Pytest Suite | Kích hoạt đúng gói & thời hạn theo `PlanVersion` | `0` | `P11_5_SUBSCRIPTION_QUOTA_INTEGRITY.md` | `PASS` |
| **WC-015** | Quota Integrity | Pytest Suite | `quota_reservations` chống trừ trùng retry | `0` | `P11_5_SUBSCRIPTION_QUOTA_INTEGRITY.md` | `PASS` |
| **WC-016** | Payment Ledger & Audit | Pytest Suite | Ghi nhận đầy đủ `PaymentWebhookInbox` & `AdminAuditEvent` | `0` | `P11_5_SUBSCRIPTION_QUOTA_INTEGRITY.md` | `PASS` |
| **WC-017** | Real Money Transaction | Production | Chưa thực hiện (thiếu Wave A/B GO & Finance approval) | N/A | `P11_5_REAL_TRANSACTION_ACCEPTANCE.md` | **`BLOCKED`** |
| **WC-018** | Finance Reconciliation | Production | Chờ giao dịch thật `WC-017` để đối chiếu sao kê | N/A | `P11_5_FINANCE_RECONCILIATION.md` | **`BLOCKED`** |
| **WC-019** | Backend Regression | Local Python 3.12 | **`171/171 PASSED`** (`30.45s`), `ruff` `0` lỗi | `0` | `P11_6_FULL_REGRESSION_REPORT.md` | `PASS` |
| **WC-020** | Frontend Build | Local Node 22 | `tsc` `0`, `lint` `0`, `build` **`36/36` trang PASS** | `0` | `P11_6_FULL_REGRESSION_REPORT.md` | `PASS` |
| **WC-021** | Playwright E2E | Local Chrome | **`4/4 PASSED`** (`3.6s`) | `0` | `P11_6_FULL_REGRESSION_REPORT.md` | `PASS` |
| **WC-022** | Bilingual VI/EN | Playwright E2E | `0` trộn tiếng Việt trong EN, giữ form khi đổi ngôn ngữ | `0` | `P11_6_FULL_REGRESSION_REPORT.md` | `PASS` |
| **WC-023** | Responsive UX | Playwright + Live QA | Mobile `375px` `0` overflow; nút `/resume` `0px` tràn | `0` | `P11_6_FULL_REGRESSION_REPORT.md` | `PASS` |
| **WC-024** | RBAC / Step-Up MFA | Pytest Suite | 6 vai trò, 21 quyền, `aal2` MFA & Maker-Checker PASS | `0` | `P11_6_SECURITY_ACCEPTANCE.md` | `PASS` |
| **WC-025** | Security Scan | Local Git + `npm audit` | `0` exposed secrets; 2 High breaking major đã deferred | `0` | `P11_WAVE_A_SECURITY_FINDINGS.md` | `PASS` |
| **WC-026** | Database Integrity | Local PG 17.12 | `67` bảng, `91` FKs, `0` drift, `0` orphans | `0` | `verify_schema_integrity.py` | `PASS` |
| **WC-027** | DR B3 Evidence | Local PG 17.12 / VPS | PG 17.12 `RTO 69.62s` (`PASS`); Linux VPS bash drill (`BLOCKED`) | `0` | `P11_4_DR_REHEARSAL_B3_REPORT.md` | **`BLOCKED`** *(VPS)* |
| **WC-028** | Application Rollback | Local Pytest / Staging | Unit test PASS; Staging Docker drill (`BLOCKED`) | `0` | `P11_4_APPLICATION_ROLLBACK_RUNBOOK.md` | **`BLOCKED`** *(Staging)* |
| **WC-029** | Production Approval | GitHub & Governance | Chưa có chữ ký phê duyệt PO / Finance / SRE / Security | N/A | `P11_FINAL_GO_NO_GO.md` | **`BLOCKED`** |
| **WC-030** | Final Go/No-Go Decision | Governance | Đã lập quyết định trung thực **`NO-GO / BLOCKED`** | `0` | `P11_FINAL_GO_NO_GO.md` | `PASS` |
