# P11.3.5 — DANH MỤC QUẢN LÝ SECRETS (SECRETS MANAGEMENT REGISTER)

**Task ID:** `P11.3.5`  
**Trạng thái:** `PASS` *(Audit & Inventory không chứa giá trị bí mật; 0 secret rò rỉ trong repo/CI)* · `BLOCKED` *(Chưa nạp Production Secrets trên VPS/GitHub Environment `production`)*

---

## 1. Phân loại & Danh mục Secrets (Tuyệt đối KHÔNG ghi giá trị thật)

| Nhóm | Biến cấu hình | Phân loại | Chủ sở hữu (Owner) | Nơi lưu trữ Production | Chu kỳ Rotation |
|---|---|---|---|---|---|
| **Public Config** | `NEXT_PUBLIC_API_BASE_URL`, `NEXT_PUBLIC_APP_URL`, `PAYOS_GATEWAY_ID` | Public | Tech Lead | GitHub Repo Vars | Khi đổi domain |
| **Internal Config** | `APP_ENV=production`, `AI_QUOTA_ENFORCED=true`, `BACKUP_VAULT_DIR` | Internal | DevOps / SRE | `/opt/careeros/.env.production` (`chmod 600`) | Khi đổi hạ tầng |
| **Supabase / Auth** | `SUPABASE_JWT_SECRET`, `SUPABASE_SERVICE_ROLE_KEY`, `SUPABASE_ANON_KEY` | **Critical** | Security Lead | `.env.production` (`chmod 600`) | 90 ngày / ngay khi nghi lộ |
| **PostgreSQL** | `DATABASE_URL`, `POSTGRES_PASSWORD` | **Critical** | DB Admin | `.env.production` (`chmod 600`) | 90 ngày |
| **Redis / Qdrant** | `REDIS_PASSWORD`, `QDRANT_API_KEY` | Sensitive | DevOps / SRE | `.env.production` (`chmod 600`) | 90 ngày |
| **Cloudflare R2** | `R2_ACCESS_KEY_ID`, `R2_SECRET_ACCESS_KEY` *(tách riêng token App vs Backup)* | **Critical** | DevOps / SRE | `.env.production` (`chmod 600`) | 90 ngày |
| **AI Gateway** | `OPENAI_API_KEY`, `ANTHROPIC_API_KEY`, `GEMINI_API_KEY` | Sensitive | AI Lead | `.env.production` (`chmod 600`) | 90 ngày |
| **Payment Gateways** | `PAYOS_CLIENT_ID`, `PAYOS_API_KEY`, `PAYOS_CHECKSUM_KEY` (P0); `SEPAY_API_KEY` (P1); `VCB_ACCOUNT_NUMBER` (P2) | **Critical** | Finance + Security | `.env.production` (`chmod 600`) — **0 plaintext trong DB** | 90 ngày / ngay khi nghi lộ |
| **Backup Encryption** | `BACKUP_ENCRYPTION_KEY` (256-bit hex, lưu bản sao dự phòng trong Password Manager offline) | **Critical** | SRE + Security | `.env.production` (`chmod 600`) + Offline Break-glass Vault | 180 ngày (giữ khóa cũ đến hết hạn retention 2 tháng) |
| **Deploy / CI** | `HETZNER_HOST`, `HETZNER_USER`, `HETZNER_SSH_KEY` | **Critical** | DevOps / SRE | **Chỉ trong GitHub Environment `production` Secrets** | 90 ngày |

## 2. Quy trình Rotation Khẩn cấp (`DR-09`)
1. Thu hồi khóa cũ tại nhà cung cấp (payOS / Supabase / R2 / OpenAI / VPS `authorized_keys`).
2. Tạo khóa mới, cập nhật `/opt/careeros/.env.production` (`chmod 600`) hoặc GitHub Environment `production`.
3. Rolling restart container (`docker compose up -d --no-deps backend celery_worker celery_beat`), kiểm tra `/api/v1/health` & `/api/v1/billing/gateways`, ghi nhận Incident Audit Log.
