# P10.1 — Báo cáo Kiểm toán Động cơ Song ngữ (`P10_BILINGUAL_AUDIT.md`)

- **Phạm vi kiểm toán:** `backend/app/modules/i18n/`, `backend/app/core/celery_app.py`, `frontend/src/lib/i18n/`, `frontend/src/components/shared/BilingualContentDisplay.tsx`, và dữ liệu thực tế trên PostgreSQL.

## 1. Đối chiếu 7 Tiêu chí Bắt buộc (Task G)

| # | Tiêu chí kiểm toán | Trạng thái | Bằng chứng thực tế |
|---|---|---|---|
| 1 | Người dùng lưu tiếng Việt thành công | **Implemented (Unit Verified)** | `BilingualContentService.save_vietnamese_source` lưu `locale='vi'` ngay trong transaction; bản gốc không bị AI ghi đè. |
| 2 | Hệ thống tạo `translation_job` | **Partial (`Medium`)** | Endpoint `POST /api/v1/i18n/content/source` tạo `translation_jobs` thành công và `celery_app.py` đã đăng ký `app.modules.i18n.tasks`, **nhưng** `ProfileService`/`PortfolioService` chưa tự gọi `save_vietnamese_source` + `.delay()` khi người dùng lưu form hồ sơ. Thực tế DB: `localized_content = 0`, `translation_jobs = 0`. |
| 3 | Bản tiếng Anh được lưu | **Implemented (Unit Verified)** | `process_translation_job` upsert `locale='en'` gắn đúng `source_version` & `translation_status='ready'`. Chưa kiểm thử chạy thật qua Celery + Redis Worker end-to-end. |
| 4 | Nội dung cập nhật làm bản dịch cũ hết hiệu lực (`stale`) | **Implemented (Unit Verified)** | Test `test_cr_cp_002_d_updating_vietnamese_marks_en_stale_and_hides_stale_en` pass; `get_localized_field(..., locale='en')` trả `value=None` + `"English translation in progress"`. |
| 5 | Giao diện tiếng Anh không trộn nhãn tiếng Việt | **Partial (`Medium`)** | Từ điển tĩnh VI/EN và `TranslationValidator` (`VIETNAMESE_LEAKAGE_DETECTED`) đã có; **nhưng** chưa có Playwright E2E crawl toàn bộ 26 routes ở 2 chế độ `vi`/`en`, và `BilingualContentDisplay.tsx` chưa gắn vào màn hình Profile/Portfolio. |
| 6 | Không dịch sai mã, URL, số tiền và tên riêng | **Implemented (Unit Verified)** | `TranslationValidator.validate` kiểm định UUID, email, URL, số tiền/phần trăm, mã chứng chỉ (`AZ-104`, `ISO-27001`), mã đơn (`ORD-...`, `COS...`), tên riêng (`test_cr_cp_002_f`). |
| 7 | Không gửi dữ liệu nhạy cảm sang AI khi chưa có quyền xử lý | **Implemented (Unit Verified)** | `is_sensitive=True` khi `bilingual_auto_translate_consent=False` chặn gửi AI, đánh dấu `needs_review` + `CONSENT_REQUIRED` (`test_sensitive_content_without_consent_blocks_external_translation`). **Thiếu:** Chưa có nút gạt UI cho người dùng bật/tắt `bilingual_auto_translate_consent` trên `/profile`. |

## 2. Locale Persistence
- **Đã xác minh:** `frontend/src/lib/i18n/context.tsx` cập nhật React state + Cookie + `localStorage` + gọi nền `PATCH /api/v1/i18n/preferences` (`user_profiles.preferred_locale`) **không reload trang** nên giữ nguyên form/wizard/payment state.

## 3. Hạng mục cần hoàn tất ở `P10.6`
1. Nối `save_vietnamese_source` + Celery `.delay()` vào luồng lưu hồ sơ/kinh nghiệm và bật `BilingualContentDisplay` + công tắc `bilingual_auto_translate_consent` trên `/profile`.
2. Bổ sung endpoint `POST /api/v1/i18n/jobs/{job_id}/retry` và chạy kiểm thử end-to-end qua Celery Worker thật.
3. Thiết lập Playwright E2E kiểm tra không trộn ngôn ngữ trên toàn bộ route trọng yếu (`vi`/`en` snapshots).
