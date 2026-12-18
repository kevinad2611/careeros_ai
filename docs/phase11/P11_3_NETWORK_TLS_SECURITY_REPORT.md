# P11.3.4 — BÁO CÁO MẠNG, DNS, HTTPS/TLS & WEBHOOK READINESS

**Task ID:** `P11.3.4`  
**Trạng thái:** **`BLOCKED`** *(Chưa có domain/DNS Production trỏ về VPS thực tế để kiểm chứng `WB-011..WB-013`; đã kiểm toán cấu hình Nginx hiện hữu và lập Change Request)*

---

## 1. Kiểm toán `infra/nginx/careeros.conf` Hiện hữu
- Đã có: `client_max_body_size 12m`, `X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY`, `Referrer-Policy: strict-origin-when-cross-origin`, `Strict-Transport-Security`, proxy `/api/` và `/`.
- **Khoảng trống cần bổ sung trước Go-Live:**
  1. Bổ sung server block `listen 443 ssl http2` với TLS 1.2/1.3 + Let's Encrypt auto-renewal (`certbot renew --deploy-hook "docker exec careeros-prod-nginx nginx -s reload"`) và redirect `301` từ `80 → 443` (ngoại trừ `/.well-known/acme-challenge/`).
  2. Chặn public truy cập `/metrics`, `/docs`, `/redoc`, `/openapi.json` (`return 403;`) trên Production.
  3. Bổ sung `location = /api/v1/billing/webhooks/payos` và `location = /api/v1/billing/webhooks/sepay`:
     - Public HTTPS, **không redirect**, **không yêu cầu cookie/auth trình duyệt**, **không bị Cloudflare Bot/WAF Challenge**, áp `limit_req` hợp lý, chuyển thẳng tới FastAPI để xác thực chữ ký **HMAC-SHA256** / **Apikey**.
  4. Bổ sung `Content-Security-Policy` ở chế độ report-only trước khi enforce để tránh phá vỡ Web Speech API / Tailwind / Next.js inline scripts.

> **Lưu ý tuân thủ:** Không đăng ký Webhook Production trên `my.payos.vn` trong Wave B.
