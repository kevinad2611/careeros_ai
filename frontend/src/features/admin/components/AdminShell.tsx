"use client";

import {
  Activity,
  ArrowLeft,
  BadgeCheck,
  Briefcase,
  Building2,
  CheckSquare,
  Cpu,
  CreditCard,
  Database,
  DollarSign,
  FileSearch,
  Flag,
  FolderTree,
  GitBranch,
  HardDrive,
  Layers,
  Lock,
  LogOut,
  MapPin,
  Menu,
  ShieldCheck,
  Sliders,
  Users,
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
import { ApiClientError } from "@/lib/api-client";
import { getAdminDict, useI18n } from "@/lib/i18n";
import { cn } from "@/lib/utils";
import { useAdminPermissionsQuery } from "../hooks";

interface AdminShellProps {
  children: ReactNode;
}

export function AdminShell({ children }: AdminShellProps) {
  const pathname = usePathname();
  const router = useRouter();
  const logoutMutation = useLogoutMutation();
  const { locale } = useI18n();
  const isVi = locale === "vi";
  const t = getAdminDict(locale);
  const permsQuery = useAdminPermissionsQuery();
  const [mobileMenuOpen, setMobileMenuOpen] = useState(false);

  async function handleSwitchToAdminLogin() {
    try {
      await logoutMutation.mutateAsync();
    } catch {
      // Ignore logout network error and still route to login
    }
    router.replace(`/login?next=${encodeURIComponent(pathname || "/admin")}`);
  }

  if (permsQuery.isLoading) {
    return (
      <div className="mx-auto max-w-6xl space-y-4 p-6">
        <Skeleton className="h-14 w-full" />
        <Skeleton className="h-72 w-full" />
      </div>
    );
  }

  if (permsQuery.isError || !permsQuery.data) {
    const isUnauthenticated =
      permsQuery.error instanceof ApiClientError && permsQuery.error.status === 401;
    return (
      <div className="flex min-h-screen w-full items-center justify-center bg-background p-6">
        <Card className="w-full max-w-md border-error/30 shadow-sm">
          <CardContent className="space-y-4 p-6 text-center">
            <div className="mx-auto flex h-12 w-12 items-center justify-center rounded-full bg-error/10 text-error">
              <Lock className="h-6 w-6" />
            </div>
            <h1 className="text-lg font-bold text-foreground">
              {isUnauthenticated
                ? isVi
                  ? "Vui lòng đăng nhập tài khoản Quản trị (401)"
                  : "Admin Sign-In Required (401)"
                : t.forbidden.title}
            </h1>
            <p className="text-sm leading-relaxed text-text-secondary">
              {isUnauthenticated
                ? isVi
                  ? "Phiên đăng nhập chưa được xác thực hoặc đã hết hạn. Vui lòng đăng nhập lại bằng tài khoản quản trị nền tảng."
                  : "Your session is missing or expired. Please sign in with a platform administrator account."
                : t.forbidden.desc}
            </p>
            <div className="space-y-2 pt-1">
              <Button
                type="button"
                className="w-full"
                onClick={handleSwitchToAdminLogin}
                disabled={logoutMutation.isPending}
              >
                <LogOut className="mr-2 h-4 w-4" />
                {isVi
                  ? "Đăng xuất & Đăng nhập tài khoản Quản trị"
                  : "Sign Out & Sign In as Admin"}
              </Button>
              <div className="grid grid-cols-2 gap-2">
                <Button variant="outline" size="sm" asChild>
                  <Link href="/employer">
                    <Building2 className="mr-1.5 h-3.5 w-3.5" />
                    {isVi ? "Cổng Nhà tuyển dụng" : "Employer Portal"}
                  </Link>
                </Button>
                <Button variant="outline" size="sm" asChild>
                  <Link href="/">
                    <ArrowLeft className="mr-1.5 h-3.5 w-3.5" />
                    {isVi ? "Về Trang chủ" : "Home"}
                  </Link>
                </Button>
              </div>
            </div>
          </CardContent>
        </Card>
      </div>
    );
  }

  const permSet = new Set(permsQuery.data.permissions);

  const navGroups = [
    {
      title: isVi ? "Vận hành & Doanh thu" : "Operations & Revenue",
      items: [
        { href: "/admin", label: t.nav.dashboard, icon: Activity, required: "admin.dashboard:read" },
        { href: "/admin/plans", label: t.nav.plans, icon: Layers, required: "plans:read" },
        {
          href: "/admin/reconciliations",
          label: t.nav.reconciliations,
          icon: Building2,
          required: "payments:read",
        },
        {
          href: "/admin/payment-gateways",
          label: isVi ? "Cổng Thanh toán" : "Payment Gateways",
          icon: CreditCard,
          required: "payments:read",
        },
        {
          href: "/admin/revenue",
          label: isVi ? "Phân tích Doanh thu" : "Revenue Analytics",
          icon: DollarSign,
          required: "payments:read",
        },
        {
          href: "/admin/ai-ops",
          label: isVi ? "Vận hành AI (FinOps)" : "AI Operations (FinOps)",
          icon: Cpu,
          required: "ai_governance:read",
        },
        {
          href: "/admin/ollama",
          label: isVi ? "Cấu hình Ollama Local" : "Ollama Local Config",
          icon: HardDrive,
          required: "ai_governance:read",
        },
      ],
    },
    {
      title: isVi ? "Nghề nghiệp & Master Data" : "Career & Master Data",
      items: [
        {
          href: "/admin/taxonomy",
          label: t.nav.taxonomy,
          icon: FolderTree,
          required: "master_data:read",
        },
        {
          href: "/admin/occupations",
          label: isVi ? "Nghề nghiệp L4 & Cấp bậc" : "Occupations L4 & Levels",
          icon: Briefcase,
          required: "master_data:read",
        },
        {
          href: "/admin/job-roles",
          label: isVi ? "Chức danh Chuẩn (Roles)" : "Standardized Job Roles",
          icon: BadgeCheck,
          required: "master_data:read",
        },
        {
          href: "/admin/career-paths",
          label: isVi ? "Đồ thị Lộ trình & Pháp lý" : "Career Paths & Licensing",
          icon: GitBranch,
          required: "master_data:read",
        },
        {
          href: "/admin/career-reviews",
          label: isVi ? "Thẩm định & Xuất bản" : "Review & Publication",
          icon: CheckSquare,
          required: "master_data:read",
        },
        {
          href: "/admin/locations",
          label: isVi ? "Địa giới 2 cấp & KCN" : "VN 2-Tier Locations & KCN",
          icon: MapPin,
          required: "master_data:read",
        },
      ],
    },
    {
      title: isVi ? "Hệ thống & Bảo mật" : "System & Security",
      items: [
        { href: "/admin/flags", label: t.nav.flags, icon: Flag, required: "feature_flags:read" },
        { href: "/admin/configs", label: t.nav.configs, icon: Sliders, required: "configs:read" },
        {
          href: "/admin/backups",
          label: isVi ? "Sao lưu & Khôi phục DB" : "DB Backup & Restore",
          icon: Database,
          required: "configs:read",
        },
        { href: "/admin/users", label: t.nav.users, icon: Users, required: "users:read" },
        {
          href: "/admin/employers",
          label: isVi ? "Duyệt KYC Doanh nghiệp" : "Employer KYC Review",
          icon: Building2,
          required: "users:read",
        },
        { href: "/admin/audit", label: t.nav.audit, icon: FileSearch, required: "audit_logs:read" },
      ],
    },
  ]
    .map((group) => ({
      ...group,
      items: group.items.filter((item) => permSet.has(item.required)),
    }))
    .filter((group) => group.items.length > 0);

  const renderNav = (onNavigate?: () => void) => (
    <nav aria-label={t.brandTitle} className="space-y-4">
      {navGroups.map((group) => (
        <div key={group.title} className="space-y-1">
          <p className="px-3 text-[11px] font-semibold uppercase tracking-wider text-text-muted">
            {group.title}
          </p>
          <div className="flex flex-col gap-0.5">
            {group.items.map((item) => {
              const Icon = item.icon;
              const active = pathname === item.href;
              return (
                <Link
                  key={item.href}
                  href={item.href}
                  onClick={onNavigate}
                  className={cn(
                    "flex items-center gap-2.5 rounded-lg border px-3 py-2 text-sm font-medium transition-colors",
                    active
                      ? "border-primary/40 bg-primary-soft/80 text-primary"
                      : "border-transparent text-text-secondary hover:border-border hover:bg-surface hover:text-foreground",
                  )}
                >
                  <Icon className="h-4 w-4 shrink-0" />
                  <span className="min-w-0 leading-snug">{item.label}</span>
                </Link>
              );
            })}
          </div>
        </div>
      ))}
    </nav>
  );

  return (
    <div className="min-h-screen overflow-x-clip bg-background">
      <header className="sticky top-0 z-30 border-b border-border bg-surface/95 backdrop-blur">
        <div className="mx-auto flex h-14 max-w-7xl items-center justify-between gap-2 px-3 sm:h-16 sm:px-6">
          <div className="flex min-w-0 items-center gap-2">
            <Button
              type="button"
              variant="outline"
              size="sm"
              className="h-9 w-9 shrink-0 p-0 lg:hidden"
              aria-label={isVi ? "Mở menu quản trị" : "Open admin menu"}
              onClick={() => setMobileMenuOpen((v) => !v)}
            >
              {mobileMenuOpen ? <X className="h-4 w-4" /> : <Menu className="h-4 w-4" />}
            </Button>
            <span className="flex h-8 w-8 shrink-0 items-center justify-center rounded-lg bg-primary text-white">
              <ShieldCheck className="h-4 w-4" />
            </span>
            <span className="truncate whitespace-nowrap text-sm font-bold text-foreground">
              <span className="sm:hidden">Control Panel</span>
              <span className="hidden sm:inline">{t.brandTitle}</span>
            </span>
            <Badge variant="ai" className="hidden shrink-0 text-[11px] md:inline-flex">
              {t.brandBadge}
            </Badge>
          </div>
          <div className="flex shrink-0 items-center gap-1.5 sm:gap-2">
            <div className="hidden flex-wrap gap-1 md:flex">
              {permsQuery.data.roles.map((r) => (
                <Badge key={r} variant="outline" className="font-mono text-[10px]">
                  {r}
                </Badge>
              ))}
            </div>
            <LanguageSwitcher />
            <Button size="sm" variant="outline" className="h-9 shrink-0 px-2.5 sm:px-3" asChild>
              <Link href="/dashboard" aria-label={t.backToApp}>
                <ArrowLeft className="h-3.5 w-3.5 sm:mr-1.5" />
                <span className="hidden whitespace-nowrap sm:inline">{t.backToApp}</span>
              </Link>
            </Button>
          </div>
        </div>
      </header>

      {/* Mobile Slide-Over Drawer */}
      {mobileMenuOpen ? (
        <div className="fixed inset-0 z-40 lg:hidden">
          <div
            className="fixed inset-0 bg-black/40 backdrop-blur-xs"
            onClick={() => setMobileMenuOpen(false)}
          />
          <aside className="fixed inset-y-0 left-0 z-50 w-72 max-w-[85vw] overflow-y-auto border-r border-border bg-surface p-4 shadow-xl">
            <div className="mb-4 flex items-center justify-between border-b border-border pb-3">
              <span className="text-sm font-bold text-foreground">{t.brandTitle}</span>
              <Button
                type="button"
                variant="ghost"
                size="sm"
                className="h-8 w-8 p-0"
                onClick={() => setMobileMenuOpen(false)}
              >
                <X className="h-4 w-4" />
              </Button>
            </div>
            {renderNav(() => setMobileMenuOpen(false))}
          </aside>
        </div>
      ) : null}

      <div className="mx-auto flex max-w-7xl gap-6 px-3 py-5 sm:px-6 lg:py-6">
        <aside className="hidden w-60 shrink-0 lg:block">
          <div className="sticky top-20 max-h-[calc(100vh-6rem)] overflow-y-auto pr-1">
            {renderNav()}
          </div>
        </aside>
        <main className="min-w-0 flex-1">{children}</main>
      </div>
    </div>
  );
}
