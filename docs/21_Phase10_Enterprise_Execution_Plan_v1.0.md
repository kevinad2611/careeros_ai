# CareerOS AI - Phase 10: Enterprise Operations Hardening

**Mã:** P10-EXEC-001 | **Phiên bản:** 1.0 | **Ngôn ngữ:** VI | **Trạng thái:** Dự thảo thực thi, chờ phê duyệt thiết kế và Go-Live | **Ngày lập:** 15/12/2026

## 0. Cơ sở và phạm vi

- Baseline: `PLAN_CP_v1.2.md` (P9.1–P9.11 được tài liệu ghi Done; P9.12 Ready, chưa có chữ ký Go-Live), `PRD.md`, `ARCHITECTURE.md`, `UI_UX_SPEC.md`, `CAREER_TAXONOMY.md`, `UAT_AND_DR_RUNBOOK.md` và CR-CP-001/002.
- Không có quyền truy cập repo hoặc môi trường Production trong gói tài liệu này. Các số liệu 110/110, 116/116, 27/27, 28/28 và head 017/018 là **bằng chứng được báo cáo**, không phải xác minh độc lập. Phải chạy lại trên cùng commit/môi trường.
- Mục tiêu Phase 10: nghiệm thu Control Panel v1.2 và vận hành thương mại an toàn; gia cố thanh toán Vietcombank, RBAC, VI/EN, AI FinOps, dashboard doanh thu; chỉ **thiết kế** Organization Foundation, không kích hoạt Recruiter Portal/Job Board.
- Team: 1 Product Owner (quyết định), 1 Solution Architect (kiến trúc/security), 1 Full-stack (triển khai), 1 QA (kiểm thử), Finance/Operations tham gia nghiệm thu thanh toán/DR. Ước lượng 8 tuần cho P0/P1 nếu không có thay đổi lớn; phụ thuộc đối tác ngân hàng và môi trường thật.

## 1. Các sai lệch phải đóng ngay

| ID | Dấu hiệu trong PLAN | Cách xác minh | Quyết định khi lệch |
|---|---|---|---|
| GAP-01 | `018_taxonomy_master_data` nhưng báo cáo sau ghi head `017_bilingual_content_engine` | `alembic heads`, `alembic current -v`, `alembic history -v`, SQL `select version_num from alembic_version` trên DEV/UAT | Không migrate PROD trước khi có sơ đồ chain, backup, biên bản |
| GAP-02 | 49/51 bảng, 110/116 tests, 27/28 routes | Chạy lại từ một SHA; xuất DB inventory, pytest report, Next build manifest | Chỉ dùng số liệu cùng SHA trong release evidence |
| GAP-03 | P9.10 ghi AI Ops + master data nhưng minh chứng thiên về taxonomy | Kiểm tra API model/quota/cost/alerts và admin screens | Tách AI Ops thành P10.7 nếu thiếu |
| GAP-04 | P9.12 Ready nhưng không có bằng chứng tiền thật | Sandbox và giao dịch giá trị nhỏ được phép, đối soát/hoàn tiền | No-Go thanh toán tự động nếu không có dữ liệu đối soát đáng tin |
| GAP-05 | UI song ngữ nhưng chưa có E2E full route | Crawl route theo vi/en và so sánh snapshots | Chặn release nếu nhãn hệ thống trộn ngôn ngữ |

## 2. Quy tắc Definition of Ready và Done

**Ready:** Có mã yêu cầu, owner, tài liệu nguồn, file tác động, sơ đồ dữ liệu, rủi ro, test case, phương án rollback. **Done:** PR reviewed, ruff/pytest/tsc/lint/build xanh cùng SHA, test bảo mật, migration rehearsal, telemetry, cập nhật docs và QA evidence. **Production Accepted:** PO + Architect + QA + Finance (nếu thanh toán) + Operations ký; không tự suy ra từ Done.

## 3. Kế hoạch theo tuần và đầu ra

| Tuần | Mã | Công việc thực thi | Owner | Đầu ra/cổng |
|---|---|---|---|---|
| 1 | P10.1 | Baseline reconciliation: SHA, heads, schema, routes, flags, tests, secret inventory (chỉ tên), DR status | Architect+Dev+QA | `P10_BASELINE_REPORT.md`, sai lệch được phân loại |
| 2 | P10.2 | Release gate: runbook canary, migration/restore rehearsal, audit permissions, monitoring alerts | Architect+QA+Ops | `P10_GO_NO_GO.md` và bằng chứng restore |
| 3 | P10.3 | Vietcombank end-to-end: order, reference, statement import/approved source, maker-checker, idempotency | Dev+Finance+QA | `P10_PAYMENT_EVIDENCE.md`, không paid từ ảnh/redirect |
| 4 | P10.4/P10.5 | Refund/mismatch/expired/replay + RBAC/MFA/IDOR/audit hardening | Dev+Architect+QA | Security & financial exception report |
| 5 | P10.6 | VI/EN regression: static dictionary, dynamic source version, stale, PII consent, forms and PDFs | Dev+QA | `P10_I18N_REPORT.md`, route matrix |
| 6 | P10.7 | AI cost: billable vs internal, tokens/model/feature, alerts, fair-use, provider outage | Dev+Architect | `P10_AI_FINOPS.md`, dashboard có đối soát |
| 7 | P10.8 | Revenue metrics: paid/refunded/pending, MRR, subscription cohorts, finance export | Dev+Finance+QA | `P10_REVENUE_METRICS.md`, SQL và test fixtures |
| 8 | P10.9/P10.10 | Organization foundation chỉ thiết kế; architecture consistency review, release decision | Architect+PO+QA | `P10_ORG_FOUNDATION.md`, ADR, quyết định có chữ ký |

## 4. Work packages có thể giao Antigravity

### P10.1 - Baseline Reconciliation (P0, 5 SP)
- Chốt `git rev-parse HEAD`, branch, tags; chạy `git status --short`, `alembic heads`, `alembic current -v`, `alembic check`, `ruff check .`, `pytest -q`, `npx tsc --noEmit`, `npm run lint`, `npm run build` trong đúng thư mục dự án; ghi exit code, SHA, môi trường, thời gian.
- SQL chỉ đọc: liệt kê bảng qua `information_schema.tables`, thống kê migration và index; không in PII, secret.
- Kiểm tra 018 có nối tiếp 017 không; 51 bảng và 28 routes có tồn tại trên cùng SHA không.
- Acceptance: báo cáo mỗi chênh lệch có evidence path, severity, owner, disposition; không còn xung đột head chưa giải thích.

### P10.2 - Production Readiness (P0, 8 SP)
- Checklist: TLS, CORS, JWT ES256 JWKS, RLS hoặc backend row scoping, RBAC, admin MFA, secrets, feature flags, migrations, backup encryption, R2 versioning, alerting, rollback.
- Diễn tập restore DB trên môi trường cô lập; đo thời gian thực, kiểm tra checksum và số bản ghi; RPO <=24h, RTO <=4h là mục tiêu cần chứng minh.
- Canary 5% -> 25% -> 100% chỉ sau khi ký; rollback image/flag trước, không tự Alembic downgrade phá dữ liệu.
- Acceptance: không Critical/High, runbook có người trực, go/no-go ký; nếu chưa có chứng cứ thì No-Go.

### P10.3 - Vietcombank Payment Verification (P0, 8 SP)
- Kiểm tra cấu hình `VCB_*` từ secret store, tên thụ hưởng, tài khoản, amount/currency, order reference unique, expiry; không đưa số tài khoản/secret vào log.
- Xác định **nguồn đối soát được phép**: API ngân hàng/đối tác, file sao kê đã xác thực hoặc maker-checker thủ công. VietQR chỉ là hướng dẫn thanh toán, không phải webhook xác nhận.
- Test giao dịch giá trị nhỏ được PO/Finance cho phép: đúng tiền+mã, thiếu/sai mã, thiếu/thừa tiền, chuyển trùng, nhận chậm, pending quá hạn, hoàn tiền; đối chiếu số dư với ledger.
- Acceptance: 100% tình huống sai không cấp entitlement; lặp 10 lần chỉ ghi một paid và một lần cấp quyền; có chứng cứ đối soát và người phê duyệt.

### P10.4 - Payment Exception & Recovery (P0, 5 SP)
- State machine `pending -> paid|expired|cancelled`; refund/dispute qua event/ledger, không xóa giao dịch gốc. Có `reconciliation_items` mismatch queue, SLA xử lý, phân quyền maker-checker, lý do quyết định.
- Chặn refund vượt số đã trả; idempotency cho approve/refund; cảnh báo giao dịch pending >24h (ngưỡng đề xuất).
- Acceptance: test concurrency, duplicate, mismatch, partial refund nếu nghiệp vụ hỗ trợ; reconciliation daily delta=0 hoặc có ticket giải trình.

### P10.5 - Admin Security Hardening (P0, 8 SP)
- Kiểm tra 6 vai trò/21 quyền thực tế; bảng matrix role-action-scope. Negative tests: candidate gọi admin, operator tự cấp super_admin, user A đọc order B, admin đọc PII không có mục đích, cross-tenant giả lập.
- Bắt buộc step-up MFA cho publish plan, refund, gán quyền cao; audit append-only, redaction, IP/trace, before/after không chứa secret.
- Acceptance: 100% negative tests chặn, không Critical/High trong scan và review; không chỉ dựa vào ẩn menu.

### P10.6 - Bilingual E2E Quality (P0, 8 SP)
- Lập route inventory từ Next build; với mỗi route kiểm tra vi/en: title, menu, label, validation, empty/error/loading, giá, ngày, email, PDF, CV, Portfolio, Admin.
- Lưu VI source trước, EN async theo `source_version`; sửa VI làm EN stale; en chỉ hiển thị ready hoặc thông báo EN, không fallback lẫn VI. Không dịch mã, URL, tiền, tên riêng.
- PII: không gửi CV/lương/transcript ra dịch vụ bên ngoài khi thiếu cơ sở xử lý/đồng ý; kiểm tra retry và mất kết nối.
- Acceptance: tất cả route quan trọng đạt, không mất form state khi đổi locale, không trộn nhãn hệ thống; có ảnh chụp và test tự động.

### P10.7 - AI FinOps & Reliability (P1, 8 SP)
- Bảng số liệu: requests, succeeded, billable, input/output tokens, cost VND, model, feature, fallback, latency p50/p95, errors; phân biệt lượt nội bộ không tính quota.
- Đối soát token/cost với hóa đơn nhà cung cấp theo kỳ; lưu tỷ giá, bảng giá model theo version; không suy ra giá trị chính xác từ ước tính token nếu thiếu billing.
- Budget theo user/plan/feature, cảnh báo 20% doanh thu và escalation 25% theo chính sách; ngưỡng cần PO/Finance duyệt.
- Acceptance: dashboard truy vết tới usage logs, test retry không trừ quota đôi, provider outage có fallback và lỗi rõ.

### P10.8 - Commercial Analytics (P1, 8 SP)
- Định nghĩa `cash_collected`, `recognized_revenue`, `MRR`, `refund_amount`, `paid_conversion`, `payment_success_rate`; MRR chỉ gồm subscription recurring hợp lệ, không cộng đơn pending hoặc gói 14 ngày một lần như recurring nếu chưa có gia hạn tự động.
- SQL views và test fixtures: đơn pending, paid, refund, upgrade, gia hạn, chargeback, trial; đối soát với payment ledger.
- Acceptance: tổng tiền đã thu - hoàn tiền khớp đối soát theo kỳ; dashboard hiển thị nguồn, múi giờ Asia/Ho_Chi_Minh và thời gian cập nhật.

### P10.9 - Organization Foundation Design Only (P2, 5 SP)
- ERD đề xuất: `organizations`, `organization_members`, `organization_invitations`, `organization_roles`, `departments`, `teams`, `organization_audit`.
- Tenant boundary: mỗi query scoped `organization_id`; người dùng có thể thuộc nhiều tổ chức; dữ liệu CV cá nhân không tự chia sẻ; phân quyền theo vai trò+resource; audit cross-tenant.
- Deliverable: DDD, API draft, threat model, 10 test scenarios; không migration production, không tuyển dụng/Job Board trong Phase 10.

### P10.10 - Architecture Review & Approval (P0, 3 SP)
- Kiểm tra ma trận PRD -> capability -> context -> API -> DB -> test -> evidence; rà ADR và danh sách change requests.
- Quyết định riêng cho Production v1.2 và việc mở Organization Foundation; ký PO, Architect, QA, Finance, Operations.
- Acceptance: tất cả P0 đóng; P1 có owner/target; risk register không có rủi ro nghiêm trọng chưa được chấp nhận.

## 5. KPI và tiêu chí go/no-go

| Nhóm | Tiêu chí | Cách đo | Nếu không đạt |
|---|---|---|---|
| Security | 0 Critical/High; 100% IDOR negative tests pass | pytest + ZAP/manual review | No-Go |
| Payment | 0 cấp quyền sai; webhook/reconciliation idempotent | transaction fixtures + kiểm thử có kiểm soát | No-Go |
| Migration | Head thống nhất, upgrade/restore thành công | Alembic + restore logs | No-Go |
| Availability | Mục tiêu >=99,5% sau vận hành | uptime monitor theo tháng | Điều chỉnh SLA dựa dữ liệu |
| API | p95 <2s cho non-AI ở tải chấp thuận | k6/Locust | Tối ưu hoặc giảm rollout |
| AI | Schema pass, fallback, p95 được báo cáo | golden tests + telemetry | Tắt feature lỗi |
| Locale | 100% màn hình P0 không trộn VI/EN | Playwright snapshots | Chặn phát hành màn hình lỗi |
| Finance | Đối soát có giải trình 100% mismatch | ledger + sao kê | Không tự động paid |

## 6. Jira import mapping và dependency

- Epic `P10-RELEASE`: P10.1 -> P10.2 -> P10.10.
- Epic `P10-PAYMENT`: P10.3 -> P10.4 -> P10.10.
- Epic `P10-SECURITY-I18N`: P10.5, P10.6 -> P10.10.
- Epic `P10-OPERATIONS`: P10.7 -> P10.8 (có thể song song khi data contract ổn định).
- Epic `P10-ORG-DESIGN`: P10.9 -> P10.10.
- Mỗi Jira Story: ID, mục tiêu, scope, dependencies, impacted files, acceptance criteria, test evidence, rollback, owner, estimate, status.

## 7. Hướng dẫn Antigravity - prompt thực thi an toàn

> Đọc `PLAN_CP_v1.2.md` và tài liệu Phase 10 này. Đầu tiên chỉ thực hiện P10.1 trên repository thực tế: kiểm kê SHA, Alembic heads/current, bảng, routes, tests; tạo `docs/P10_BASELINE_REPORT.md` có bằng chứng lệnh và đường dẫn file. Không sửa schema, cấu hình Production hoặc gói giá trong P10.1. Sau đó triển khai từng P10.x theo dependency; mỗi task phải có test trước/sau, migration additive, API diff, UI VI/EN, audit, rollback và báo cáo thực tế. Dừng khi thiếu credential/nguồn đối soát ngân hàng, migration phá dữ liệu, thay đổi giá hoặc lỗi Critical/High. Không tự ký Go-Live.

## 8. Biểu mẫu phê duyệt

| Vai trò | Phạm vi | Người ký | Ngày | Trạng thái |
|---|---|---|---|---|
| Product Owner | Phạm vi, giá, ưu tiên | Chưa ký | - | Pending |
| Solution Architect | Kiến trúc, bảo mật, migration | Chưa ký | - | Pending |
| QA | Test/UAT/Regression | Chưa ký | - | Pending |
| Finance | Vietcombank, đối soát, refund | Chưa ký | - | Pending |
| Operations | Backup, rollback, monitoring | Chưa ký | - | Pending |

**Chỉ khi có chữ ký và bằng chứng, đổi trạng thái từ Draft sang Approved rồi mới Locked.**
