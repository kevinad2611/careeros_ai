# P11 WAVE A — BÁO CÁO PHÁT HIỆN BẢO MẬT (SECURITY FINDINGS)

**Phạm vi:** Repository Secrets (`P11.1.3`), GitHub Actions Security (`P11.1.2`), Dependencies (`P11.1.4`), Production Credential Isolation (`WA-022`)  
**Ngày rà soát:** 2026-12-18  
**Trạng thái tổng hợp:** **0 Critical** · **2 High (Deferred / Mitigated — Breaking Major Upgrade)** · **1 Moderate** · **0 Exposed Secrets**

---

## 1. Kết quả Quét Bí mật Repository (`P11.1.3` / `WA-009`)

| Phạm vi quét | Công cụ / Lệnh | Kết quả | Trạng thái |
|---|---|---|---|
| Toàn bộ 683 file theo dõi (`git ls-files`) | Kiểm tra `.env*`, `*.pem`, `*.key` | Chỉ có `.env.production.example` (template không chứa secret thật) | `PASS` |
| Quét mẫu khóa thật (`AKIA*`, `ghp_*`, `sk-*`, `PRIVATE KEY`, prefix `PAYOS_*`) | `git grep -n -E ... -- . ':!*.md'` | Exit code `1` (**0 kết quả khớp / 0 rò rỉ**) | `PASS` |
| Cấu hình CI/CD (`ci.yml`, `deploy.yml`) | `test_wa022_ci_workflow_has_zero_production_credentials_and_least_privilege` | `0` thông tin Production DB/Payment/SSH trong CI | `PASS` |
| Tự động hóa lâu dài trên GitHub | `gitleaks/gitleaks-action@v2` (`fetch-depth: 0`) trong `security-ci` | Đã cấu hình, chờ chạy thực tế trên GitHub Actions PR | `READY_FOR_CI` |

---

## 2. Kết quả Kiểm toán Dependencies (`P11.1.4` / `WA-010`)

### 2.1. Frontend (`npm audit --omit=dev --audit-level=high`)
| ID | Gói | Mức độ | Mô tả lỗ hổng | Đánh giá khả năng khai thác thực tế | Quyết định xử lý & Owner |
|---|---|---|---|---|---|
| **DEP-FE-01** | `postcss <=8.5.22` *(phụ thuộc nội bộ của `next@15.5.29`)* | **High** | `GHSA-qx2v-qp2m-jg93`, `GHSA-6g55-p6wh-862q`, `GHSA-fxqj-rqcc-2cmp`, `GHSA-r28c-9q8g-f849` (CSS stringify / `sourceMappingURL` khi biên dịch CSS không tin cậy) | **Thấp trên Production:** CareerOS AI **không nhận CSS từ người dùng cuối**; PostCSS chỉ chạy lúc `next build` với mã nguồn CSS nội bộ trong repo. Bản vá yêu cầu nâng cấp phá vỡ lên `next@16.5.3`. | **Chấp nhận rủi ro có kiểm soát (Deferred đến kế hoạch nâng cấp Next.js 16)** — Owner: Frontend Lead. Không chạy `npm audit fix --force`. |
| **DEP-FE-02** | `zod <4.6.6` | **High** | `GHSA-mrhx-c7xc-m3w5` (tiêu thụ bộ nhớ khi validate mảng/collection quá lớn) | **Thấp trên Production:** Zod chỉ chạy ở trình duyệt client-side trên form có giới hạn độ dài rõ ràng; toàn bộ API backend đều được bảo vệ độc lập bằng **Pydantic v2** và rate-limiting. Bản vá yêu cầu breaking major `zod@4.6.7`. | **Chấp nhận rủi ro có kiểm soát (Deferred đến kỳ nâng cấp Zod v4)** — Owner: Frontend Lead. |
| **DEP-FE-03** | 1 gói Moderate | **Moderate** | Cảnh báo phụ thuộc gián tiếp | Không ảnh hưởng trực tiếp luồng nghiệp vụ Production | Theo dõi tự động qua `.github/dependabot.yml` hàng tuần. |

### 2.2. Backend Python & Container Images
- **`pip-audit` & `Trivy`:** Máy local Windows chưa cài sẵn `pip-audit` và `trivy` binary, nhưng cả 2 đã được cấu hình chạy tự động trong `.github/workflows/ci.yml` (`security-ci`) và `.github/workflows/deploy.yml` (`build-and-push`), kèm `.github/dependabot.yml` theo dõi `pip`, `npm`, `docker`, `github-actions` hàng tuần.

---

## 3. Đánh giá Bảo mật GitHub Actions (`P11.1.2`)
- **Đã khắc phục:** Top-level `permissions: contents: read`; chỉ cấp `packages: write` cục bộ trong `build-and-push`; không sử dụng `pull_request_target`; không nối chuỗi untrusted inputs vào shell; khóa `concurrency: production-deploy` (`cancel-in-progress: false`).
- **Tồn đọng cần Repo Admin xử lý (`P11.1.6` — `BLOCKED`):** Bật Branch Protection trên `main` và Required Reviewers + Prevent Self-Review trên Environment `production`.
