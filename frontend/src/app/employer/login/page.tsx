"use client";

import { useQueryClient } from "@tanstack/react-query";
import {
  Building2,
  Eye,
  EyeOff,
  Loader2,
  Lock,
  ShieldCheck,
  Users,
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
import { loginUser, logoutUser } from "@/features/auth/api";
import { clearAuthSession, setAuthSession } from "@/features/auth/session";
import { ApiClientError, apiRequest } from "@/lib/api-client";

interface EmployerContextCheck {
  employer: { company_name: string };
  member: { role: string; full_name: string };
}

export default function EmployerLoginPage() {
  const router = useRouter();
  const queryClient = useQueryClient();
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [showPassword, setShowPassword] = useState(false);
  const [submitting, setSubmitting] = useState(false);
  const [errorMsg, setErrorMsg] = useState<string | null>(null);

  async function handleSubmit(e: FormEvent<HTMLFormElement>) {
    e.preventDefault();
    setErrorMsg(null);
    if (!email.trim() || !password) {
      setErrorMsg("Vui lòng nhập đầy đủ Email doanh nghiệp và Mật khẩu.");
      return;
    }

    setSubmitting(true);
    try {
      // STRICT MULTI-TENANT CACHE ISOLATION: wipe any previous user/tenant cache before login
      queryClient.clear();
      const authRes = await loginUser({ email: email.trim(), password });
      setAuthSession(authRes.access_token);
      queryClient.clear();

      // Strict B2B Isolation Check: verify account belongs to an active Employer Tenant
      try {
        const ctxRes = await apiRequest<EmployerContextCheck>("/employer/me/context");
        toast.success(
          `Đăng nhập thành công vào ${ctxRes.data.employer.company_name} (${ctxRes.data.member.role})`,
        );
        router.replace("/employer");
      } catch (ctxErr) {
        // Pure candidate or deactivated member -> immediately revoke session on B2B portal
        clearAuthSession();
        queryClient.clear();
        void logoutUser().catch(() => {});
        if (ctxErr instanceof ApiClientError && ctxErr.code === "EMPLOYER_ACCESS_REQUIRED") {
          setErrorMsg(
            "Tài khoản này thuộc phân hệ Ứng viên, không có quyền truy cập Cổng Nhà tuyển dụng B2B. Vui lòng đăng nhập tại trang Ứng viên hoặc đăng ký tài khoản Doanh nghiệp mới.",
          );
        } else {
          setErrorMsg(
            ctxErr instanceof ApiClientError
              ? ctxErr.message
              : "Không thể xác minh quyền truy cập doanh nghiệp.",
          );
        }
      }
    } catch (err) {
      if (err instanceof ApiClientError && err.code === "EMAIL_NOT_VERIFIED") {
        setErrorMsg(
          "Email doanh nghiệp chưa được xác thực. Vui lòng kiểm tra hộp thư để xác thực email trước khi đăng nhập.",
        );
      } else if (err instanceof ApiClientError) {
        setErrorMsg(err.message);
      } else {
        setErrorMsg("Không thể kết nối máy chủ đăng nhập. Vui lòng thử lại sau giây lát.");
      }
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
              <Link href="/login">Dành cho Ứng viên</Link>
            </Button>
            <Button size="sm" asChild>
              <Link href="/employer/register">Đăng ký Doanh nghiệp</Link>
            </Button>
          </div>
        </div>
      </header>

      <main className="mx-auto grid max-w-6xl items-center gap-8 px-4 py-10 sm:px-6 lg:grid-cols-12 lg:py-16">
        <div className="space-y-5 lg:col-span-6">
          <Badge variant="ai" className="gap-1.5">
            <ShieldCheck className="h-3.5 w-3.5" />
            <span>Multi-Tenant Isolation · RBAC 5 Cấp Bậc</span>
          </Badge>
          <h1 className="text-3xl font-bold tracking-tight text-foreground sm:text-4xl">
            Cổng Đăng nhập Nhà tuyển dụng &amp; Bộ phận HR
          </h1>
          <p className="text-sm leading-relaxed text-text-secondary sm:text-base">
            Không gian làm việc cô lập hoàn toàn cho từng doanh nghiệp. Dữ liệu tin tuyển dụng,
            ví dịch vụ B2B, ứng viên và nhân sự HR được tách biệt tuyệt đối giữa các công ty và
            tách biệt khỏi phân hệ Ứng viên.
          </p>
          <div className="grid gap-3 sm:grid-cols-2">
            <div className="rounded-xl border border-border bg-surface p-3.5">
              <p className="flex items-center gap-1.5 text-xs font-semibold text-foreground">
                <Lock className="h-3.5 w-3.5 text-primary" />
                Cô lập đa doanh nghiệp
              </p>
              <p className="mt-1 text-xs text-text-secondary">
                Mọi truy vấn đều gắn cứng mã doanh nghiệp từ phiên xác thực, chống truy cập chéo.
              </p>
            </div>
            <div className="rounded-xl border border-border bg-surface p-3.5">
              <p className="flex items-center gap-1.5 text-xs font-semibold text-foreground">
                <Users className="h-3.5 w-3.5 text-primary" />
                Phân quyền 5 cấp bậc
              </p>
              <p className="mt-1 text-xs text-text-secondary">
                Owner · HR Admin · Recruiter · Hiring Manager · Interviewer.
              </p>
            </div>
          </div>
        </div>

        <div className="lg:col-span-6">
          <Card className="mx-auto max-w-md border-primary/20 shadow-sm">
            <CardHeader className="space-y-1">
              <CardTitle className="text-xl">Đăng nhập CareerOS Business</CardTitle>
              <p className="text-xs text-text-secondary">
                Dùng tài khoản Chủ Doanh nghiệp hoặc tài khoản Nhân sự HR do công ty bạn cấp.
              </p>
            </CardHeader>
            <CardContent>
              <form onSubmit={handleSubmit} className="space-y-4" noValidate>
                {errorMsg ? <Alert variant="error">{errorMsg}</Alert> : null}

                <div className="space-y-1.5">
                  <Label htmlFor="emp-login-email">Email doanh nghiệp / nhân sự</Label>
                  <Input
                    id="emp-login-email"
                    type="email"
                    autoComplete="email"
                    placeholder="hr@congty.vn"
                    value={email}
                    onChange={(e) => setEmail(e.target.value)}
                    required
                  />
                </div>

                <div className="space-y-1.5">
                  <Label htmlFor="emp-login-password">Mật khẩu</Label>
                  <div className="relative">
                    <Input
                      id="emp-login-password"
                      type={showPassword ? "text" : "password"}
                      autoComplete="current-password"
                      placeholder="••••••••"
                      value={password}
                      onChange={(e) => setPassword(e.target.value)}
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

                <Button type="submit" className="w-full" disabled={submitting}>
                  {submitting ? (
                    <>
                      <Loader2 className="mr-2 h-4 w-4 animate-spin" />
                      Đang xác thực quyền doanh nghiệp...
                    </>
                  ) : (
                    "Đăng nhập Cổng Nhà tuyển dụng"
                  )}
                </Button>

                <p className="text-center text-xs text-text-secondary">
                  Doanh nghiệp chưa có tài khoản?{" "}
                  <Link href="/employer/register" className="font-semibold text-primary hover:underline">
                    Đăng ký ngay
                  </Link>
                </p>
              </form>
            </CardContent>
          </Card>
        </div>
      </main>
    </div>
  );
}
