"use client";

import { useQueryClient } from "@tanstack/react-query";
import {
  ArrowRight,
  Building2,
  CheckCircle2,
  Eye,
  EyeOff,
  FileCheck2,
  Loader2,
  ShieldCheck,
  UserPlus,
} from "lucide-react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { useState, type FormEvent } from "react";
import { toast } from "sonner";
import { Alert } from "@/components/ui/alert";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { loginUser } from "@/features/auth/api";
import { setAuthSession } from "@/features/auth/session";
import { ApiClientError, apiRequest } from "@/lib/api-client";

interface Step1RegisterResponse {
  user_id: string;
  employer_id: string;
  email: string;
  full_name: string;
  kyc_status: string;
  role: string;
}

export default function EmployerRegisterPage() {
  const router = useRouter();
  const queryClient = useQueryClient();
  const [fullName, setFullName] = useState("");
  const [contactPhone, setContactPhone] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [showPassword, setShowPassword] = useState(false);

  const [submitting, setSubmitting] = useState(false);
  const [errorMsg, setErrorMsg] = useState<string | null>(null);
  const [createdEmail, setCreatedEmail] = useState<string | null>(null);

  async function handleSubmit(e: FormEvent<HTMLFormElement>) {
    e.preventDefault();
    setErrorMsg(null);
    if (!fullName.trim() || !contactPhone.trim() || !email.trim() || password.length < 8) {
      setErrorMsg("Vui lòng nhập đầy đủ Họ tên, SĐT, Email và Mật khẩu tối thiểu 8 ký tự.");
      return;
    }

    setSubmitting(true);
    try {
      const res = await apiRequest<Step1RegisterResponse>("/employer/auth/register-account", {
        method: "POST",
        body: {
          full_name: fullName.trim(),
          contact_phone: contactPhone.trim(),
          email: email.trim(),
          password,
        },
      });

      // Attempt immediate auto-login so Owner lands directly on Step 2 (/employer)
      try {
        queryClient.clear();
        const authRes = await loginUser({ email: email.trim(), password });
        setAuthSession(authRes.access_token);
        queryClient.clear();
        toast.success("Bước 1 hoàn tất! Mời bạn hoàn thiện Hồ sơ công ty & Xác thực GPKD.");
        router.replace("/employer");
        return;
      } catch {
        // Supabase email confirmation may be required before first login
        setCreatedEmail(res.data.email);
        toast.success("Tạo tài khoản Nhà tuyển dụng thành công!");
      }
    } catch (err) {
      setErrorMsg(
        err instanceof ApiClientError
          ? err.message
          : "Không thể đăng ký tài khoản. Vui lòng kiểm tra lại thông tin.",
      );
    } finally {
      setSubmitting(false);
    }
  }

  return (
    <div className="min-h-screen bg-background">
      <header className="border-b border-border bg-surface">
        <div className="mx-auto flex h-14 max-w-6xl items-center justify-between px-4 sm:h-16 sm:px-6">
          <Link href="/" className="inline-flex items-center gap-2 text-sm font-bold text-foreground">
            <span className="flex h-8 w-8 items-center justify-center rounded-lg bg-primary text-white">
              <Building2 className="h-4 w-4" />
            </span>
            <span>CareerOS Business</span>
          </Link>
          <div className="flex items-center gap-2">
            <Button variant="ghost" size="sm" asChild>
              <Link href="/login">Cổng Ứng viên</Link>
            </Button>
            <Button variant="outline" size="sm" asChild>
              <Link href="/employer/login">Đăng nhập B2B</Link>
            </Button>
          </div>
        </div>
      </header>

      <main className="mx-auto max-w-4xl px-4 py-8 sm:px-6 lg:py-12">
        {/* Clear 2-Step Guided Onboarding Progress Bar */}
        <div className="mb-8 grid gap-3 sm:grid-cols-2">
          <div className="flex items-center gap-3 rounded-xl border-2 border-primary bg-primary/5 p-3.5">
            <span className="flex h-8 w-8 shrink-0 items-center justify-center rounded-full bg-primary text-xs font-bold text-white">
              1
            </span>
            <div>
              <p className="text-xs font-bold text-primary">Bước 1 · Tạo tài khoản đăng nhập</p>
              <p className="text-[11px] text-text-secondary">
                Điền thông tin đăng nhập Chủ Doanh nghiệp (30 giây)
              </p>
            </div>
          </div>
          <div className="flex items-center gap-3 rounded-xl border border-border bg-surface p-3.5 opacity-80">
            <span className="flex h-8 w-8 shrink-0 items-center justify-center rounded-full border border-border bg-surface-muted text-xs font-bold text-text-secondary">
              2
            </span>
            <div>
              <p className="text-xs font-bold text-foreground">
                Bước 2 · Hồ sơ công ty &amp; Xác thực GPKD tự động
              </p>
              <p className="text-[11px] text-text-secondary">
                Kê khai MST, Người đại diện, Địa chỉ &amp; tải bản scan GPKD để đối chiếu
              </p>
            </div>
          </div>
        </div>

        {createdEmail ? (
          <Card className="mx-auto max-w-lg border-success/40 bg-success/5">
            <CardContent className="space-y-4 p-6 text-center">
              <CheckCircle2 className="mx-auto h-10 w-10 text-success" />
              <h1 className="text-xl font-bold text-foreground">
                Hoàn tất Bước 1: Tạo tài khoản thành công!
              </h1>
              <p className="text-sm text-text-secondary">
                Tài khoản <strong>{createdEmail}</strong> (Chủ Doanh nghiệp) đã sẵn sàng. Nếu hộp
                thư yêu cầu xác thực email, vui lòng bấm xác nhận rồi đăng nhập để thực hiện{" "}
                <strong>Bước 2: Hoàn thiện Hồ sơ công ty &amp; Tải GPKD xác thực tự động</strong>.
              </p>
              <Button onClick={() => router.push("/employer/login")}>
                Đăng nhập để sang Bước 2
                <ArrowRight className="ml-1.5 h-4 w-4" />
              </Button>
            </CardContent>
          </Card>
        ) : (
          <div className="grid items-start gap-6 lg:grid-cols-12">
            <div className="space-y-4 lg:col-span-5">
              <Badge variant="ai" className="gap-1.5">
                <ShieldCheck className="h-3.5 w-3.5" />
                <span>Quy trình 2 bước chuẩn Doanh nghiệp</span>
              </Badge>
              <h1 className="text-2xl font-bold tracking-tight text-foreground sm:text-3xl">
                Đăng ký Cổng Nhà tuyển dụng B2B
              </h1>
              <p className="text-sm leading-relaxed text-text-secondary">
                Không cần điền biểu mẫu dài ngay lập tức. Tạo tài khoản đăng nhập trước, sau đó tải
                bản scan <strong>Giấy phép kinh doanh (GPKD/ĐKKD)</strong> để hệ thống tự động
                trích xuất &amp; xác thực danh tính tức thì.
              </p>
              <div className="space-y-2.5 rounded-xl border border-border bg-surface p-4 text-xs text-text-secondary">
                <p className="flex items-center gap-2 font-semibold text-foreground">
                  <UserPlus className="h-4 w-4 text-primary" />
                  Tài khoản tách biệt hoàn toàn khỏi Ứng viên
                </p>
                <p className="flex items-center gap-2 font-semibold text-foreground">
                  <FileCheck2 className="h-4 w-4 text-success" />
                  Tự động đối chiếu GPKD (MST, Tên, Người đại diện)
                </p>
                <p className="flex items-center gap-2 font-semibold text-foreground">
                  <ShieldCheck className="h-4 w-4 text-primary" />
                  Phân quyền nhân sự HR nội bộ 5 cấp bậc
                </p>
              </div>
            </div>

            <Card className="border-primary/20 shadow-sm lg:col-span-7">
              <CardHeader className="space-y-1">
                <CardTitle className="text-lg">Bước 1 · Thông tin tài khoản đăng nhập</CardTitle>
                <p className="text-xs text-text-secondary">
                  Người đăng ký sẽ giữ vai trò <strong>Chủ Doanh nghiệp (Owner)</strong>.
                </p>
              </CardHeader>
              <CardContent>
                <form onSubmit={handleSubmit} className="space-y-4" noValidate>
                  {errorMsg ? <Alert variant="error">{errorMsg}</Alert> : null}

                  <div className="grid gap-3 sm:grid-cols-2">
                    <div className="space-y-1.5">
                      <Label htmlFor="reg-fullname">Họ và tên người đăng ký *</Label>
                      <Input
                        id="reg-fullname"
                        value={fullName}
                        onChange={(e) => setFullName(e.target.value)}
                        placeholder="VD: Nguyễn Minh Tuấn"
                        required
                      />
                    </div>
                    <div className="space-y-1.5">
                      <Label htmlFor="reg-phone">Số điện thoại liên hệ *</Label>
                      <Input
                        id="reg-phone"
                        value={contactPhone}
                        onChange={(e) => setContactPhone(e.target.value)}
                        placeholder="0909xxxxxx"
                        required
                      />
                    </div>
                  </div>

                  <div className="space-y-1.5">
                    <Label htmlFor="reg-email">Email doanh nghiệp (dùng để đăng nhập) *</Label>
                    <Input
                      id="reg-email"
                      type="email"
                      autoComplete="email"
                      value={email}
                      onChange={(e) => setEmail(e.target.value)}
                      placeholder="tuyendung@congty.vn"
                      required
                    />
                  </div>

                  <div className="space-y-1.5">
                    <Label htmlFor="reg-password">Mật khẩu (tối thiểu 8 ký tự) *</Label>
                    <div className="relative">
                      <Input
                        id="reg-password"
                        type={showPassword ? "text" : "password"}
                        autoComplete="new-password"
                        value={password}
                        onChange={(e) => setPassword(e.target.value)}
                        placeholder="••••••••"
                        minLength={8}
                        className="pr-10"
                        required
                      />
                      <button
                        type="button"
                        onClick={() => setShowPassword((v) => !v)}
                        className="absolute right-2.5 top-1/2 -translate-y-1/2 text-text-muted hover:text-foreground"
                        aria-label={showPassword ? "Ẩn mật khẩu" : "Hiện mật khẩu"}
                      >
                        {showPassword ? <EyeOff className="h-4 w-4" /> : <Eye className="h-4 w-4" />}
                      </button>
                    </div>
                  </div>

                  <Button type="submit" className="w-full" size="lg" disabled={submitting}>
                    {submitting ? (
                      <>
                        <Loader2 className="mr-2 h-4 w-4 animate-spin" />
                        Đang tạo tài khoản Nhà tuyển dụng...
                      </>
                    ) : (
                      <>
                        Tạo tài khoản &amp; Sang Bước 2 (Hồ sơ GPKD)
                        <ArrowRight className="ml-2 h-4 w-4" />
                      </>
                    )}
                  </Button>

                  <p className="text-center text-xs text-text-secondary">
                    Đã có tài khoản Nhà tuyển dụng?{" "}
                    <Link
                      href="/employer/login"
                      className="font-semibold text-primary hover:underline"
                    >
                      Đăng nhập ngay
                    </Link>
                  </p>
                </form>
              </CardContent>
            </Card>
          </div>
        )}
      </main>
    </div>
  );
}
