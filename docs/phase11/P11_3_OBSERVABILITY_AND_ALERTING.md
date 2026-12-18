# P11.3.6 — BÁO CÁO GIÁM SÁT, OBSERVABILITY & ALERTING

**Task ID:** `P11.3.6`  
**Trạng thái:** `IMPLEMENTED` *(Đã có Prometheus + Grafana + 10 alert rules trong `infra/prometheus/alerts.yml`)* · **`BLOCKED`** *(Chưa có VPS/Staging để chạy live dashboard & controlled alert simulation `WB-018`, `WB-019`)*

---

## 1. Kiểm toán Hệ thống Hiện hữu (`infra/prometheus/alerts.yml`)
- **Đã có sẵn (10 rules):** `CareerOSBackendDown`, `CareerOSHighErrorRate` (>1% 5xx), `CareerOSCrudLatencyP95Breach` (>2s), `CareerOSAiLatencyP95Breach` (>10s), `CareerOSDatabaseUnavailable`, `CareerOSRedisUnavailable`, `CareerOSCeleryWorkerUnavailable`, `CareerOSPaymentMismatchDetected`, `CareerOSTranslationJobsFailed`, `CareerOSAIGatewayFailureSpike`.
- **Khoảng trống cần bổ sung (Change Request sau Wave A GO):**
  1. **`CareerOSDiskUsageWarning` (>80%) & `CareerOSDiskUsageCritical` (>90%)** (qua `node_exporter`).
  2. **`CareerOSBackupAgeStale` (>26 giờ)** (xuất gauge `careeros_last_successful_backup_timestamp_seconds` từ `DatabaseBackupService`).
  3. **`CareerOSPaymentWebhookFailureSpike`** cho `payos` và `sepay` (`401`/5xx webhook).
  4. **`CareerOSContainerRestartLoop`** (`changes(container_start_time_seconds[15m]) > 3`).
  5. **Alertmanager routing** (Telegram / Slack / Email Oncall) kèm chính sách không ghi PII (email, CV text, số tài khoản đầy đủ) vào log/alert.

## 2. Quy trình Kiểm thử Cảnh báo (`WB-019` — Thực thi trên Staging)
1. Tạm dừng `celery_worker` hoặc kích hoạt test metric trên Staging.
2. Xác nhận Prometheus chuyển `PENDING → FIRING`, Alertmanager gửi thông báo đúng kênh trong `< 3 phút`.
3. Ghi nhận thời điểm phát hiện, xác nhận (Ack), xử lý (Restart/Recovery) và đóng sự cố vào Incident Log.
