# P11 WAVE B — DANH MỤC BẰNG CHỨNG (EVIDENCE INDEX)

**Ngày lập:** 2026-12-18  
**Nhánh:** `phase11/wave-a-ci-db-hardening`

| STT | Tài liệu / Bằng chứng | Đường dẫn thực tế |
|---:|---|---|
| 1 | Kiểm toán đầu vào Hạ tầng & Wave A Gate | `docs/phase11/P11_B0_INFRASTRUCTURE_BASELINE_AUDIT.md` |
| 2 | Thiết kế Kiến trúc Triển khai Production | `docs/phase11/P11_3_PRODUCTION_INFRASTRUCTURE_DESIGN.md` |
| 3 | Chuẩn hóa Bảo mật Linux Server | `docs/phase11/P11_3_LINUX_SECURITY_HARDENING.md` |
| 4 | Kiểm định & Chuẩn hóa Docker Production | `docs/phase11/P11_3_DOCKER_DEPLOYMENT_VALIDATION.md` |
| 5 | Báo cáo Mạng, DNS, HTTPS/TLS & Webhook | `docs/phase11/P11_3_NETWORK_TLS_SECURITY_REPORT.md` |
| 6 | Danh mục Quản lý Secrets & Rotation | `docs/phase11/P11_3_SECRETS_MANAGEMENT_REGISTER.md` |
| 7 | Báo cáo Monitoring, Observability & Alerting | `docs/phase11/P11_3_OBSERVABILITY_AND_ALERTING.md` |
| 8 | Chiến lược Backup & RPO/RTO | `docs/phase11/P11_4_BACKUP_STRATEGY.md` |
| 9 | Báo cáo Diễn tập Restore DR B3 | `docs/phase11/P11_4_DR_REHEARSAL_B3_REPORT.md` |
| 10 | Quy trình Application Rollback | `docs/phase11/P11_4_APPLICATION_ROLLBACK_RUNBOOK.md` |
| 11 | Báo cáo Kiểm thử WB-001..WB-028 & DR-01..DR-12 | `docs/phase11/P11_WAVE_B_TEST_REPORT.md` |
| 12 | Sổ đăng ký Rủi ro Wave B | `docs/phase11/P11_WAVE_B_RISK_REGISTER.md` |
| 13 | Báo cáo Nghiệm thu cuối Wave B | `docs/phase11/P11_WAVE_B_ACCEPTANCE_REPORT.md` |
| 14 | File hạ tầng đã kiểm toán read-only | `infra/docker-compose.prod.yml`, `infra/nginx/careeros.conf`, `infra/prometheus/alerts.yml`, `infra/scripts/rehearse_dr_isolated.sh`, `infra/scripts/rollback_release.sh` |
