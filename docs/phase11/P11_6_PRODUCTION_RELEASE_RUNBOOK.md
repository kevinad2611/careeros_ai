# P11.6 — QUY TRÌNH PHÁT HÀNH PRODUCTION CÓ KIỂM SOÁT (PRODUCTION RELEASE RUNBOOK)

**Baseline SHA:** `c933e34` · **Trạng thái:** `READY_FOR_EXECUTION_AFTER_GO` *(Cấm thực thi khi chưa có quyết định GO & đủ chữ ký)*

---

## 1. Pre-Deployment Checklist (Bắt buộc 100% trước khi triển khai)
- [ ] Wave A = `GO`, Wave B = `GO`, Wave C = `GO`, `P11_FINAL_GO_NO_GO.md` đã có đủ chữ ký phê duyệt.
- [ ] Ghi nhận Approved Commit SHA & Immutable Digests (`backend_digest`, `frontend_digest`) từ GitHub Actions.
- [ ] Chụp **Pre-Deployment Encrypted Backup** (AES-256-GCM + SHA-256) và xác minh lưu trên Cloudflare R2 WORM.
- [ ] Xác minh `.env.production` (`chmod 600`), DNS/TLS, Prometheus/Grafana/Alertmanager và danh sách On-call.

## 2. Controlled Deployment Sequence (Chỉ dùng Immutable Digest)
1. Gắn tag release mới (VD `v2.0.0`) → `deploy.yml` chạy `Gate 1 (CI+DB+Security)` → `Gate 2 (Build+Trivy+Digest)` → `Gate 3 (Staging Smoke)` → tạm dừng chờ **Gate 4 Production Approval**.
2. Người phê duyệt độc lập ký duyệt trên GitHub Environment `production`.
3. `deploy-hetzner` kéo đúng `@sha256:...` digest, chạy `backup_db.sh` → `alembic upgrade head` → `bootstrap_admin` → rolling restart `backend`, `celery_worker`, `celery_beat`, `frontend` → kiểm tra `/api/v1/health`.

## 3. Post-Deployment Monitoring & Rollback Triggers
- **Mốc giám sát bắt buộc:** **15 phút** · **1 giờ** · **24 giờ** (Availability, HTTP 5xx < 1%, API latency, PG/Redis/Celery health, payOS Webhook failures, Reconciliation, CPU/RAM/Disk).
- **Kích hoạt Rollback ngay nếu:** Lộ secrets, lỗi bảo mật nghiêm trọng, kích hoạt gói sai / double activation, lệch đối soát nghiêm trọng, lỗi toàn vẹn DB, hoặc dịch vụ gián đoạn kéo dài.
- **Lệnh Rollback ứng dụng (không bao giờ auto-downgrade DB):** `bash infra/scripts/rollback_release.sh <PREVIOUS_APPROVED_TAG>`.
