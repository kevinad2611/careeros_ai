# P11 WAVE A — DANH MỤC BẰNG CHỨNG (EVIDENCE INDEX)

**Nhánh:** `phase11/wave-a-ci-db-hardening`  
**Ngày lập:** 2026-12-18  

| STT | Hạng mục bằng chứng | Đường dẫn trong Repository / Artifact | Liên kết Task / Test ID |
|---:|---|---|---|
| 1 | Kiểm toán baseline Git, kiến trúc & Gap Analysis | `docs/phase11/P11_0_BASELINE_AUDIT.md` | `P11.0`, `WA-001`, `WA-002` |
| 2 | Workflow CI tăng cường (Frontend, Backend, PG 17, Security) | `.github/workflows/ci.yml` | `P11.1.1`, `P11.1.2`, `P11.2.2`, `WA-003..008`, `WA-013..018`, `WA-022` |
| 3 | Workflow Release & Deploy có CI Gate, Immutable Digest, Trivy | `.github/workflows/deploy.yml` | `P11.1.5`, `WA-011`, `WA-012` |
| 4 | Giám sát lỗ hổng tự động hàng tuần (Dependabot) | `.github/dependabot.yml` | `P11.1.4`, `WA-010` |
| 5 | Frontend Dockerfile deterministic (`npm ci`) | `frontend/Dockerfile` | `P11.1.1`, `WA-003` |
| 6 | Script App-Only Rollback (chặn auto DB downgrade) | `infra/scripts/rollback_release.sh` | `P11.2.6` |
| 7 | Script xác minh toàn vẹn Schema PostgreSQL (read-only) | `backend/scripts/verify_schema_integrity.py` | `P11.2.3`, `WA-017` |
| 8 | Bộ unit test quản trị CI/CD, isolation & migration recovery | `backend/tests/unit/test_phase11_wave_a_governance.py` | `WA-003`, `WA-011`, `WA-015`, `WA-019`, `WA-022` |
| 9 | Báo cáo triển khai CI/CD & Runbook Repo Admin | `docs/phase11/P11_1_CICD_RELEASE_GOVERNANCE.md` | `P11.1.1` → `P11.1.6` |
| 10 | Báo cáo Migration & Database Integrity | `docs/phase11/P11_2_DATABASE_MIGRATION_VALIDATION.md` | `P11.2.1` → `P11.2.6`, `WA-020` |
| 11 | Báo cáo phát hiện bảo mật & đánh giá `npm audit` | `docs/phase11/P11_WAVE_A_SECURITY_FINDINGS.md` | `P11.1.3`, `P11.1.4`, `WA-009`, `WA-010` |
| 12 | Báo cáo ma trận kiểm thử WA-001 → WA-022 | `docs/phase11/P11_WAVE_A_TEST_REPORT.md` | `WA-001` → `WA-022` |
| 13 | Các quyết định kiến trúc Wave A (ADRs) | `docs/phase11/P11_WAVE_A_ARCHITECTURE_DECISIONS.md` | `P11.1`, `P11.2` |
| 14 | Báo cáo nghiệm thu cuối Wave A | `docs/phase11/P11_WAVE_A_ACCEPTANCE_REPORT.md` | Wave A Gate |
