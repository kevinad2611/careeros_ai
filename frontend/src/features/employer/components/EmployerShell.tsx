"use client";

import { useQuery } from "@tanstack/react-query";
import {
  Building2,
  Coins,
  CreditCard,
  Lock,
  LogOut,
  Menu,
  ShieldCheck,
  UserCheck,
  X,
} from "lucide-react";
import Link from "next/link";
import { usePathname, useRouter } from "next/navigation";
import { useState, type ReactNode } from "react";
import { LanguageSwitcher } from "@/components/shared/LanguageSwitcher";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent } from "@/components/ui/card";
import { Skeleton } from "@/components/ui/skeleton";
import { useLogoutMutation } from "@/features/auth/hooks/use-auth";
import { ApiClientError, apiRequest } from "@/lib/api-client";

interface EmployerWalletSummary {
  wallet: {
    job_post_credits: number;
    candidate_credits: number;
    active_plan_code: string | null;
    active_until: string | null;
    is_expired: boolean;
  };
}

export interface EmployerTenantContext {
  employer: {
    id: string;
    company_name: string;
    tax_code: string;
    kyc_status: string;
  };
  member: {
    id: string;
    role: "owner" | "hr_admin" | "recruiter" | "hiring_manager" | "interviewer";
    department: string | null;
    full_name: string;
    email: string;
  };
  permissions: string[];
  role_catalog: Array<{
    code: string;
    label_vi: string;
    desc_vi: string;
  }>;
}

const ROLE_LABELS_VI: Record<string, string> = {
  owner: "Chủ Doanh nghiệp (Owner)",
  hr_admin: "Quản trị HR",
  recruiter: "Chuyên viên Tuyển dụng",
  hiring_manager: "Quản lý Bộ phận",
  interviewer: "Người phỏng vấn",
};

interface EmployerShellProps {
  children: ReactNode;
}

export function EmployerShell({ children }: EmployerShellProps) {
  const pathname = usePathname();
  const router = useRouter();
  const logoutMutation = useLogoutMutation();
  const [mobileOpen, setMobileOpen] = useState(false);

  const isAuthRoute =
    pathname === "/employer/login" || pathname === "/employer/register";

  const contextQuery = useQuery({
    queryKey: ["employer", "me", "context"],
    enabled: !isAuthRoute,
    retry: false,
    queryFn: async () => {
      const res = await apiRequest<EmployerTenantContext>("/employer/me/context");
      return res.data;
    },
  });

  const canReadBilling = Boolean(
    contextQuery.data?.permissions.includes("billing:read"),
  );

  const billingQuery = useQuery({
    queryKey: ["employer", "billing", "overview"],
    enabled: !isAuthRoute && canReadBilling,
    retry: false,
    queryFn: async () => {
      const res = await apiRequest<EmployerWalletSummary>("/employer/billing/overview");
      return res.data;
    },
  });

  // Bypass authenticated B2B shell on standalone /employer/login & /employer/register
  if (isAuthRoute) {
    return <>{children}</>;
  }

  const handleLogout = async () => {
    await logoutMutation.mutateAsync();
    router.replace("/employer/login");
  };

  if (contextQuery.isLoading) {
    return (
      <div className="mx-auto max-w-5xl space-y-4 p-6">
        <Skeleton className="h-14 w-full" />
        <Skeleton className="h-80 w-full" />
      </div>
    );
  }

  // Strict Tenant & Candidate-vs-Employer Isolation Gate
  if (contextQuery.isError || !contextQuery.data) {
    const err = contextQuery.error;
    const isCandidateBlocked =
      err instanceof ApiClientError && err.code === "EMPLOYER_ACCESS_REQUIRED";
    return (
      <div className="flex min-h-screen items-center justify-center bg-background px-4 py-12">
        <Card className="w-full max-w-lg border-primary/25 shadow-sm">
          <CardContent className="space-y-4 p-6 text-center">
            <span className="mx-auto flex h-12 w-12 items-center justify-center rounded-full bg-primary/10 text-primary">
              <Lock className="h-6 w-6" />
            </span>
            <h1 className="text-xl font-bold text-foreground">
              {isCandidateBlocked
                ? "Khu vực dành riêng cho Nhà tuyển dụng (B2B)"
                : "Vui lòng đăng nhập Cổng Nhà tuyển dụng"}
            </h1>
            <p className="text-sm leading-relaxed text-text-secondary">
              {isCandidateBlocked
                ? "Tài khoản hiện tại của bạn thuộc phân hệ Ứng viên. Để bảo mật và cô lập dữ liệu tuyệt đối giữa Ứng viên và Doanh nghiệp, vui lòng đăng nhập bằng tài khoản Doanh nghiệp hoặc đăng ký mới."
                : "Phiên làm việc Nhà tuyển dụng chưa được xác thực hoặc đã hết hạn. Đăng nhập bằng tài khoản Chủ Doanh nghiệp / Nhân sự HR để tiếp tục."}
            </p>
            <div className="flex flex-wrap justify-center gap-2.5 pt-2">
              <Button asChild>
                <Link href="/employer/login">Đăng nhập Nhà tuyển dụng</Link>
              </Button>
              <Button variant="outline" asChild>
                <Link href="/employer/register">Đăng ký Doanh nghiệp mới</Link>
              </Button>
              <Button variant="ghost" asChild>
                <Link href="/">Về Trang chủ</Link>
              </Button>
            </div>
          </CardContent>
        </Card>
      </div>
    );
  }

  const ctx = contextQuery.data;
  const wallet = billingQuery.data?.wallet;
  const roleLabel = ROLE_LABELS_VI[ctx.member.role] ?? ctx.member.role;

  const renderSidebar = () => (
    <div className="flex h-full flex-col justify-between gap-4">
      <div className="space-y-4">
        <div className="rounded-xl border border-border bg-surface p-3.5">
          <p className="truncate text-xs font-bold text-foreground">
            {ctx.employer.company_name || "Chưa hoàn thiện tên công ty (Bước 2)"}
          </p>
          <p className="mt-0.5 truncate text-[11px] text-text-secondary">
            {ctx.member.full_name} · {ctx.member.email}
          </p>
          <div className="mt-2 flex flex-wrap gap-1.5">
            <Badge variant="ai" className="gap-1 text-[10px]">
              <UserCheck className="h-3 w-3" />
              {roleLabel}
            </Badge>
            {ctx.member.department ? (
              <Badge variant="outline" className="text-[10px]">
                {ctx.member.department}
              </Badge>
            ) : null}
          </div>
        </div>

        {canReadBilling ? (
          <div className="rounded-xl border border-primary/25 bg-primary/5 p-3.5">
            <div className="flex items-center gap-2 text-xs font-bold text-primary">
              <Coins className="h-4 w-4" />
              Ví Dịch vụ B2B
            </div>
            <div className="mt-2.5 grid grid-cols-2 gap-2 text-center">
              <div className="rounded-lg border border-border bg-surface p-2">
                <p className="text-lg font-bold text-foreground">
                  {wallet?.job_post_credits ?? 0}
                </p>
                <p className="text-[10px] text-text-secondary">Lượt đăng tin</p>
              </div>
              <div className="rounded-lg border border-border bg-surface p-2">
                <p className="text-lg font-bold text-foreground">
                  {wallet?.candidate_credits ?? 0}
                </p>
                <p className="text-[10px] text-text-secondary">Lượt lọc/mời</p>
              </div>
            </div>
            {wallet?.active_until ? (
              <p className="mt-2 text-[10px] text-text-secondary">
                Hạn gói: {new Date(wallet.active_until).toLocaleDateString("vi-VN")}
                {wallet.is_expired ? " (Đã hết hạn)" : ""}
              </p>
            ) : (
              <p className="mt-2 text-[10px] text-warning">
                Chưa kích hoạt gói B2B trả phí
              </p>
            )}
          </div>
        ) : null}

        <div className="space-y-1.5 rounded-xl border border-border bg-surface p-3 text-xs text-text-secondary">
          <p className="flex items-center gap-1.5 font-semibold text-foreground">
            <ShieldCheck className="h-3.5 w-3.5 text-success" />
            Cô lập Đa Doanh nghiệp
          </p>
          <p className="text-[11px] leading-relaxed">
            Dữ liệu công ty bạn được cô lập hoàn toàn với các doanh nghiệp khác và phân hệ Ứng viên.
            Tuân thủ Luật BVDLCN 01/01/2026.
          </p>
        </div>
      </div>

      <div className="space-y-2 border-t border-border pt-3">
        <Button type="button" variant="outline" size="sm" className="w-full justify-start" asChild>
          <Link href="/">
            <Building2 className="mr-2 h-4 w-4" />
            Trang chủ CareerOS
          </Link>
        </Button>
        <Button
          type="button"
          variant="ghost"
          size="sm"
          className="w-full justify-start text-text-secondary hover:text-error"
          onClick={handleLogout}
        >
          <LogOut className="mr-2 h-4 w-4" />
          Đăng xuất B2B
        </Button>
      </div>
    </div>
  );

  return (
    <div className="min-h-screen overflow-x-clip bg-background">
      <header className="sticky top-0 z-30 border-b border-border bg-surface/95 backdrop-blur">
        <div className="mx-auto flex h-14 max-w-7xl items-center justify-between gap-2 px-3 sm:h-16 sm:px-6">
          <div className="flex min-w-0 items-center gap-2.5">
            <Button
              type="button"
              variant="outline"
              size="sm"
              className="h-9 w-9 shrink-0 p-0 lg:hidden"
              onClick={() => setMobileOpen((v) => !v)}
              aria-label="Mở menu Nhà tuyển dụng"
            >
              {mobileOpen ? <X className="h-4 w-4" /> : <Menu className="h-4 w-4" />}
            </Button>
            <span className="flex h-8 w-8 shrink-0 items-center justify-center rounded-lg bg-primary text-white">
              <Building2 className="h-4 w-4" />
            </span>
            <span className="truncate text-sm font-bold text-foreground">
              CareerOS Business
            </span>
            <Badge variant="ai" className="hidden shrink-0 text-[10px] sm:inline-flex">
              {roleLabel}
            </Badge>
          </div>
          <div className="flex shrink-0 items-center gap-2">
            {canReadBilling ? (
              <Badge variant="outline" className="hidden font-mono text-[11px] md:inline-flex">
                <CreditCard className="mr-1 h-3 w-3 text-primary" />
                {wallet?.job_post_credits ?? 0} tin · {wallet?.candidate_credits ?? 0} lượt mời
              </Badge>
            ) : null}
            <LanguageSwitcher />
          </div>
        </div>
      </header>

      {mobileOpen ? (
        <div className="fixed inset-0 z-40 lg:hidden">
          <div
            className="fixed inset-0 bg-black/40"
            onClick={() => setMobileOpen(false)}
          />
          <aside className="fixed inset-y-0 left-0 z-50 w-72 max-w-[85vw] overflow-y-auto border-r border-border bg-surface p-4 shadow-xl">
            <div className="mb-4 flex items-center justify-between border-b border-border pb-3">
              <span className="text-sm font-bold text-foreground">CareerOS Business</span>
              <Button
                type="button"
                variant="ghost"
                size="sm"
                className="h-8 w-8 p-0"
                onClick={() => setMobileOpen(false)}
              >
                <X className="h-4 w-4" />
              </Button>
            </div>
            {renderSidebar()}
          </aside>
        </div>
      ) : null}

      <div className="mx-auto flex max-w-7xl gap-6 px-3 py-5 sm:px-6 lg:py-6">
        <aside className="hidden w-64 shrink-0 lg:block">
          <div className="sticky top-20">{renderSidebar()}</div>
        </aside>
        <main className="min-w-0 flex-1">{children}</main>
      </div>
    </div>
  );
}
