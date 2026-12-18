# P11 WAVE A — QUYẾT ĐỊNH KIẾN TRÚC (ARCHITECTURE DECISIONS)

**Ngày lập:** 2026-12-18  
**Nhánh:** `phase11/wave-a-ci-db-hardening`

---

## ADR-P11-01: Tách nhánh triển khai từ `main` (`9708d45`) thay vì `v2.0.0-rc2` (`52e3af0`)
- **Bối cảnh:** Tag `v2.0.0-rc2` trỏ đúng về `52e3af0`, nhưng `main` đã tiến thêm 4 commit đã kiểm chứng (`c492939` Backup/Restore, `825ae2b`, `0f1d3f1` Unified Career Context, `9708d45` Profile/Resume fixes).
- **Quyết định:** Giữ nguyên tag `v2.0.0-rc2` không di chuyển; tạo nhánh `phase11/wave-a-ci-db-hardening` từ `9708d45` để không làm mất 4 commit mới nhất và không viết lại Git history.

## ADR-P11-02: Sử dụng Reusable Workflow (`workflow_call`) làm Release Gate bắt buộc
- **Bối cảnh:** Đẩy tag `v*` không đảm bảo CI đã PASS; dùng `needs` giữa 2 workflow độc lập là không hợp lệ trong GitHub Actions.
- **Quyết định:** Biến `.github/workflows/ci.yml` thành reusable workflow (`on: workflow_call`) và gọi trực tiếp từ `deploy.yml` (`verify-release-gate` → `needs: [verify-release-gate]`) trước khi build Docker image.

## ADR-P11-03: Triển khai bằng Immutable Digest (`@sha256:...`) & Chặn Auto-Downgrade DB
- **Bối cảnh:** Tag `:latest` hoặc `:sha` có thể bị ghi đè; lệnh `alembic downgrade -1` tự động khi rollback ứng dụng có nguy cơ xóa bảng và gây mất dữ liệu vĩnh viễn.
- **Quyết định:** `build-and-push` xuất `backend_digest` & `frontend_digest`, lưu `.current_*_digest` trên VPS, và `rollback_release.sh` chặn cứng `--downgrade-db` (`exit 1 [BLOCKED]`), tách biệt hoàn toàn **Application Rollback** khỏi **Database Recovery**.

## ADR-P11-04: Chấp nhận rủi ro có kiểm soát đối với 2 High advisories cần Breaking Major Upgrade (`next@16`, `zod@4`)
- **Bối cảnh:** `npm audit --omit=dev` báo `postcss` (nội bộ `next@15.5.29`) và `zod <4.6.6` yêu cầu `npm audit fix --force` sang `next@16.5.3` và `zod@4.6.7`.
- **Quyết định:** Tuân thủ P11.1.4 không tự nâng cấp major phá vỡ App Router/Zod schemas trong Wave A; cả 2 đều có khả năng khai thác thực tế thấp (build-time CSS nội bộ & backend Pydantic v2 validation) và được theo dõi qua `.github/dependabot.yml` để lên kế hoạch nâng cấp riêng.
