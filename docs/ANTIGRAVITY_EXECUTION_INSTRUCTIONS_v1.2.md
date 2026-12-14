# Antigravity - CR-CP-001 + CR-CP-002

1. Đọc sáu file `*_CP_v1.2.md`, kiểm kê code và schema thực tế trước khi sửa.
2. Thanh toán P0: Vietcombank bank transfer; cấu hình thông tin tài khoản từ secret/config, không hardcode. Xây reconciliation và manual verification có phân quyền; không đánh dấu paid từ ảnh biên lai.
3. ZaloPay, Viettel Money, VNPay, MoMo: adapter/feature flag mặc định tắt; bật khi merchant onboarding, sandbox, security và QA đạt. Không xóa tích hợp cũ đang vận hành nếu có, chỉ tắt hiển thị theo quyết định được duyệt và đảm bảo xử lý đơn cũ.
4. Song ngữ: Việt là source of truth, lưu trước, dịch EN bất đồng bộ, version theo source; không gửi dữ liệu nhạy cảm chưa được phép; i18n toàn bộ UI tĩnh, kiểm tra không trộn ngôn ngữ.
5. Thực hiện migration additive; test concurrency, idempotency, cross-user access, translation stale/failed, locale switch, Vietcombank reconciliation; chạy lint/test/build.
6. Mỗi task báo files changed, migration, API, test evidence, rollback, và điểm cần duyệt. Không tự khóa Production.
