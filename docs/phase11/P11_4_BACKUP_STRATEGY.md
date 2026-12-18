# P11.4.1–P11.4.3 — CHIẾN LƯỢC SAO LƯU & MỤC TIÊU RPO/RTO (BACKUP STRATEGY)

**Task ID:** `P11.4.1`, `P11.4.2`, `P11.4.3`  
**Trạng thái:** `VERIFIED` *(PostgreSQL Encrypted Master/Daily Backup + 2-Month Retention đã chạy thực tế trên PG 17.12)* · `BLOCKED` *(Qdrant snapshot & R2 Production cross-bucket replication chưa kiểm chứng trên VPS)*

---

## 1. Danh mục Dữ liệu Cần Bảo vệ & Phân tầng Ưu tiên

| Lớp dữ liệu | Dữ liệu trọng yếu | Chiến lược sao lưu | Mã hóa & Nơi lưu | Retention | Mức ưu tiên |
|---|---|---|---|---|---|
| **PostgreSQL 17 (Supabase)** | Users, Profiles, Plans, Orders, Payments, Quota Ledger, Career Domain, Audit Events, `alembic_version` | (1) Managed Supabase Daily Backup; (2) **Master Backup ngày 01 + Daily Delta 23:55 VN** (`DatabaseBackupService` + `backup_db.sh` `pg_dump -Fc`) | **AES-256-GCM** + **SHA-256** manifest → Local Vault (`chmod 700`) + **Cloudflare R2 Private WORM Bucket** | **2 tháng liên tiếp** (tự xóa tháng cũ hơn) | **P0 — Tối quan trọng** |
| **Cloudflare R2 (Assets)** | CV uploads (PDF/DOCX), Avatars, Portfolio PDFs | Bật R2 Bucket Versioning + tách riêng token với bucket backup | Server-Side Encryption (SSE-S3/R2) | 30 ngày phiên bản cũ | **P1** |
| **Qdrant (Vector DB)** | Collections (`career_profiles`, `skills`, `certifications`, `learning_content`, `interview_knowledge`) | Snapshot định kỳ + có thể **tái tạo (re-embed) từ PostgreSQL** nếu mất | Volume `qdrant_prod_data` + R2 snapshot | 14 ngày | **P2 (Có thể rebuild)** |
| **Redis 7** | Rate limiting, Cache, **Celery Broker** (`appendonly yes` AOF) | Bật AOF persistence; các job dịch/backup đều có cơ chế retry an toàn từ trạng thái DB PostgreSQL | Volume `redis_prod_data` | Ephemeral / AOF | **P2** |
| **Infrastructure & Config** | Docker Compose, Nginx, Prometheus, Grafana, Image Digests, Secrets Recovery | Quản lý bằng Git (`careeros_ai`) + `.current_*_digest` + Offline Break-glass Vault cho `BACKUP_ENCRYPTION_KEY` | Git + Offline Encrypted Vault | Vĩnh viễn theo tag | **P1** |

## 2. Mục tiêu & Phương pháp Đo RPO / RTO
- **RPO mục tiêu:** **≤ 24 giờ** (chu kỳ sao lưu hằng ngày lúc `23:55 Asia/Ho_Chi_Minh`, tối đa mất dữ liệu trong 1 ngày nếu chưa bật Supabase PITR; khuyến nghị bật Supabase PITR trên Production để đưa RPO về **< 5 phút**).
- **RTO mục tiêu:** **≤ 4 giờ (14,400 giây)** — đo tổng thời gian từ lúc tuyên bố sự cố đến khi khôi phục DB + xác minh toàn vẹn bảng/dòng + ứng dụng trả về `/api/v1/health = 200`.
