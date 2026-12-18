# P11.3.2 — CHUẨN HÓA BẢO MẬT LINUX SERVER (LINUX HARDENING SPEC)

**Task ID:** `P11.3.2`  
**Trạng thái:** **`BLOCKED`** *(Chưa có quyền truy cập Linux VPS Production/Staging để thực thi và kiểm thử thực tế; tài liệu là Change Request chuẩn để thực thi ngay khi cấp phát VPS)*

---

## 1. Checklist Hardening Bắt buộc (Ubuntu 24.04 LTS)
1. **SSH Security (`/etc/ssh/sshd_config.d/99-careeros-hardening.conf`):**
   - Tạo user vận hành riêng `careeros-ops` (có `sudo` giới hạn) và **xác minh đăng nhập SSH Key (Ed25519) dự phòng thành công TRƯỚC KHI khóa password**.
   - Đặt `PasswordAuthentication no`, `PermitRootLogin no`, `PubkeyAuthentication yes`, `MaxAuthTries 3`, `AllowUsers careeros-ops`.
   - Duy trì **Emergency Console Access** qua trang quản trị nhà cung cấp VPS (VNC/Serial Console).
2. **Firewall (UFW — Deny-by-Default):**
   - `ufw default deny incoming` · `ufw default allow outgoing`
   - Chỉ mở: `22/TCP` (giới hạn IP văn phòng/VPN/GitHub Actions Deploy IP), `80/TCP` (ACME/redirect), `443/TCP` (HTTPS).
   - **Cấm tuyệt đối public:** `5432` (PostgreSQL), `6379` (Redis), `6333` (Qdrant), `9090` (Prometheus), `3001` (Grafana), `2375/2376` (Docker daemon).
3. **Host & Secrets File Permissions:**
   - Bật `unattended-upgrades` (bản vá bảo mật), đồng bộ giờ `systemd-timesyncd` (`Asia/Ho_Chi_Minh` / UTC), cài `fail2ban` cho `sshd`.
   - Thư mục ứng dụng `/opt/careeros/.env.production`: `chmod 600`, `chown careeros-ops:careeros-ops`.
   - Thư mục sao lưu `/var/backups/careeros_ai/pg_vault`: `chmod 700`, nằm hoàn toàn ngoài webroot.

## 2. Negative Tests Bắt buộc Chạy sau khi Cấp phát VPS (`WB-003`, `WB-004`, `WB-005`)
- `ssh -o PubkeyAuthentication=no root@<VPS_IP>` → Bị từ chối (`Permission denied`).
- `nmap -Pn -p 5432,6379,6333,9090,3001,2375 <VPS_IP>` → Tất cả `filtered/closed`.
- User thường đọc `/opt/careeros/.env.production` → `Permission denied`.
