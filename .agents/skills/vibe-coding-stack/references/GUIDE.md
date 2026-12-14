# Hướng Dẫn Sử Dụng Đầy Đủ Bộ Công Cụ & Skills Cho Antigravity

Tài liệu này tổng hợp kết quả kiểm tra an toàn, vị trí cài đặt và hướng dẫn sử dụng chi tiết cho 4 bộ công cụ/skill đã được cài đặt trên máy:

1. **Ponytail** — Viết code gọn hơn, chống over-engineering, tiết kiệm token & thời gian.
2. **OmniRoute** — Local AI Router/Gateway gộp nhiều model/provider, auto-fallback & nén token.
3. **Graphify** — Biến mã nguồn & tài liệu thành đồ thị tri thức (Knowledge Graph) để Agent tra cứu tức thì thay vì đọc lại từng tệp.
4. **Agent Skills (`addyosmani/agent-skills`)** — Bộ 26 kỹ năng chuẩn Senior Engineer để "vibe code" như một lập trình viên thực thụ.

---

## 0. Kết Quả Rà Soát Bảo Mật & Kiểm Tra Virus Trước Khi Cài

| Công cụ / Skill | Nguồn chính thức đã xác minh | Phiên bản | Kiểm tra bảo mật & Windows Defender |
| :--- | :--- | :--- | :--- |
| **Ponytail** | `github.com/DietrichGebert/ponytail` (MIT) | v5.x | Không chứa `.exe`/`.dll`. Quét Windows Defender: **0 mối đe dọa**. |
| **OmniRoute** | `github.com/cheaper-inference/OmniRoute` / npm `omniroute` | **3.8.55** | Đã xác minh bản `3.8.55` **đã vá** các lỗ hổng cũ (CVE-2026-88062, CVE-2026-149132 trên bản `< 3.8.52`). Đã kiểm tra `postinstall.mjs` (sạch). Quét Windows Defender toàn bộ gói cài đặt: **0 mối đe dọa**. |
| **Graphify** | `github.com/Graphify-Labs/graphify` / PyPI `graphifyy` | **0.9.130** | Đã xác minh tên gói chính thức trên PyPI là `graphifyy` (2 chữ `y`) trỏ về `Graphify-Labs/graphify`. Cài tách biệt qua `uv` trên Python 3.12. Quét Windows Defender: **0 mối đe dọa**. |
| **Agent Skills** | `github.com/addyosmani/agent-skills` (Addy Osmani) | Latest (`main`) | Chỉ chứa tệp Markdown (`SKILL.md`) & tài liệu chuẩn, không có file thực thi. Quét Windows Defender: **0 mối đe dọa**. |

> **Lưu ý bảo mật quan trọng khi dùng OmniRoute:** Luôn chạy OmniRoute ở chế độ chỉ nghe cục bộ (`127.0.0.1` / `localhost:20128`), không mở cổng ra mạng ngoài nếu không có tường lửa/xác thực, và thường xuyên cập nhật lên bản mới nhất (`npm install -g omniroute@latest`).

---

## Vị Trí Cài Đặt Trên Máy

- **Tất cả Skills toàn cục của Antigravity (35 skills):**
  `C:\Users\admin-kevin\.gemini\config\skills\`
  *(Antigravity tự động nhận diện mọi thư mục con có tệp `SKILL.md` tại đây cho mọi dự án).*
- **OmniRoute CLI:** `omniroute` (cài đặt toàn cục qua `npm -g`)
- **Graphify CLI & MCP:** `C:\Users\admin-kevin\.local\bin\graphify.exe` và `graphify-mcp.exe` (đã có trong `PATH`)

---

## 1. Ponytail — Viết Code Gọn Hơn, Tốn Ít Token Hơn

**Ponytail** áp dụng tư duy "Lazy Senior Developer" (YAGNI — chỉ viết đúng những gì cần thiết, ưu tiên dùng lại code/thư viện có sẵn trong dự án và tính năng gốc của nền tảng, không cắt giảm bảo mật hay kiểm tra lỗi). Theo benchmark, Ponytail giúp giảm ~45–53% lượng code và token đầu ra.

### Các Skill / Lệnh Ponytail đã cài đặt
Bạn có thể gõ trực tiếp trong khung chat Antigravity (hoặc nhắc tên skill):

| Lệnh / Skill | Công dụng |
| :--- | :--- |
| `/ponytail` hoặc yêu cầu kích hoạt `ponytail` | Chế độ mặc định (`full`). Có 3 mức: `lite` (nhẹ nhàng), `full` (mặc định), `ultra` (tối giản tối đa), hoặc `off`. |
| `/ponytail-review` | Review diff/PR theo góc nhìn senior: kiểm tra bug logic, bảo mật, tải thực tế, test còn thiếu, hiệu năng và code thừa. |
| `/ponytail-audit` | Kiểm toán toàn bộ repo (chỉ đọc, không sửa file), xếp hạng các vấn đề cần sửa trước và phần code có thể xóa/gộp. |
| `/ponytail-debt` | Liệt kê toàn bộ các comment `shortcut:` đã ghi chú trong dự án thành danh sách nợ kỹ thuật. |
| `/ponytail-gain` | Hiển thị bảng thống kê mức tiết kiệm code/token/thời gian từ benchmark của Ponytail. |
| `/ponytail-task-to-pr` | Nhận yêu cầu/ticket, lập kế hoạch, tạo nhánh/worktree, viết code + test và mở PR có vòng tự review. |
| `/ponytail-help` | Bảng tra cứu nhanh các mức độ và lệnh của Ponytail. |

### Mẹo áp dụng Ponytail luôn bật cho một dự án
Nếu muốn Ponytail **luôn tự động áp dụng** cho một dự án cụ thể mà không cần gọi lại mỗi phiên, hãy copy tệp:
`C:\Users\admin-kevin\.gemini\config\skills\ponytail\AGENTS.md`
vào thư mục gốc của dự án đó (để thành `AGENTS.md`). Antigravity sẽ tự động nạp nó làm rule của workspace.

---

## 2. OmniRoute — AI Router / Local Gateway Đa Provider

**OmniRoute** gom nhiều nhà cung cấp AI (API trả phí, gói free-tier, đăng ký cá nhân...) thành một endpoint cục bộ chuẩn OpenAI duy nhất (`http://localhost:20128/v1`), hỗ trợ tự động chuyển dự phòng (auto-fallback) khi hết quota/rate-limit và nén ngữ cảnh để giảm token.

### Cách khởi chạy & sử dụng
Mở PowerShell / Terminal mới và chạy:

```powershell
# Kiểm tra phiên bản
omniroute --version

# Khởi động OmniRoute (mở dashboard quản lý & local proxy tại cổng 20128)
omniroute
```

- **Local API Endpoint:** `http://localhost:20128/v1`
- **Dashboard cấu hình:** Mở trình duyệt truy cập địa chỉ hiển thị trên terminal (mặc định `http://localhost:20128`) để thêm API key / provider, tạo chuỗi fallback (Combo) và bật chế độ nén token.
- **Cập nhật sau này:**
  ```powershell
  npm install -g omniroute@latest
  ```
- **Lưu ý nếu gặp lỗi native module khi chạy lần đầu:** Do chính sách bảo mật của `npm` mới bỏ qua script cài đặt mặc định, nếu lần chạy đầu báo thiếu binary (`better-sqlite3` / `esbuild`), hãy chạy lại:
  ```powershell
  npm install -g --allow-scripts=omniroute,esbuild omniroute@latest
  ```

---

## 3. Graphify — Biến Mã Nguồn Thành Đồ Thị Tri Thức

**Graphify** dùng Tree-sitter AST (chạy cục bộ, hỗ trợ >20 ngôn ngữ) kết hợp phân tích ngữ nghĩa tài liệu (Markdown, PDF, sơ đồ...) để tạo ra một đồ thị tri thức lưu trong thư mục `graphify-out/`. Nhờ đó Agent chỉ cần đọc `GRAPH_REPORT.md` hoặc truy vấn `graph.json` thay vì phải grep/đọc lại hàng chục tệp code tốn token.

### Sử dụng trong Antigravity
Trong bất kỳ thư mục dự án nào, chỉ cần gõ trong khung chat Antigravity:
- `/graphify .` — Quét toàn bộ thư mục hiện tại và tạo đồ thị trong `graphify-out/`.
- `/graphify ./src` — Chỉ quét một thư mục con cụ thể.
- Hoặc yêu cầu: *"Dùng skill graphify để lập bản đồ codebase này trước khi sửa code"*.

### Sử dụng trực tiếp qua Terminal (CLI)
Mở terminal tại thư mục gốc của dự án:

```powershell
# Xem các lệnh hỗ trợ
graphify --help

# Tìm đường đi ngắn nhất giữa 2 hàm/module trong đồ thị đã tạo
graphify path "AuthService" "DatabasePool"

# Giải thích 1 node và các thành phần liên kết xung quanh nó
graphify explain "PaymentController"

# Đọc nhanh một mục trong tài liệu Markdown đã được lập chỉ mục
graphify section "API Architecture"
```

### Các tệp đầu ra trong `graphify-out/`
- `graph.html` — Đồ thị tương tác trực quan (mở bằng trình duyệt để bấm xem node, tìm kiếm, lọc theo cụm module).
- `GRAPH_REPORT.md` — Báo cáo tóm tắt các "God Nodes" (node kết nối nhiều nhất), cấu trúc cộng đồng module và kết nối đáng chú ý.
- `graph.json` — Dữ liệu đồ thị bền vững (dùng lại giữa các phiên làm việc).
- `cache/` — Cache SHA256 giúp các lần chạy sau chỉ phân tích lại những tệp vừa thay đổi.

> **Gợi ý:** Nên thêm `graphify-out/` vào tệp `.gitignore` của dự án nếu bạn không muốn đẩy tệp đồ thị lên Git.

---

## 4. Agent Skills (`addyosmani/agent-skills`) — Vibe Code Chuẩn Lập Trình Viên Thực Thụ

Bộ **26 skills** của Addy Osmani (Google) chuẩn hóa quy trình phát triển phần mềm (SDLC) từ lúc hình thành ý tưởng đến lúc ship ra production, giúp AI không viết "code rác" (AI slop) mà tuân thủ kỷ luật kỹ thuật nghiêm ngặt.

### Quy trình Vibe Coding chuẩn Senior Engineer (6 bước)

```text
[Ý tưởng] -> [Đặc tả] -> [Lập kế hoạch] -> [Code từng lát] -> [Kiểm thử] -> [Review] -> [Triển khai]
```

Antigravity sẽ **tự động nhận diện và kích hoạt** các skill phù hợp theo ngữ cảnh, hoặc bạn có thể gọi đích danh tên skill trong prompt!

### Danh sách đầy đủ 26 Skills đã cài đặt

#### A. Khởi tạo, Ý tưởng & Đặc tả (Spec & Planning)
1. **`interview-me`**: Phỏng vấn từng câu một để làm rõ bạn thực sự muốn xây cái gì trước khi viết spec/code.
2. **`idea-refine`**: Mở rộng và tinh chỉnh ý tưởng thô thành khái niệm sắc nét, kiểm tra các giả định ẩn.
3. **`spec-driven-development`**: Viết tài liệu đặc tả (PRD/Spec) rõ ràng về mục tiêu, phạm vi và tiêu chí nghiệm thu trước khi code.
4. **`planning-and-task-breakdown`**: Chia nhỏ đặc tả thành các task nguyên tử (atomic), có thứ tự và dễ kiểm chứng.
5. **`constraint-driven-development`**: Thiết lập "hợp đồng chất lượng" (`CONSTRAINTS.md`) để AI không lén tắt lint/test hay hạ chuẩn chất lượng.
6. **`context-engineering`**: Tối ưu ngữ cảnh, file rule và cấu trúc phiên làm việc cho Agent.
7. **`using-agent-skills`**: Skill điều phối giúp chọn đúng skill cho từng công việc.

#### B. Thiết kế & Kiến trúc (Design & Architecture)
8. **`api-and-interface-design`**: Thiết kế REST/GraphQL API, ranh giới module và kiểu dữ liệu ổn định.
9. **`frontend-ui-engineering`**: Xây dựng giao diện production-grade, responsive, chuẩn thẩm mỹ (tránh giao diện AI đại trà).
10. **`accessibility-engineering`**: Kiểm toán và sửa lỗi khả năng tiếp cận (WCAG 2.2 AA, keyboard, contrast, screen reader).
11. **`source-driven-development`**: Đối chiếu tài liệu chính thức mới nhất trước khi code để tránh pattern lỗi thời.
12. **`doubt-driven-development`**: Phản biện đối kháng các quyết định quan trọng (auth, bảo mật, migration) trước khi làm.

#### C. Triển khai & Kiểm thử (Build, Test & Debug)
13. **`incremental-implementation`**: Triển khai từng lát mỏng (thin vertical slice), kiểm chứng từng bước thay vì viết ồ ạt.
14. **`test-driven-development`**: Quy trình Red → Green → Refactor (viết test fail trước, viết code pass sau).
15. **`debugging-and-error-recovery`**: Tìm nguyên nhân gốc rễ (root-cause) một cách có hệ thống thay vì đoán mò.
16. **`browser-testing-with-devtools`**: Kiểm thử trực tiếp trên trình duyệt thật (DOM, console, network, hiệu năng).

#### D. Chất lượng, Hiệu năng & Bảo mật (Quality, Perf & Security)
17. **`code-review-and-quality`**: Review code đa trục trước khi merge.
18. **`code-simplification`**: Refactor làm gọn và rõ code mà không thay đổi hành vi.
19. **`performance-optimization`**: Tối ưu hiệu năng frontend, backend, truy vấn DB (N+1, Core Web Vitals).
20. **`security-and-hardening`**: Gia cố bảo mật theo OWASP Top 10, xác thực, session, kiểm tra lỗ hổng thư viện.

#### E. Vận hành, Tài liệu & Phát hành (Git, Docs & Ship)
21. **`git-workflow-and-versioning`**: Quản lý branch, tách commit nguyên tử, viết commit message/changelog, cắt release.
22. **`documentation-and-adrs`**: Viết ADR (Architecture Decision Records) và phát hiện tài liệu bị lệch so với code.
23. **`ci-cd-and-automation`**: Thiết lập pipeline CI/CD, quality gates và tự động chạy test.
24. **`observability-and-instrumentation`**: Thêm logging, metrics, tracing để dễ chẩn đoán trên production.
25. **`deprecation-and-migration`**: Lập kế hoạch chuyển đổi hệ thống/schema DB không downtime (expand/contract).
26. **`shipping-and-launch`**: Checklist trước khi launch, rollout theo từng giai đoạn và kế hoạch rollback.

---

## 5. Combo Quy Trình Khuyên Dùng Cho Các Lần Sau

Khi bắt đầu làm việc với một dự án mới hoặc cũ trong Antigravity, bạn chỉ cần kết hợp theo công thức 4 bước sau:

1. **Hiểu codebase nhanh không tốn token (Dự án có sẵn):**
   > *"Chạy `/graphify .` để tạo đồ thị mã nguồn trước, sau đó đọc `GRAPH_REPORT.md` để nắm kiến trúc."*
2. **Chốt yêu cầu & kế hoạch (Tính năng mới):**
   > *"Dùng `interview-me` hỏi tôi để làm rõ yêu cầu, sau đó dùng `spec-driven-development` và `planning-and-task-breakdown` để lập kế hoạch."*
3. **Code gọn, chuẩn & có test:**
   > *"Kích hoạt `ponytail` và `incremental-implementation` + `test-driven-development` để triển khai từng bước."*
4. **Kiểm tra trước khi hoàn tất / commit:**
   > *"Chạy `/ponytail-review` kết hợp `security-and-hardening` để kiểm tra lại toàn bộ thay đổi."*

---

## 6. Cách Cập Nhật Các Công Cụ Sau Này

```powershell
# Cập nhật OmniRoute
npm install -g omniroute@latest

# Cập nhật Graphify
uv tool upgrade graphifyy
graphify install --platform antigravity-windows

# Kiểm tra danh sách tất cả skills đang cài cho Antigravity
Get-ChildItem "$env:USERPROFILE\.gemini\config\skills" -Directory | Select-Object Name
```
