# CareerOS AI v1.2 — Quyết định Kiến trúc (ARCHITECTURE DECISIONS — ADRs)

- **Ngày lập:** 2026-12-14 (Phase 0 — System Discovery)
- **Phạm vi:** Enterprise Control Panel (`CR-CP-001`) + Vietcombank P0 & Bilingual Engine (`CR-CP-002`).

---

## ADR-001: Mở rộng Modular Monolith, Giữ nguyên `/api/v1` & 32 Bảng Hiện hữu
- **Quyết định:** Bổ sung các bounded contexts mới (`admin`, `iam`, `catalog`, `payment_orchestration`, `localization`) dưới dạng module sạch trong `backend/app/modules/` cùng FastAPI app hiện tại; tuyệt đối không tách microservices và không sửa phá vỡ bất kỳ endpoint `/api/v1/*` nào đang hoạt động.
- **Lý do:** Đảm bảo 100% tương thích ngược cho 20 routes Frontend và 84 unit tests hiện có; vận hành gọn trên Hetzner VPS + Supabase Cloud.
- **Rollback:** Tắt feature flags tương ứng hoặc rollback Docker image SHA cũ; mọi migration từ `014` trở đi đều additive (chỉ tạo bảng/cột nullable hoặc có default).

## ADR-002: RBAC Deny-by-Default tách khỏi `users.user_class` & Supabase JWT Role
- **Quyết định:** Không tái sử dụng `users.user_class` cho phân quyền quản trị. Lưu vai trò quản trị trong bảng riêng `roles`, `permissions`, `role_permissions`, `role_assignments(subject_id, role_code, scope_type, scope_id)` và kiểm tra ở backend qua FastAPI Dependency `require_permission(code, scope)`.
- **Lý do:** Chống leo thang đặc quyền (privilege escalation) qua JWT claim hoặc cập nhật profile; hỗ trợ phân quyền chi tiết theo 6 vai trò (`super_admin`, `platform_operator`, `finance_admin`, `product_admin`, `ai_admin`, `security_auditor`) và nguyên tắc 4 mắt (maker ≠ checker).
- **Bảo mật:** Không có endpoint tự nâng quyền; Super Admin đầu tiên chỉ cấp qua CLI bootstrap đọc biến môi trường `BOOTSTRAP_SUPER_ADMIN_EMAIL`.

## ADR-003: Plan Versioning Bất biến & Snapshot Giá trên Order
- **Quyết định:** Mọi thay đổi giá/quyền lợi phải tạo `plan_versions` mới ở trạng thái `draft → pending_approval → published → archived`. Khi khách hàng tạo đơn hàng (`orders`), snapshot `plan_version_id`, `amount`, `currency`, `duration_days` và `entitlements_snapshot`.
- **Lý do:** Bảo vệ thuê bao cũ và đơn hàng đang chờ chuyển khoản Vietcombank không bị thay đổi giá ngầm; giữ nguyên 4 mức giá hiện hành (`0 / 49k / 99k / 299k`) cho phiên bản `v1`.

## ADR-004: Vietcombank Bank Transfer (P0) với Đối soát 2 Bước & Gateway Feature Flags
- **Quyết định:**
  1. Ưu tiên **Vietcombank Bank Transfer** là phương thức thanh toán mặc định (`payment.gateway.vietcombank = true`). Thông tin STK/chủ TK/chi nhánh đọc 100% từ secret config (`VCB_*`), không hardcode.
  2. Mỗi đơn hàng sinh mã tham chiếu duy nhất (ví dụ `COS261214XXXX`) và mã QR chuyển khoản chuẩn VietQR (nếu đủ config). Trạng thái chỉ chuyển `pending → paid` sau khi đối soát hợp lệ (bank feed / đối tác đối soát hoặc xác minh 2 bước của `finance_admin`) khớp số tiền + mã tham chiếu + tài khoản thụ hưởng.
  3. Các cổng khác (`vnpay`, `momo`, `zalopay`, `viettel_money`) đi qua giao diện `PaymentGatewayAdapter` chuẩn và **mặc định tắt** bằng feature flags trên UI checkout mới; vẫn giữ nguyên webhook & lịch sử của giao dịch cũ.
- **Lý do:** Đáp ứng `CR-CP-002`, loại bỏ rủi ro kích hoạt gói giả mạo từ browser redirect hoặc ảnh chụp biên lai.

## ADR-005: Bilingual Content Engine (`vi` Source of Truth → `en` Async Versioned)
- **Quyết định:** Tiếng Việt (`vi`) là nguồn gốc bắt buộc. Lưu bản tiếng Việt đồng bộ trong transaction chính trước, sau đó phát sinh `translation_jobs` để Celery Worker dịch sang tiếng Anh (`en`) qua AI Gateway + `TranslationValidator` (bảo toàn UUID, email, URL, số tiền, mã chứng chỉ/ngành/kỹ năng, tên riêng) và lưu vào `localized_content` gắn với `source_version`.
- **Lý do:** Không để lỗi/timeout AI làm mất dữ liệu gốc; sửa tiếng Việt tự động đánh dấu bản tiếng Anh `stale` và dịch lại; UI ở `en` chỉ hiển thị bản `ready` khớp `source_version` (nếu chưa sẵn sàng hiển thị thông báo tiếng Anh nhất quán, không trộn tiếng Việt).
- **Quyền riêng tư:** Dữ liệu nhạy cảm của ứng viên (CV, lương, phỏng vấn) chỉ chạy dịch tự động khi có sự đồng ý (`bilingual_auto_translate_consent = true`).
