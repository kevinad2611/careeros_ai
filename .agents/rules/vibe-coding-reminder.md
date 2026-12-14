---
trigger: always_on
description: >-
  Nhắc nhở người dùng chạy skill vibe-coding-stack (Graphify + Ponytail + Agent Skills + OmniRoute)
  ngay đầu phiên làm việc khi tiếp tục dự án CareerOS, tránh việc quên.
---

# Quy tắc nhắc kích hoạt `vibe-coding-stack` đầu phiên (CareerOS)

Ở **lượt đầu tiên** của phiên làm việc mới trên dự án **CareerOS**, nếu người dùng **chưa** nhắc tới `vibe-coding-stack`, `/graphify`, hoặc `/ponytail`:

1. Kiểm tra nhanh xem `graphify-out/GRAPH_REPORT.md` đã tồn tại chưa.
2. Nhắc ngắn gọn trước khi đọc hàng loạt tệp hoặc viết code:
   > *"Nhắc nhỏ đầu phiên CareerOS: Bạn có muốn tôi kích hoạt `vibe-coding-stack` (kiểm tra/chạy `/graphify .` + bật `ponytail` + Agent Skills) trước khi thực hiện yêu cầu này không?"*
3. Chỉ nhắc **1 lần duy nhất** mỗi phiên. Nếu người dùng đồng ý, nạp ngay skill `vibe-coding-stack` (tại `.agents/skills/vibe-coding-stack/SKILL.md`) kết hợp các chỉ thị trong `.gemini/GEMINI.md`.
