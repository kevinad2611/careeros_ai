# P11.3.1 — THIẾT KẾ KIẾN TRÚC TRIỂN KHAI PRODUCTION (INFRASTRUCTURE DESIGN)

**Task ID:** `P11.3.1`  
**Trạng thái:** `IMPLEMENTED` *(Thiết kế hoàn chỉnh — chờ cấp phát VPS & phê duyệt Change Request)*

---

## 1. Kiến trúc Topology Mục tiêu (Modular Monolith · Tối ưu Chi phí & Dễ vận hành)

```mermaid
flowchart LR
  User["Người dùng / payOS Webhook"] --> CF["Cloudflare DNS / WAF (HTTPS TLS 1.3)"]
  CF -->|"443/TCP"| Nginx["Nginx Reverse Proxy (Docker internal)"]
  Nginx -->|"/"| FE["Next.js 15 Frontend (:3000)"]
  Nginx -->|"/api/*"| BE["FastAPI Backend x4 workers (:8000)"]
  BE --> PG["Managed PostgreSQL 17 (Supabase)"]
  BE --> Redis["Redis 7 AOF (internal)"]
  BE --> Qdrant["Qdrant v1.12.5 (internal)"]
  BE --> R2["Cloudflare R2 (Private Bucket + WORM Backup)"]
  CeleryW["Celery Worker"] --> Redis
  CeleryB["Celery Beat (23:55 VN Backup)"] --> Redis
  Prom["Prometheus (internal)"] --> BE
  Graf["Grafana (SSH Tunnel / VPN Only)"] --> Prom
```

## 2. Infrastructure Inventory & Capacity Planning (Khởi điểm đề xuất)

| Thành phần | Nơi chạy | Cấu hình khởi điểm tham chiếu | Ghi chú |
|---|---|---|---|
| **App Host (Linux VPS)** | Ubuntu 24.04 LTS (Hetzner / DigitalOcean / VN Cloud — chờ phê duyệt PO) | **4 vCPU · 8 GB RAM · 120 GB NVMe SSD** | Cần đo thực tế tải Staging trước khi chốt cuối |
| **PostgreSQL 17** | Managed Supabase PostgreSQL 17.12 | Pro Plan (Daily Managed Backup + PITR khuyến nghị) | Tách hoàn toàn khỏi VPS App |
| **Object Storage & Backup Vault** | Cloudflare R2 (2 bucket riêng: `assets` & `db-backups-worm`) | Private, 0 VNĐ egress, Object Lock | Tách quyền API Token giữa App và Backup |
| **Redis 7 + Qdrant + Prometheus + Grafana** | Docker Compose internal network trên VPS | Giới hạn RAM rõ ràng (`mem_limit`), không mở cổng public | Chỉ truy cập Grafana qua SSH tunnel / Cloudflare Access |

## 3. Đánh giá Rủi ro Single Point of Failure (SPOF) & Phương án Mở rộng
- **SPOF 1 — Đơn VPS chạy Nginx + Frontend + Backend + Redis + Qdrant:** Giảm thiểu bằng immutable Docker images trên GHCR + script dựng lại VPS mới từ IaC/Compose trong **< 30 phút** + dữ liệu nghiệp vụ nằm ngoài VPS (Supabase PG 17 + Cloudflare R2).
- **Lộ trình mở rộng (Scale Gate 3):** Tách Managed Redis & Managed Qdrant, nhân bản FastAPI/Next.js sau Load Balancer khi vượt 10.000 MAU mà không cần đổi sang Microservices.
