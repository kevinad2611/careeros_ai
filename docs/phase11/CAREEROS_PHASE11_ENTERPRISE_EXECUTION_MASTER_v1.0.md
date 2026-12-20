# CAREEROS AI — PHASE 11 ENTERPRISE PRODUCTION READINESS & CONTROLLED GO-LIVE

**Phiên bản:** 1.0 | **Ngày lập:** 17/12/2026 | **Trạng thái:** APPROVED TO START / PRODUCTION NO-GO  
**Chương trình:** Wave A (P11.1–P11.2), Wave B (P11.3–P11.4), Wave C (P11.5–P11.6)  
**Baseline ứng viên:** `main` tại `52e3af0`, tag `v2.0.0-rc2` (theo báo cáo kiểm toán; cần xác minh remote).  
**Quyền phê duyệt:** Chủ dự án phê duyệt *khởi động Phase 11*, **không** phê duyệt thay đổi Production, giao dịch thật hoặc phát hành thương mại.  
**Tài liệu nguồn:** `GITHUB_AUDIT_REPORT.md` (17/12/2026), `WAVE4_ENTERPRISE_ACCEPTANCE_REPORT.md` (17/12/2026), `CAREEROS_PROJECT_MASTER_DOSSIER.md` (16/12/2026).  

## 0. Tuyên bố kiểm chứng và giới hạn

Đây là **đặc tả thực thi và nghiệm thu**, không phải báo cáo đã triển khai. Không có quyền truy cập trực tiếp repository, VPS, GitHub Actions, DNS, Supabase hoặc tài khoản payOS trong lần lập tài liệu này. Các số liệu dưới đây được gắn nhãn **REPORTED** khi lấy từ báo cáo, **TARGET** khi là ngưỡng thiết kế, **TO VERIFY** khi chưa có bằng chứng. Không tự động chuyển TARGET thành PASS.

### 0.1 Baseline và điều kiện bất biến

| ID | Nội dung | Trạng thái | Cách kiểm chứng bắt buộc |
|---|---|---|---|
| BL-01 | `52e3af0` / `v2.0.0-rc2`, 18 commits, 673 tracked files | REPORTED | `git fetch --tags`; `git rev-parse origin/main`; `git rev-list -n 1 v2.0.0-rc2`; kiểm tra SHA đầy đủ |
| BL-02 | Migration head `021_career_governance_reviews`; 67 bảng nghiệp vụ, 0 drift | REPORTED | DB clone cách ly; `alembic current`, `heads`, `check`; schema snapshot |
| BL-03 | 130 API operations/116 paths; 154 pytest PASS | REPORTED | OpenAPI diff, CI logs gắn SHA |
| BL-04 | 35 trang build; 4 Playwright PASS | REPORTED | Build/E2E artifacts trên Staging |
| BL-05 | payOS P0; SePay P1; Vietcombank P2; bốn gateway khác OFF | REPORTED / MUST PRESERVE | Admin config snapshot và API gateway listing |
| BL-06 | 4 gói 0 / 49.000 / 99.000 / 299.000 VND | MUST PRESERVE | DB catalog snapshot, checkout regression |
| BL-07 | RBAC 6 roles/21 permissions, MFA aal2, Maker-Checker, quota ledger, VI/EN | MUST PRESERVE | Regression + permission matrix |
| BL-08 | Multi-org migration `022_organization_foundation` | DEFERRED | Không triển khai trong Phase 11 |

**Không được:** sửa đè tài liệu baseline, thay đổi giá/gói, đưa secret vào Git, chạy `alembic downgrade 018` trên Production, chạy restore đè DB đang phục vụ người dùng, bật gateway phụ chưa nghiệm thu, tạo tài khoản quản trị mặc định không kiểm soát, hoặc đánh dấu GO bằng chứng giả. Mọi thay đổi code đi qua PR, review, CI và changelog; migration dữ liệu phải có backup và phê duyệt riêng.

### 0.2 Phân vai và phê duyệt

| Vai trò | Trách nhiệm | Điều kiện ký |
|---|---|---|
| Product Owner (PO) | Phạm vi, giá/gói, UX, quyết định phát hành | Xác nhận không phá vỡ nghiệp vụ |
| Tech Lead | Kiến trúc, PR, migration, image provenance | Xác nhận commit/digest, kiểm thử |
| Operations/SRE | VPS, TLS, secrets, backup, DR, monitoring | Xác nhận RPO/RTO, rollback, on-call |
| Security Reviewer | RBAC, MFA, CI permissions, secret scan | Không còn Critical/High chưa xử lý hoặc chưa có chấp nhận rủi ro |
| Finance Owner | Giao dịch thật, đối soát, hoàn tiền, doanh thu | Ký trên chứng từ giao dịch đã che PII |
| Release Manager | Gate, lịch, rollback decision, evidence index | Kiểm tra tất cả chữ ký và bằng chứng |

Một người có thể kiêm vai trò kỹ thuật trong đội nhỏ, nhưng người tạo thay đổi không tự phê duyệt Production. Không ghi tên cá nhân thay cho chữ ký thực tế.

### 0.3 Quy trình kiểm soát thay đổi

1. Tạo issue theo mã `P11.x-Tnn`, mô tả current behavior, expected behavior, ảnh hưởng, test và rollback.
2. Tạo nhánh `phase11/<work-package>-<slug>`; không push thẳng `main`.
3. PR bắt buộc ghi link issue, migration impact, security impact, CI evidence, ảnh hưởng VI/EN.
4. Merge khi review và required checks PASS; cập nhật evidence ledger và ADR nếu đổi quyết định kiến trúc.
5. Tag ứng viên chỉ sau khi đã xác nhận commit SHA và CI; staging deployment; production phải có approval riêng.
6. Mọi hành động làm thay đổi môi trường Production, secrets, DNS, payment gateway hoặc tiền thật cần phiếu thay đổi và người có thẩm quyền thực hiện.

### 0.4 Gate toàn chương trình

| Gate | Điều kiện | Quyết định |
|---|---|---|
| GA (Wave A) | CI xanh theo SHA, bảo vệ nhánh và environment, migration kiểm chứng trên PG17, security scans | GO Wave B hoặc BLOCKED |
| GB (Wave B) | Infra staging/pre-prod ổn định; DR restore cách ly đạt RPO/RTO; secrets và rollback đã diễn tập | GO Wave C hoặc BLOCKED |
| GC (Wave C) | Payment callback thật + idempotency + đối soát + E2E + chữ ký PO/Finance/SRE/Security | GO/NO-GO Production |

## 1. WAVE A — SOURCE CONTROL, RELEASE GOVERNANCE & DATABASE INTEGRITY

**Mục tiêu:** Không có artifact không được kiểm thử hoặc migration không được xác minh được phép đi vào Production. **Phạm vi:** P11.1 và P11.2. **Dự kiến:** 3–6 ngày làm việc, tùy quyền GitHub và khả năng dựng PostgreSQL. Đây là ước lượng kế hoạch, không phải cam kết.

### P11.1 — GitHub CI/CD & Release Governance

#### P11.1-T01 — Xác nhận nguồn gốc bản phát hành

- Đọc `git remote -v`, `git status --porcelain`, `git branch -vv`, `git log --oneline -20`, `git tag -n`.
- Sau `git fetch origin --tags --prune`, so sánh full SHA `HEAD`, `origin/main`, tag `v2.0.0-rc2`. Nếu tag không trỏ đến commit được duyệt, **STOP**, không tự di chuyển tag đã phát hành.
- Đọc `.github/workflows/ci.yml` và `deploy.yml` trực tiếp; xác minh event triggers, `permissions`, `environment`, `concurrency`, `needs`, `if`, image tags và đường dẫn rollback.
- Dùng GitHub Actions UI hoặc `gh run list --commit <FULL_SHA>` (nếu CLI được cấp quyền); lưu URL run, job IDs, timestamps, conclusion, SHA, log redacted. Không suy diễn từ workflow YAML rằng workflow đã chạy.
- **Acceptance:** full SHA nhất quán; không có tag mismatch; mỗi job có run evidence hoặc ghi BLOCKED; không có deployment tự động từ push thường.

#### P11.1-T02 — Ruleset/branch protection

- GitHub Settings → Rules → Rulesets (hoặc Branch protection): target `main`; require PR; tối thiểu 1 approval độc lập; dismiss stale approvals; require conversation resolution; block force push/deletion; required checks đúng **tên job thực tế** `frontend-ci`, `backend-ci` sau khi xác minh; cân nhắc linear history.
- Thiết lập CODEOWNERS cho `.github/workflows/`, `backend/alembic/versions/`, `infra/` và payment module, chỉ khi danh tính reviewer có quyền thực tế.
- Negative test trên nhánh thử: PR có CI FAIL không merge được; PR chưa review không merge được; người không có quyền không bypass. Không tạo PR phá hoại trên main.
- **Acceptance:** screenshot cấu hình + URL PR thử; bypass disabled theo khả năng gói GitHub. Nếu tính năng không khả dụng, ghi rõ limitation và áp dụng approval thủ công có audit, **không** ghi PASS tự động.

#### P11.1-T03 — Protected environments & release workflow

- Tạo `staging` và `production` riêng; production yêu cầu reviewer độc lập, prevent self-review, hạn chế deployment refs, environment-scoped secrets; xác minh hỗ trợ theo gói GitHub thực tế.
- **Thiết kế bắt buộc:** tag `v*` chỉ kích hoạt build/release candidate hoặc staging; Production phải có bước approval và kiểm tra CI trên **chính full SHA của tag**. `needs` chỉ ràng buộc job cùng workflow, không chứng minh một workflow CI khác đã PASS.
- Đề xuất giải pháp: reusable workflow `workflow_call` chạy test + build + scan trong cùng release pipeline, sau đó deploy staging; production job phụ thuộc các job trên, sử dụng environment protection. Nếu dùng `workflow_run`, kiểm tra source workflow, branch/SHA, artifacts và quyền; không chạy code untrusted trong job đặc quyền.
- Cấu hình `concurrency` theo environment, không cho hai production deployments song song. Chỉ triển khai digest `ghcr.io/...@sha256:...`; lưu image digest, SBOM và build provenance nếu pipeline hỗ trợ.
- Không dùng `:latest` làm đầu vào rollback; rollback bằng digest đã nghiệm thu trước đó. Không coi rollback app là rollback schema.
- **Acceptance:** CI FAIL ⇒ không có Production job; approval chưa có ⇒ secrets production không được cấp; staging thành công mới mở gate; deploy run lưu digest và approver.

#### P11.1-T04 — Supply-chain & secret hygiene

- Kiểm tra default `GITHUB_TOKEN` read-only; chỉ cấp `packages: write` cho job publish, `contents: read` cho test; `persist-credentials: false` khi không cần push; pin actions bằng full commit SHA đã kiểm tra.
- Thêm Gitleaks quét working tree **và history**, không chỉ `git grep`; kết quả được redacted, không lưu secret thô trong artifact. Nếu phát hiện secret thật: revoke/rotate, rà soát logs và lịch sử, sau đó mới mở gate.
- Thêm Dependabot hoặc tương đương cho pip/npm/actions; SCA/SBOM (ví dụ pip-audit, npm audit, Trivy/Syft), phân loại theo exploitability. Critical/High có thể khai thác phải sửa hoặc có văn bản chấp nhận rủi ro được Security ký; không giả định 0 vulnerabilities.
- Kiểm tra `.env.production.example` không chứa credential thật, Docker build context loại trừ `.env`, `.git`, keys; image không có token qua `docker history` và image scan.
- **Acceptance:** scan logs, dependency inventory, không có exposed credential chưa xử lý; các exceptions có owner, expiry, mitigation.

#### P11.1-T05 — CI determinism và failure tests

- Thay `npm ci || npm install` bằng `npm ci` nếu lockfile hợp lệ; nếu fail thì sửa lockfile bằng PR, không fallback che lỗi. Giữ Node 22/Python 3.12 theo báo cáo trừ khi runtime image khác cần ADR.
- Chạy `ruff check .`, `pytest -q`, `npx tsc --noEmit`, `npm run lint`, `npm run build`; artifacts gắn SHA; thêm timeout và concurrency.
- Kiểm thử âm: deliberately failing test trong PR thử phải chặn merge/deploy; release tag không qua CI phải bị từ chối; `workflow_dispatch` không được bỏ qua gate.
- **Acceptance:** tất cả required jobs PASS đúng SHA; failure injection bị chặn; artifacts có retention policy.

#### P11.1-T06 — Audit evidence

Ghi `evidence/P11.1/` (chỉ chứa thông tin không nhạy cảm): `git-baseline.json`, `ci-run-links.md`, `ruleset-evidence.md`, `environment-approval.md`, `image-digests.txt`, `security-scan-summary.md`, `negative-tests.md`. Mỗi bằng chứng có timestamp UTC, SHA, environment, người xác minh và trạng thái PASS/FAIL/BLOCKED.

### P11.2 — Database Migration & Schema Integrity

#### P11.2-T01 — Khảo sát cấu hình thật

- Đọc `backend/alembic.ini`, `backend/alembic/env.py`, `backend/alembic/versions/*`, `backend/app/...models...`, `backend/pyproject.toml` và `.github/workflows/ci.yml` trước khi sửa. Xác định cách inject DB URL và extension/roles/RLS cần thiết.
- Xác minh PostgreSQL **17** phù hợp Supabase PG17.12 báo cáo; không mặc định `postgres:16` khi chưa kiểm tra compatibility. Dùng image PG17 pin digest sau review; extension thiếu thì đánh dấu BLOCKED và thiết kế test DB phù hợp.
- Tách CI test DB khỏi Supabase Production; không dùng Production URL trong GitHub Actions.

#### P11.2-T02 — CI migration sạch

- Dựng service PostgreSQL 17 có healthcheck; tạo role/database tối thiểu; inject URL vào Alembic bằng env secret CI không phải production.
- Chạy từ `backend/`: `alembic heads`, `alembic history`, `alembic upgrade head`, `alembic current`, `alembic check`. Kiểm tra **một head** và current = `021_career_governance_reviews` nếu chưa có migration mới được duyệt.
- `alembic check` chỉ kiểm tra thay đổi autogenerate phát hiện được, không thay thế so sánh toàn bộ CHECK, trigger, RLS, grants, extensions. Viết schema snapshot/diff có chọn lọc cho constraints/indexes/RLS và đối chiếu với tài liệu DB.
- **Acceptance:** fresh DB migration exit 0, head đúng, 0 autogenerate drift, ORM/table constraints kiểm tra PASS; không dùng `alembic stamp head` để giả lập thành công.

#### P11.2-T03 — Upgrade từ snapshot và tương thích ứng dụng

- Tạo bản sao **đã ẩn danh** của dữ liệu Staging hoặc dataset fixture có các bảng 018; backup trước test; upgrade tuần tự đến 021; đo duration, lock wait, số rows, FK/orphan, unique constraints.
- Kiểm tra bản app trước và sau migration trong thời gian chuyển tiếp. Với DDL additive, xác minh code cũ không crash; với constraint mới, kiểm tra insert/update cũ.
- Thử migration lỗi có chủ đích trong DB thử nghiệm để xác nhận transaction rollback hoặc recovery runbook. Không thực hiện lỗi chủ đích trên Production.
- **Acceptance:** dữ liệu ngoài phạm vi migration không đổi; không có orphan; upgrade có log và thời lượng; failure recovery có bằng chứng.

#### P11.2-T04 — Backup-first và rollback thực tế

- `021 → 018` theo báo cáo **xóa 16 bảng mới**, do đó không được gọi là rollback không mất dữ liệu. Rollback ưu tiên: giữ schema compatible và quay lại app digest trước; nếu schema không compatible, thực hiện restore từ backup đã thử, có đánh giá mất dữ liệu phát sinh sau snapshot.
- Trước production migration: xác nhận backup mới, restore rehearsal, maintenance window, người chịu trách nhiệm, expected downtime và stop conditions.
- Không chạy downgrade trên Production khi chưa có change request và đánh giá data-loss bằng văn bản.
- **Acceptance:** có restore path, restore duration và data reconciliation; rollback app + DB strategy tách biệt.

#### P11.2-T05 — Kiểm thử định lượng

| Test ID | Kịch bản | Kết quả bắt buộc |
|---|---|---|
| DB-01 | Empty PG17 → head | PASS, đúng head |
| DB-02 | Chạy upgrade lần hai | Idempotent/no pending ops |
| DB-03 | Alembic autogenerate check | Không có pending upgrade ops |
| DB-04 | Kiểm tra constraints/indexes/FK | Khớp baseline đã duyệt |
| DB-05 | Upgrade 018 → 021 trên dữ liệu fixture | Dữ liệu nền còn nguyên |
| DB-06 | Lỗi migration giả lập | DB thử nghiệm recoverable |
| DB-07 | App phiên bản trước đọc DB mới | Không breaking change ngoài danh sách chấp thuận |
| DB-08 | Restore DB độc lập | Đúng row counts/checksums/critical relations |
| DB-09 | Permission thấp không thể thay schema | DENIED |
| DB-10 | Không có production credential trong CI | PASS |

#### Wave A Gate checklist

- [ ] `P11.1` CI/Ruleset/Environment đã có bằng chứng thực tế.
- [ ] `P11.2` migration trên PG17 và restore test PASS.
- [ ] Security Reviewer và Tech Lead ký Wave A.
- [ ] Không có Critical/High blocker mở.
- [ ] Evidence index hoàn chỉnh; trạng thái Gate A được ghi `GO`, `NO-GO` hoặc `BLOCKED` với lý do.

## 2. WAVE B — PRODUCTION INFRASTRUCTURE & DISASTER RECOVERY

**Điều kiện vào:** Gate A = GO. **Phạm vi:** P11.3 và P11.4. **Dự kiến:** 4–8 ngày làm việc, phụ thuộc quyền VPS, DNS, Supabase và khả năng restore. **Không triển khai live payment trước Gate B.**

### P11.3 — Infrastructure, Security, Observability

#### P11.3-T01 — Inventory và lựa chọn topology

- Xác minh nhà cung cấp VPS, hệ điều hành, CPU/RAM/disk, public IP, tên miền, vị trí dữ liệu, SLA, SSH owner, backup volume, Docker Engine/Compose versions; không giả định Hetzner đã được mua/cấu hình chỉ vì workflow có `deploy-hetzner`.
- Vẽ inventory: Internet → Cloudflare/DNS (nếu sử dụng) → reverse proxy TLS → Next.js/FastAPI; backend → Supabase PG17, Redis/Celery, Qdrant, R2, AI providers; monitoring và backup storage. Ghi chính xác thành phần nào chạy VPS, managed, external.
- Đề xuất **starting capacity để benchmark, không phải sizing đã xác minh:** 2–4 vCPU, 4–8 GB RAM, SSD 80–160 GB nếu DB managed; tăng theo tải Celery/Qdrant. Đo CPU/RAM, p95 và disk IOPS trước quyết định cuối.
- Quyết định về data residency và xử lý dữ liệu cá nhân cần legal review trước mở rộng; không mặc định đáp ứng pháp luật chỉ vì host ở khu vực nào đó.

#### P11.3-T02 — Host hardening

- Ubuntu LTS hoặc distro Linux được hỗ trợ, cập nhật security patches; tạo deploy user không root, SSH keys, vô hiệu password SSH sau khi xác nhận kênh truy cập dự phòng; giới hạn sudo; firewall chỉ mở 22 từ IP quản trị nếu khả thi, 80/443 công khai; fail2ban tùy threat model.
- Docker daemon/socket không expose TCP công khai; hạn chế thành viên nhóm docker vì tương đương đặc quyền cao; bật log rotation, time sync, unattended security updates có lịch bảo trì.
- Kiểm tra `ss -tulpn`, firewall, SSH access, disk encryption/volume permissions theo chính sách. Không khóa SSH trước khi xác minh truy cập dự phòng.
- **Acceptance:** port scan từ ngoài chỉ thấy dịch vụ dự kiến; SSH password disabled sau validation; audit host configuration lưu lại.

#### P11.3-T03 — Containers và networking

- Review `infra/` và Dockerfiles thực tế trước khi chọn compose command; pin image digest; non-root containers nếu tương thích; `read_only` và tmpfs nếu phù hợp; CPU/memory limits theo benchmark; restart policies, healthchecks, startup ordering; internal networks; không publish Redis/Qdrant/Postgres trực tiếp ra Internet.
- Không nhúng secrets vào Dockerfile `ARG`, image layers hoặc compose tracked files. Nếu ứng dụng hiện đọc `PAYOS_*` từ env, dùng file `.env.production` trên host quyền 0600 và quản lý truy cập chặt; cân nhắc Docker secrets/secret manager khi refactor. Không in `docker compose config` đầy đủ ra logs vì có thể lộ secrets.
- Deploy staging với image digest; kiểm tra `/api/v1/health`, `/api/v1/health/dependencies` (nếu endpoint tồn tại), Next.js `/billing`, protected routes và Celery heartbeat. Không coi HTTP 200 đơn lẻ là readiness đầy đủ.
- **Acceptance:** restart container/host thử nghiệm phục hồi; no public data ports; all critical healthchecks PASS; config không lộ secrets.

#### P11.3-T04 — DNS, TLS, edge

- Xác nhận domain thuộc quyền quản lý và DNS records A/AAAA; proxy Nginx/Caddy/Traefik theo stack hiện hữu; TLS certificate hợp lệ, tự gia hạn và thử renewal; HTTP→HTTPS; HSTS chỉ bật sau khi toàn bộ subdomain/redirect được kiểm chứng.
- Webhook endpoint cần public HTTPS, không bị redirect auth hoặc WAF challenge; giới hạn request size và rate phù hợp retry payOS; không dựa vào IP allowlist làm xác thực duy nhất.
- Kiểm tra CORS origins, cookie Secure/HttpOnly/SameSite, JWT issuer/audience, admin route access, forwarded headers; kiểm tra `/.env`, `/docs`, `/metrics`, Redis/Qdrant ports không công khai ngoài chính sách.
- **Acceptance:** TLS valid, no mixed content, webhook reachable, không có debug endpoints nhạy cảm public.

#### P11.3-T05 — Secrets & deployment workflow

- Lập secret inventory: Supabase URLs/keys, database URL, Redis, Qdrant, R2, AI providers, PAYOS 3 keys, SePay/VCB nếu sử dụng, JWT/JWKS configuration, SSH/GHCR. Phân biệt public `NEXT_PUBLIC_*` với server-only secrets; không đưa server secret vào frontend build.
- Mỗi secret có owner, environment, scope, rotation procedure, expiration/review; lưu ở GitHub Environment hoặc host vault theo topology; phân quyền tối thiểu.
- Triển khai staging trước; preflight script phải kiểm tra thiếu biến, DB connectivity, migrations, host resources, HTTPS và payment gateway disabled/ready theo môi trường. Không log giá trị secret.
- **Acceptance:** secret inventory được duyệt, 0 leaked values trong build logs/image, production deployment chưa chạy khi thiếu approval.

#### P11.3-T06 — Monitoring và vận hành

- Prometheus: uptime/health, request rate, p50/p95/p99, 5xx, queue depth, Celery failures, DB pool, Redis memory, disk %, backup age, payment webhook failures/duplicates, AI cost/quota.
- Grafana dashboard và alert routing; Sentry nếu đã có DSN hợp lệ; log JSON có request_id/trace_id, redaction email/token/payment payload, retention và access controls.
- **Ngưỡng khởi tạo TARGET, cần đo thực tế:** health endpoint 5xx trong 5 phút ⇒ page; disk >80% cảnh báo, >90% critical; backup >26 giờ cảnh báo; webhook failed >0 trong 10 phút cảnh báo Finance/SRE; API p95 >1s trong 10 phút cảnh báo (không áp dụng cho streaming AI).
- Tạo on-call rota, escalation contact, incident severity SEV1/SEV2, runbooks: API down, DB unavailable, queue stuck, payment delayed, certificate expiry, disk full.
- **Acceptance:** bắn thử alert đến đúng người, có acknowledgement và link dashboard; không chứa PII trong alert payload.

### P11.4 — Backup, Restore & DR Rehearsal (B3)

#### P11.4-T01 — Xác định tài sản và backup ownership

- Inventory: PostgreSQL Supabase managed, Redis (cache hay durable jobs), Qdrant collections/snapshots, R2 object keys, app configs, secrets recovery procedure, container image digests, DNS/TLS configs. PostgreSQL backup không thay thế R2/Qdrant backup.
- Xác nhận Supabase backup/PITR có được bật theo plan thực tế hay không; **không giả định** provider giữ được RPO 24h. Nếu dùng logical `pg_dump`, xem đây là một lớp backup; với workload tăng cần đánh giá physical/WAL/PITR theo khả năng provider.
- Lịch backup TARGET: PostgreSQL mỗi ≤24h, object storage/versioning theo RPO tương ứng, Qdrant snapshot theo mức thay đổi; encrypted off-host copies, least privilege, retention ví dụ daily 7 / weekly 4 / monthly 3 (chỉ là đề xuất, xác nhận pháp lý và chi phí).

#### P11.4-T02 — Runbook diễn tập an toàn

1. Đặt `DR_TEST=true`, xác nhận tên môi trường nguồn/đích, snapshot ID, người phê duyệt; chỉ chạy trên VPS/Staging hoặc bản sao dữ liệu được phép.
2. Chạy script `infra/scripts/rehearse_dr_isolated.sh` sau khi **đọc và kiểm tra toàn bộ script**; không chạy blind. Xác nhận script không có `DROP DATABASE` hoặc overwrite production endpoint.
3. Backup PostgreSQL bằng `pg_dump -Fc` từ account đủ quyền vào storage mã hóa; ghi SHA-256 checksum, start/end UTC, bytes, client/server versions, exit code. Tránh đưa connection string vào logs.
4. Tạo DB đích mới với tên ngẫu nhiên/namespace cô lập; `pg_restore --exit-on-error` vào DB trống, kiểm tra roles/extensions/grants/RLS được tái lập hoặc có runbook riêng.
5. Kiểm tra alembic head, số bảng, row counts của bảng trọng yếu (users, plans, subscriptions, payments, webhook inbox, audit, career data), FK integrity và các checksum phù hợp; kiểm tra sample queries đã ẩn danh.
6. Khởi động ứng dụng với DB restore và endpoints nội bộ; không gửi email/webhook/payment ra ngoài trong diễn tập. Vô hiệu external side effects bằng cấu hình sandbox.
7. Đo RTO từ thời điểm tuyên bố sự cố giả lập đến khi dịch vụ thử nghiệm phục hồi; đo RPO từ timestamp dữ liệu cuối có thể khôi phục so với thời điểm sự cố giả lập. Không tính RPO chỉ bằng tần suất backup.
8. Thu dọn DB thử nghiệm sau khi xuất evidence và được xác nhận; không xóa backup nguồn.

#### P11.4-T03 — DR failure scenarios

| ID | Tình huống | Kỳ vọng |
|---|---|---|
| DR-01 | DB unavailable | Alert, degrade safely, no payment activation without durable DB |
| DR-02 | Latest backup corrupt | Integrity check FAIL, fallback backup, báo RPO thực tế |
| DR-03 | Restore to isolated DB | PASS, schema/data reconciled |
| DR-04 | Redis/Celery restart | Không mất durable payment events; retry idempotent |
| DR-05 | VPS lost | Rebuild từ IaC/compose + digest + off-host backup |
| DR-06 | R2/Qdrant unavailable | Graceful degradation; phục hồi theo runbook |
| DR-07 | Secret compromised | Revoke/rotate, restart services, validate access |
| DR-08 | Migration failed | Stop rollout, app compatibility/restore decision |

#### P11.4-T04 — Ngưỡng và hồ sơ nghiệm thu

- **RPO TARGET ≤24h, RTO TARGET ≤4h**, phải đo từ rehearsal thực tế. Nếu DB có PITR, chứng minh bằng restore-to-time, không chỉ nêu nhà cung cấp có tính năng.
- Backup integrity PASS, restore integrity PASS, service smoke PASS; tuyệt đối không thay đổi Production source DB.
- Evidence `evidence/P11.4/`: run ID, snapshot metadata, SHA-256, log đã redacted, start/end UTC, RPO/RTO calculation, data reconciliation, defects, SRE sign-off.
- Nếu RPO/RTO không đạt: `NO-GO Wave B`; khắc phục bottleneck, thử lại; không giảm ngưỡng âm thầm.

#### Wave B Gate checklist

- [ ] Infra inventory và topology được duyệt.
- [ ] TLS/DNS/host/container/secret checks PASS.
- [ ] Staging deployment và rollback bằng image digest PASS.
- [ ] Monitoring alerts được diễn tập.
- [ ] B3 backup/restore isolation PASS; RPO ≤24h, RTO ≤4h thực đo.
- [ ] SRE + Security ký; không còn P0 blocker.

## 3. WAVE C — REAL PAYMENT ACCEPTANCE & CONTROLLED COMMERCIAL RELEASE

**Điều kiện vào:** Gate B = GO. **Phạm vi:** P11.5 và P11.6. **Dự kiến:** 3–7 ngày làm việc cộng thời gian đối soát ngân hàng/merchant. Giao dịch thật chỉ sau phê duyệt Finance và PO.

### P11.5 — Payment Production & E2E Acceptance

#### P11.5-T01 — Payment configuration review

- Xác minh payOS merchant/channel thuộc đúng pháp nhân hoặc cá nhân kinh doanh được phép; kiểm tra trạng thái onboarding, settlement bank, phí thực tế và giới hạn giao dịch trên dashboard. Không suy diễn '0 VNĐ phí duy trì' đồng nghĩa '0 phí giao dịch'.
- Kiểm tra `PAYOS_CLIENT_ID`, `PAYOS_API_KEY`, `PAYOS_CHECKSUM_KEY` (tên chính xác đối chiếu adapter), chỉ lưu server-side; không xuất giá trị trong API/UI/logs. Tách staging/production secrets; xác minh gateway config `payos enabled/primary/ready` không lộ secret.
- Xác minh `/admin/payment-gateways` RBAC, Step-Up MFA nếu thao tác nhạy cảm, audit events và versioning; fallback SePay P1/Vietcombank P2 chỉ bật khi đủ điều kiện riêng. Bốn cổng VNPay/MoMo/ZaloPay/Viettel Money tiếp tục OFF.
- Snapshot 4 plans, quotas, pricing; không sửa giá để phù hợp test. Giao dịch nhỏ chỉ khi merchant cho phép, plan/test SKU hợp lệ và Finance phê duyệt; không tạo 'test plan' thương mại làm sai catalog.

#### P11.5-T02 — HTTPS webhook registration

- Xác minh DNS/TLS endpoint `https://<approved-domain>/api/v1/billing/webhooks/payos`; đường dẫn phải khớp router thật và reverse proxy; không dùng URL placeholder khi đăng ký.
- Đăng ký/confirm webhook qua dashboard hoặc API/SDK payOS được hỗ trợ; lưu confirmation ID/time (không lưu keys). Kiểm tra endpoint nhận POST và phản hồi 2xx sau khi **xác thực và ghi nhận bền vững**; tránh ack thành công trước khi inbox commit.
- Xác minh HMAC-SHA256 trên `data` theo canonicalization chính thức của payOS, so sánh constant-time, reject invalid signature; dùng SDK chính thức nếu phù hợp phiên bản. Không tự giả định toàn bộ JSON envelope là chuỗi ký.
- **Acceptance:** confirmation thành công, invalid signature bị từ chối và không thay đổi subscription; callback hợp lệ vào inbox.

#### P11.5-T03 — Transaction state machine và idempotency

- Luồng trạng thái tối thiểu: `created/pending → paid/confirmed → subscription_activated`, hoặc `expired/cancelled/failed`; chỉ một transition hợp lệ. Tên enum thực tế phải đọc từ code/DB, không tự đổi.
- Map orderCode/paymentLinkId/reference với internal order, user, plan_version, amount VND, currency và merchant; reject amount mismatch, unknown order, replay altered payload, cancelled order, user mismatch. Không tin `returnUrl`/frontend redirect là xác nhận thanh toán.
- Inbox unique key theo gateway+provider event/reference/order phù hợp thực tế; transaction `SELECT ... FOR UPDATE` hoặc unique constraint; activation và ledger write atomic, kiểm tra đã activated trước khi ghi; retry trả kết quả idempotent.
- Event hợp lệ nhưng lỗi downstream: lưu inbox `pending/retry`, alert, retry exponential backoff, dead-letter/manual reconciliation; không bỏ mất event sau HTTP 200.
- **Acceptance:** 10 lần gửi lại cùng webhook ⇒ 1 payment ledger posting và 1 subscription activation; đồng thời 20 callbacks ⇒ không double activate; payment underpaid/invalid signature ⇒ 0 activation.

#### P11.5-T04 — Real-money acceptance có kiểm soát

1. Finance xác nhận số tiền, người thanh toán, tài khoản nhận, kênh, giới hạn ngân sách và hoàn tiền (nếu có). Giá trị đề xuất báo cáo cũ 2.000–49.000 VND chỉ là khoảng thử, không phải số tiền đã được merchant chấp thuận.
2. PO/SRE xác nhận maintenance/change window và monitoring; bật payOS Production theo change ticket, chụp config version và audit log.
3. Tạo đơn từ `/billing` với gói hợp lệ, ghi internal order ID và expected amount; kiểm tra link/QR thực và không lộ dữ liệu nhạy cảm.
4. Thực hiện một thanh toán thật đã duyệt; lưu bằng chứng ngân hàng đã che số tài khoản, payOS transaction reference, webhook receipt time, signature verification status, order/ledger/subscription timestamps.
5. Đối soát số tiền theo bank/merchant statement và ledger, kiểm tra plan/quota activated đúng một lần, UI phản ánh đúng; Finance ký.
6. Gửi callback lặp lại bằng replay có kiểm soát trên môi trường thử nghiệm hoặc công cụ được phép; không tự phát webhook giả vào Production. Kiểm tra retry, webhook đến trễ, callback sai chữ ký, mismatch amount ở Staging.
7. Nếu có lỗi: tắt gateway bằng quy trình đã duyệt, giữ giao dịch để đối soát, không tự động xóa payment/ledger; mở incident và chặn GO.

#### P11.5-T05 — Test matrix

| ID | Test | Expected result | Evidence |
|---|---|---|---|
| PAY-01 | GET gateway listing | payOS primary, đúng flags, không có secrets | JSON redacted |
| PAY-02 | Admin đổi gateway không đủ quyền | 403, audit theo thiết kế | HTTP trace |
| PAY-03 | payOS webhook confirm | Public HTTPS và registration PASS | Merchant dashboard |
| PAY-04 | HMAC invalid | Reject; 0 activation | Test log |
| PAY-05 | Amount/currency mismatch | Reject/hold; 0 activation | DB assertion |
| PAY-06 | Duplicate callback sequential | 1 activation | DB counts |
| PAY-07 | Duplicate callback concurrent | 1 activation | Parallel test |
| PAY-08 | Callback trước UI redirect | Server-side state đúng | Trace |
| PAY-09 | UI redirect không có callback | Không activate | E2E |
| PAY-10 | Valid paid callback | Payment + subscription + quota đúng | Ledger snapshot |
| PAY-11 | Retry/transient DB failure | Event durable/retriable | Inbox evidence |
| PAY-12 | Unknown order/cancelled order | Không activate | API/DB log |
| PAY-13 | Real money 1 transaction | Bank/payOS/ledger match | Finance signed |
| PAY-14 | Bilingual checkout VI/EN | Không trộn ngôn ngữ, mobile 375px | Playwright |
| PAY-15 | Four commercial plans | Giá/quota không đổi | Catalog diff |
| PAY-16 | Fallback gateways OFF | Không tự động mở cổng chưa nghiệm thu | Flags snapshot |

### P11.6 — Final Go/No-Go & Controlled Release

#### P11.6-T01 — Full staging regression

- Chạy lại backend `pytest`, frontend typecheck/lint/build, Playwright có authenticated flows (profile, resume, billing, admin), Celery translation worker, RBAC/MFA, quota ledger, taxonomies/career paths, payment gateways. So sánh số lượng tests với baseline 154/4 nhưng không dùng số lượng như bằng chứng chất lượng duy nhất.
- OpenAPI backward compatibility diff 130 ops/116 paths theo baseline; schema head 021, 0 drift; không deploy 022; snapshot plan catalog và feature flags.
- Kiểm thử responsive 320/375/768/1440px, VI/EN, WCAG 2.2 AA cho các luồng trọng yếu; chạy Lighthouse/axe nếu sẵn có, ghi lỗi và remediation.

#### P11.6-T02 — Release readiness dossier

Tạo `evidence/P11.6/RELEASE_GATE.md` với bảng: criterion, expected, actual, evidence URL, SHA, environment, timestamp UTC, owner, PASS/FAIL/BLOCKED. Tối thiểu:

| Gate | PASS requirement |
|---|---|
| Source | Full SHA và tag, PR review, CI green |
| Artifact | Digest, SBOM, provenance, scan disposition |
| DB | PG17 migration tests, backup/restore, no drift |
| Security | Secrets, RBAC/MFA, TLS, no unaccepted critical/high |
| Operations | Alerts, on-call, rollback rehearsal, B3 RPO/RTO |
| Payments | Signed webhook, live transaction, ledger reconciliation, idempotency |
| UX | VI/EN, mobile, protected routes, core flows |
| Governance | PO, Finance, SRE, Security approvals |

#### P11.6-T03 — Controlled production rollout

- Freeze changes, confirm backup fresh, incident bridge/on-call, DNS/TLS and secrets; pin deployment to reviewed digest. Không triển khai nếu approval thiếu hoặc release artifact khác SHA đã nghiệm thu.
- Thực hiện canary/limited exposure **nếu topology hỗ trợ**; nếu single VPS không hỗ trợ canary, dùng maintenance window + feature flag limited activation và chấp nhận downtime có kiểm soát. Không tuyên bố zero downtime nếu chưa chứng minh.
- Chạy preflight; deploy application; migration chỉ khi có approved migration plan và backup; health/dependency smoke, auth, billing listing, checkout test không tiền, telemetry và error rate; chỉ bật live payment sau khi Finance/PO duyệt.
- Theo dõi 15 phút, 1 giờ, 24 giờ đầu (TARGET); theo dõi 5xx, p95, worker queue, webhook failures, payment reconciliation, resource saturation. Đặt owner cho từng checkpoint.
- Rollback triggers đề xuất: critical security leak, sai kích hoạt thuê bao, double charge/activation, migration integrity fail, sustained 5xx >5% trong 5 phút, health unavailable >5 phút; ngưỡng phải điều chỉnh bằng baseline traffic thật. Rollback app bằng digest trước; DB theo restore decision riêng; giữ nguyên audit/payment records.

#### P11.6-T04 — Decision record

- `GO`: tất cả P0 PASS, bằng chứng đủ, người phê duyệt ký, rủi ro còn lại có owner/expiry.
- `CONDITIONAL GO`: chỉ với lỗi không ảnh hưởng bảo mật, dữ liệu, thanh toán hoặc DR; điều kiện, thời hạn, rollback và chữ ký rõ ràng.
- `NO-GO`: bất kỳ thiếu B3, CI SHA, Production approval, webhook tiền thật, idempotency, Finance reconciliation hoặc Critical/High chưa xử lý.
- `ROLLBACK`: release sau deploy vi phạm stop conditions; incident commander quyết định và lưu chronology.

**Mẫu quyết định:** `Release ID | Full SHA | Image digest | DB head | Gate A | Gate B | Gate C | Open risks | PO | Finance | SRE | Security | Decision | Timestamp UTC | Evidence index`.

#### Wave C Gate checklist

- [ ] Staging regression và OpenAPI/schema diff PASS.
- [ ] Webhook HTTPS + HMAC + idempotency PASS.
- [ ] Một giao dịch thật được Finance đối soát và ký.
- [ ] Production approvals và monitoring sẵn sàng.
- [ ] DR đã nghiệm thu, backup mới và rollback có bằng chứng.
- [ ] Final decision record được ký; chỉ khi GO mới thực hiện rollout thương mại.

## 4. Master backlog, dependency và ước lượng

| ID | Depends on | Deliverable | Owner | Estimate (workdays) | Exit |
|---|---|---|---|---:|---|
| P11.1-T01 | none | Git baseline + run links | Tech Lead | 0.5 | SHA confirmed |
| P11.1-T02 | T01 | Ruleset, PR negative test | Repo Admin | 0.5–1 | Protection enforced |
| P11.1-T03 | T01,T02 | Environment/release gates | DevOps | 1–2 | Approval blocks deploy |
| P11.1-T04 | T01 | Scan reports | Security | 0.5–1 | Findings triaged |
| P11.1-T05/T06 | T02–T04 | CI/evidence | DevOps/QA | 1 | CI + negative tests PASS |
| P11.2-T01/T02 | T01 | PG17 migration CI | Backend | 1–2 | Head + drift PASS |
| P11.2-T03–T05 | T02 | Upgrade/restore tests | Backend/DBA | 1–2 | Data integrity PASS |
| P11.3-T01–T03 | Gate A | VPS/container staging | SRE | 2–3 | Services healthy |
| P11.3-T04–T06 | T03 | TLS/secrets/alerts | SRE/Security | 1–3 | Smoke/alert PASS |
| P11.4-T01–T04 | T03 | B3 DR report | SRE/DBA | 1–3 | RPO/RTO met |
| P11.5-T01–T03 | Gate B | Merchant/webhook tests | Backend/Finance | 1–2 | Secure callback PASS |
| P11.5-T04/T05 | T03 | Real transaction acceptance | Finance/QA | 1–3 | Reconciled |
| P11.6-T01–T04 | P11.5 | Final gate/rollout | Release Manager | 1–2 | Signed GO |

Ước lượng chồng lấp; tổng thời gian thực tế phụ thuộc quyền admin, merchant, VPS và lỗi phát sinh. Không ép tiến độ nếu gate FAIL.

## 5. Rủi ro và quyết định kiến trúc

| Risk ID | Rủi ro | Mức | Biện pháp | Stop condition |
|---|---|---|---|---|
| R-01 | Tag release chạy deploy không phụ thuộc CI | Critical | SHA-specific gate, protected environment | CI unknown/failed |
| R-02 | Downgrade xóa dữ liệu career | Critical | Backup + restore, app rollback tách DB | Chưa restore rehearsal |
| R-03 | Webhook duplicate hoặc forged | Critical | HMAC + inbox + unique + transaction | Double activation |
| R-04 | Secrets lộ qua image/log | Critical | Scan, redaction, least privilege | Secret exposure |
| R-05 | Backup không đạt RPO/RTO | High | Off-host backup + timed restore | B3 FAIL |
| R-06 | Single VPS downtime | High | Maintenance window, digest rollback, monitoring | Recovery untested |
| R-07 | Managed Supabase RLS/grants không restore đủ | High | Role/extension/RLS inventory | Access mismatch |
| R-08 | Payment settlement mismatch | High | Finance reconcile, hold activation on mismatch | Unresolved money mismatch |
| R-09 | CI không có real DB | High | PG17 integration test | Migration unverified |
| R-10 | Bật multi-org trước release | Medium | Defer migration 022 | Scope creep |

### ADR-11-01: Không coi tag là bằng chứng CI PASS
**Decision:** release workflow phải xác minh CI của đúng SHA và protected environment. **Why:** workflow tag độc lập với CI push. **Trade-off:** tăng thời gian release, đổi lại giảm triển khai artifact chưa kiểm thử.

### ADR-11-02: Không downgrade schema Production như rollback mặc định
**Decision:** app digest rollback trước nếu tương thích; DB restore khi cần và có phê duyệt. **Why:** downgrade 021→018 xóa bảng mới. **Trade-off:** cần backup và maintenance window.

### ADR-11-03: Payment activation chỉ dựa trên verified server-side event
**Decision:** signed callback + amount/order matching + atomic idempotent ledger; redirect UI không đủ. **Why:** tránh giả mạo/trùng kích hoạt.

### ADR-11-04: Tạm hoãn migration 022
**Decision:** không phát triển Multi-Organization trong Phase 11; sau Commercial Go-Live mới lập change proposal độc lập.

## 6. Giao việc trực tiếp cho Google Antigravity

**Instruction set:**

1. **P11.0 READ-ONLY AUDIT FIRST:** Checkout đúng repository, fetch refs, kiểm tra full SHA/tag; đọc workflow, Alembic, infra scripts, payment adapter, tests, docs. Xuất `P11_BASELINE_VERIFICATION.md` với bảng reported/observed/diff và evidence. Không sửa code/DB/config trong bước này.
2. **P11.WA IMPLEMENT:** Tạo branch/PR cho P11.1 và P11.2. Mọi sửa đổi chỉ theo evidence từ repository; không tạo workflow giả định đường dẫn. Chạy CI trên PostgreSQL 17 test instance; ghi test command, exit code, run URL. Không dùng production secrets.
3. **P11.WA REVIEW:** Dừng tại Gate A, nêu findings, diffs, blockers, release impact. Chỉ khi Gate A GO mới chuyển Wave B.
4. **P11.WB IMPLEMENT:** Đọc infra hiện hữu, tạo topology inventory và deploy staging; không thay đổi DNS/Production tự động. Kiểm tra scripts trước khi chạy; diễn tập B3 trong môi trường cô lập; đo RPO/RTO thật.
5. **P11.WB REVIEW:** Dừng tại Gate B; chỉ GO khi SRE/Security xác nhận evidence.
6. **P11.WC IMPLEMENT:** Kiểm tra adapter payOS, test signed callback/idempotency ở staging; chuẩn bị checklist real-money. **Không tự chuyển tiền hoặc đăng ký webhook Production**; hành động này do chủ tài khoản/Finance thực hiện sau phê duyệt.
7. **P11.WC REVIEW:** Xuất Final Go/No-Go report và change ticket. Không deploy thương mại nếu bất kỳ P0 thiếu bằng chứng.

**Định dạng bắt buộc cho mỗi task Antigravity:** `Task ID; repository path observed; baseline SHA; purpose; allowed changes; prohibited changes; implementation diff; test command; actual output; evidence path; security impact; rollback; PASS/FAIL/BLOCKED; reviewer`. Không chấp nhận mô tả “implemented successfully” thiếu logs/commit/test.

## 7. Bộ test acceptance và evidence ledger

**Evidence schema:** `evidence_id, work_package, environment, full_sha, image_digest, command_or_action, UTC_time, expected, observed, result, owner, artifact_uri, reviewer, remarks`.

**Test levels:** unit (payment HMAC, state transitions, quota), integration (PG17 migration, Redis/Celery, payment inbox), E2E (Next.js, API, admin, VI/EN), security (RBAC/MFA, secret scans, TLS), resilience (restart, restore), finance (live transaction/reconciliation). Các kết quả phải tách `simulated`, `staging`, `production`; không lấy simulated làm bằng chứng giao dịch thật.

**Release gate metrics TARGET:** 100% P0 acceptance PASS; 0 Critical/High security unaccepted; RPO ≤24h; RTO ≤4h; 0 double subscription activation trong duplicate/concurrency tests; 100% real-money test transactions reconciled; CI PASS đúng SHA; production approval recorded. Đây là tiêu chí, không phải kết quả đã đạt.

## 8. Handover sau Phase 11

- `P11_BASELINE_VERIFICATION.md`
- `P11_WAVE_A_CI_DB_ACCEPTANCE.md`
- `P11_WAVE_B_INFRA_DR_ACCEPTANCE.md`
- `P11_WAVE_C_PAYMENT_RELEASE_ACCEPTANCE.md`
- `P11_PRODUCTION_RUNBOOK.md`
- `P11_SECURITY_AND_SECRETS_REGISTER.md` (không chứa giá trị secrets)
- `P11_EVIDENCE_INDEX.md`
- `P11_FINAL_GO_NO_GO.md`
- ADRs, PR links, CI run URLs, image digests, redacted screenshots, rollback logs.

**Sau khi Phase 11 GO:** ổn định vận hành và theo dõi incident/financial reconciliation trước khi triển khai Phase 12+; kế hoạch mở rộng phải dựa trên dữ liệu sử dụng và business gate thực tế.

## 9. Nguồn kỹ thuật đã đối chiếu

Nguồn chính thức (truy cập khi lập đặc tả):

1. GitHub Docs — Deployments and environments: https://docs.github.com/actions/reference/deployments-and-environments
2. GitHub Docs — Deploying with GitHub Actions: https://docs.github.com/actions/use-cases-and-examples/deploying/deploying-with-github-actions
3. GitHub Docs — Secure use reference: https://docs.github.com/actions/security-guides/security-hardening-for-github-actions
4. Alembic — Commands / `check`, `upgrade`, `current`: https://alembic.sqlalchemy.org/en/latest/api/commands.html
5. PostgreSQL — Backup and Restore: https://www.postgresql.org/docs/17/backup.html
6. PostgreSQL — pg_dump: https://www.postgresql.org/docs/17/app-pgdump.html
7. PostgreSQL — pg_restore: https://www.postgresql.org/docs/17/app-pgrestore.html
8. payOS — Webhook schema: https://payos.vn/docs/du-lieu-tra-ve/webhook/
9. payOS — Signature validation: https://payos.vn/docs/tich-hop-webhook/kiem-tra-du-lieu-voi-signature/
10. payOS — Webhook integration overview: https://payos.vn/webhook-la-gi/

**Quy tắc áp dụng nguồn:** Tài liệu bên ngoài chỉ xác nhận cách hoạt động của công cụ/nhà cung cấp; không xác nhận rằng repository CareerOS đã triển khai hoặc chạy PASS. Cấu hình, đường dẫn và tên enum phải đọc từ code thực tế trước khi sửa.

---

**Approval record:** Phase 11 initiation = APPROVED by user on 17/12/2026. Wave A execution scope = APPROVED IN PRINCIPLE. Wave B/C infrastructure and real-money operations = REQUIRE SEPARATE OPERATIONAL APPROVAL. Production Commercial Go-Live = **NO-GO UNTIL GATE C SIGNED**.
