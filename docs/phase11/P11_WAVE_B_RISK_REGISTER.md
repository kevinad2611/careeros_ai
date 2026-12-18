# P11 WAVE B — SỔ ĐĂNG KÝ RỦI RO (RISK REGISTER)

**Ngày lập:** 2026-12-18

| Mã rủi ro | Mức độ | Mô tả rủi ro | Tác động | Biện pháp giảm thiểu & Owner | Trạng thái |
|---|---|---|---|---|---|
| **RB-01** | **P0 (Critical)** | Wave A chưa đạt `GO` (`P11.1.6` Branch Protection & PR CI runner chưa hoàn tất). | Không có bảo chứng CI/Security tự động chặn lỗi trước khi phát hành. | Repo Admin mở PR `phase11/wave-a-ci-db-hardening` và bật Branch Protection + Prod Required Reviewers. | **OPEN (BLOCKER)** |
| **RB-02** | **P0 (Critical)** | Chưa có Linux VPS Staging/Production, Domain, DNS và Let's Encrypt TLS để chạy kiểm thử hạ tầng thực tế (`WB-003..WB-013`, `WB-018..WB-019`, `WB-026`). | Không thể chứng minh vận hành thực tế cho Production Go-Live. | PO/DevOps phê duyệt cấp phát 1 VPS Staging/Prod (4 vCPU / 8GB RAM), trỏ DNS và thực thi Change Request P11.3. | **OPEN (BLOCKER)** |
| **RB-03** | **P0 (High)** | `infra/nginx/careeros.conf` chưa có block HTTPS `443`, chưa chặn `/metrics` & `/docs`, chưa có location riêng cho `/api/v1/billing/webhooks/payos`. | Lộ endpoint nội bộ hoặc lỗi redirect webhook thanh toán payOS. | Áp dụng Change Request P11.3.4 ngay sau khi Wave A GO và trước khi deploy Staging. | **OPEN** |
| **RB-04** | **P1 (High)** | `infra/docker-compose.prod.yml` thiếu `celery_beat`, thiếu `mem_limit`/log rotation, còn dùng `postgres:16-alpine` thay vì `17`. | Lịch backup 23:55 không tự chạy trong Docker Prod; nguy cơ đầy ổ đĩa vì log không xoay vòng. | Áp dụng Change Request P11.3.3 ngay sau khi Wave A GO. | **OPEN** |
| **RB-05** | **P1 (Medium)** | `infra/prometheus/alerts.yml` thiếu alert Disk >80%/90%, Backup Age >26h và payOS/SePay webhook failures. | Chậm phát hiện đầy đĩa hoặc hỏng lịch sao lưu. | Áp dụng Change Request P11.3.6 và test alert trên Staging. | **OPEN** |
| **RB-06** | **P1 (Medium)** | Đơn VPS chạy đồng thời Nginx + FE + BE + Redis + Qdrant (SPOF ứng dụng). | Gián đoạn tạm thời nếu VPS phần cứng gặp sự cố. | Dữ liệu trọng yếu tách sang Supabase PG 17 + Cloudflare R2 WORM; quy trình dựng lại VPS < 30 phút bằng immutable digest. | **MITIGATED** |
