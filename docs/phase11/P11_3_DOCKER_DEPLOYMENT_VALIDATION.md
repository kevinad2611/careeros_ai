# P11.3.3 — KIỂM ĐỊNH & CHUẨN HÓA DOCKER PRODUCTION (DOCKER VALIDATION)

**Task ID:** `P11.3.3`  
**Trạng thái:** `IMPLEMENTED` *(Kiểm toán Dockerfiles xong)* · **`BLOCKED`** *(Chưa có Docker Engine trên máy local Windows và chưa có Staging/Prod VPS để chạy `WB-006..WB-010`)*

---

## 1. Kiểm toán Dockerfiles Hiện hữu (`VERIFIED`)
- **`backend/Dockerfile` (`35` dòng):** Multi-stage build trên `python:3.12-slim`, chạy **non-root `appuser`**, không copy `.env`, cài tối thiểu `libpq5`, `curl`, `fonts-dejavu-core`.
- **`frontend/Dockerfile` (`36` dòng):** Multi-stage build trên `node:22-alpine`, chạy **non-root `nextjs` (UID 1001)**, đã sửa ở Wave A sang **`RUN npm ci`** nghiêm ngặt (bỏ `|| npm install`), output `standalone`.

## 2. Change Request Chuẩn hóa `infra/docker-compose.prod.yml` (Áp dụng ngay sau khi Wave A GO)
1. Nâng `postgres:16-alpine` → **`postgres:17-alpine`** (nếu dùng DB local cho Staging; Production dùng Managed Supabase PG 17).
2. Bổ sung service **`celery_beat`** (`celery -A app.core.celery_app:celery_app beat --loglevel=info`) để tự động chạy lịch backup `23:55` hằng ngày.
3. Bổ sung **resource limits** (`mem_limit`, `cpus`) và **log rotation** (`json-file`, `max-size: "20m"`, `max-file: "5"`) cho mọi container.
4. Bổ sung `healthcheck` cho `frontend` (`wget -qO- http://127.0.0.1:3000/`), `celery_worker` (`celery inspect ping`), `qdrant` (`/readyz`), `nginx`.
5. Hỗ trợ pull theo **immutable image digest** (`ghcr.io/${GHCR_REPO}/backend@${BACKEND_DIGEST}`).
6. Xác nhận toàn bộ data services (`postgres`, `redis`, `qdrant`, `prometheus`, `grafana`) **không có mục `ports:`** (chỉ gắn mạng nội bộ `internal`).
