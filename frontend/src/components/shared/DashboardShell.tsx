"use client";

import { useQuery } from "@tanstack/react-query";
import {
  BarChart3,
  BookOpen,
  Bot,
  Building2,
  ClipboardCheck,
  Compass,
  CreditCard,
  Crown,
  DollarSign,
  FileText,
  Gift,
  Globe,
  LayoutDashboard,
  Lock,
  LogOut,
  MailCheck,
  Menu,
  Mic,
  Sparkles,
  User,
  X,
  Zap,
} from "lucide-react";
import Link from "next/link";
import { usePathname, useRouter } from "next/navigation";
import { useState, type ReactNode } from "react";
import { LanguageSwitcher } from "@/components/shared/LanguageSwitcher";
import { UserAvatar } from "@/components/shared/UserAvatar";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { useLogoutMutation } from "@/features/auth/hooks/use-auth";
import { useUserProfileQuery } from "@/features/profile/hooks/use-profile";
import { useSubscriptionStatusQuery } from "@/features/subscription/hooks/use-subscription";
import { apiRequest } from "@/lib/api-client";
import { getCommonDict, useI18n } from "@/lib/i18n";
import { cn } from "@/lib/utils";

interface DashboardShellProps {
  children: ReactNode;
}

export function DashboardShell({ children }: DashboardShellProps) {
  const pathname = usePathname();
  const router = useRouter();
  const logoutMutation = useLogoutMutation();
  const profileQuery = useUserProfileQuery();
  const subscriptionQuery = useSubscriptionStatusQuery();
  const pendingInvitesQuery = useQuery({
    queryKey: ["candidate", "invitations"],
    enabled: profileQuery.data?.user_class !== "employer",
    refetchInterval: 60_000,
    queryFn: async () => {
      const res = await apiRequest<Array<{ id: string; status: string }>>(
        "/employer/candidate/invitations",
      );
      return res.data;
    },
  });
  const pendingInviteCount = (pendingInvitesQuery.data ?? []).filter(
    (inv) => inv.status === "pending",
  ).length;
  const { locale } = useI18n();
  const t = getCommonDict(locale);
  const [mobileMenuOpen, setMobileMenuOpen] = useState(false);

  const sub = subscriptionQuery.data;
  const activeTier = sub?.billing_tier ?? "free";
  const ent = sub?.entitlements;

  const coreNavItems = [
    { href: "/dashboard", label: t.nav.dashboard, icon: LayoutDashboard, badge: null },
    { href: "/profile", label: t.nav.profile, icon: User, badge: null },
    {
      href: "/quick-profile",
      label: locale === "vi" ? "Hồ sơ Phổ thông & HĐLĐ" : "Quick Worker Dossier",
      icon: ClipboardCheck,
      badge: locale === "vi" ? "2 phút" : "2 min",
    },
    {
      href: "/invitations",
      label: locale === "vi" ? "Lời mời Phỏng vấn" : "Interview Invitations",
      icon: MailCheck,
      badge:
        pendingInviteCount > 0
          ? locale === "vi"
            ? `${pendingInviteCount} mới`
            : `${pendingInviteCount} new`
          : null,
    },
    { href: "/resume", label: t.nav.resume, icon: FileText, badge: null },
    { href: "/career", label: t.nav.career, icon: Compass, badge: null },
    { href: "/portfolio", label: t.nav.portfolio, icon: Globe, badge: null },
  ] as const;

  const growthNavItems = [
    { href: "/interview", label: t.nav.interview, icon: Mic, badge: null },
    {
      href: "/salary",
      label: t.nav.salary,
      icon: DollarSign,
      badge: sub && !ent?.salary_intelligence ? "Premium" : null,
    },
    {
      href: "/learning",
      label: t.nav.learning,
      icon: BookOpen,
      badge: sub && !ent?.learning_recommendations ? "Premium" : null,
    },
    {
      href: "/analytics",
      label: t.nav.analytics,
      icon: BarChart3,
      badge: sub && !ent?.career_analytics_full ? "Lite" : null,
    },
    { href: "/referral", label: t.nav.referral, icon: Gift, badge: null },
    {
      href: "/ai-settings",
      label: locale === "vi" ? "Cấu hình AI cá nhân" : "Personal AI (BYOK)",
      icon: Bot,
      badge: "BYOK",
    },
    { href: "/billing", label: t.nav.billing, icon: CreditCard, badge: null },
  ] as const;

  async function handleLogout() {
    try {
      await logoutMutation.mutateAsync();
    } finally {
      router.push("/login");
    }
  }

  // Strict Employer-vs-Candidate Isolation: pure B2B employer accounts cannot enter Candidate workspace
  if (profileQuery.data?.user_class === "employer") {
    return (
      <div className="flex min-h-screen w-full items-center justify-center bg-background p-6">
        <div className="w-full max-w-md space-y-4 rounded-xl border border-primary/25 bg-surface p-6 text-center shadow-sm">
          <div className="mx-auto flex h-12 w-12 items-center justify-center rounded-full bg-primary/10 text-primary">
            <Building2 className="h-6 w-6" />
          </div>
          <h1 className="text-lg font-bold text-foreground">
            {locale === "vi"
              ? "Tài khoản này thuộc Phân hệ Nhà tuyển dụng (B2B)"
              : "This account belongs to the Employer Portal (B2B)"}
          </h1>
          <p className="text-sm leading-relaxed text-text-secondary">
            {locale === "vi"
              ? "Để cô lập tuyệt đối dữ liệu giữa Doanh nghiệp và Ứng viên, tài khoản Nhà tuyển dụng chỉ hoạt động trong không gian CareerOS Business."
              : "To maintain strict isolation between Employers and Candidates, employer accounts operate exclusively inside CareerOS Business."}
          </p>
          <div className="flex flex-col gap-2 pt-1">
            <Button asChild className="w-full">
              <Link href="/employer">
                <Building2 className="mr-2 h-4 w-4" />
                {locale === "vi" ? "Mở Cổng Nhà tuyển dụng" : "Go to Employer Portal"}
              </Link>
            </Button>
            <Button type="button" variant="outline" className="w-full" onClick={handleLogout}>
              <LogOut className="mr-2 h-4 w-4" />
              {locale === "vi" ? "Đăng xuất để đổi tài khoản" : "Sign out to switch account"}
            </Button>
          </div>
        </div>
      </div>
    );
  }

  const renderLink = (item: {
    href: string;
    label: string;
    icon: typeof LayoutDashboard;
    badge: string | null;
  }) => {
    const Icon = item.icon;
    const active = pathname === item.href || pathname.startsWith(`${item.href}/`);
    return (
      <Link
        key={item.href}
        href={item.href}
        title={item.label}
        onClick={() => setMobileMenuOpen(false)}
        className={cn(
          "flex min-h-[38px] items-center justify-between gap-1.5 rounded-lg px-2.5 py-2 text-sm font-medium transition-colors",
          active
            ? "bg-primary-soft text-primary"
            : "text-text-secondary hover:bg-surface-muted hover:text-foreground",
        )}
      >
        <span className="flex min-w-0 items-center gap-2.5">
          <Icon className="h-4 w-4 shrink-0" />
          <span className="truncate">{item.label}</span>
        </span>
        {item.badge ? (
          <span className="inline-flex shrink-0 items-center gap-0.5 rounded-full border border-border bg-surface-muted px-1.5 py-0.5 text-[10px] font-semibold leading-none text-text-secondary">
            {item.badge === "Premium" ? <Lock className="h-2.5 w-2.5" /> : null}
            {item.badge}
          </span>
        ) : null}
      </Link>
    );
  };

  const tierLabel = t.shell.tierNames[activeTier];
  const tierCard = (
    <Link
      href="/billing"
      onClick={() => setMobileMenuOpen(false)}
      className={cn(
        "mb-2 block rounded-lg border p-2.5 transition-colors hover:opacity-95",
        activeTier === "professional"
          ? "border-ai-accent/40 bg-ai-soft/60"
          : activeTier === "monthly_premium"
            ? "border-primary/30 bg-primary-soft"
            : activeTier === "job_hunt_pass"
              ? "border-warning/40 bg-warning/5"
              : "border-border bg-surface-muted/60",
      )}
    >
      <div className="flex items-center justify-between gap-2">
        <span className="text-[11px] font-medium text-text-muted">
          {t.shell.currentPlanLabel}
        </span>
        <Badge
          variant={
            activeTier === "professional" || activeTier === "monthly_premium"
              ? "ai"
              : activeTier === "job_hunt_pass"
                ? "warning"
                : "outline"
          }
          className="gap-1 text-[10px]"
        >
          {activeTier === "professional" ? <Crown className="h-2.5 w-2.5" /> : null}
          {activeTier === "job_hunt_pass" ? <Zap className="h-2.5 w-2.5" /> : null}
          {tierLabel}
        </Badge>
      </div>
      <div className="mt-1 flex items-center justify-between text-[11px]">
        <span className="text-text-secondary">
          {sub
            ? sub.ai_quota_limit === null
              ? sub.days_remaining !== null && sub.days_remaining !== undefined
                ? locale === "vi"
                  ? `Còn ${sub.days_remaining} ngày · AI ∞`
                  : `${sub.days_remaining}d left · AI ∞`
                : "AI ∞"
              : locale === "vi"
                ? `Còn ${sub.ai_quota_remaining ?? 0}/${sub.ai_quota_limit} lượt AI`
                : `${sub.ai_quota_remaining ?? 0}/${sub.ai_quota_limit} AI left`
            : "—"}
        </span>
        <span className="font-semibold text-primary">{t.shell.managePlan} →</span>
      </div>
    </Link>
  );

  const navContent = (
    <nav className="flex flex-1 flex-col gap-1 overflow-y-auto px-3 py-4">
      <p className="px-3 pb-1 text-[11px] font-semibold uppercase tracking-wider text-text-muted">
        {t.nav.groupCore}
      </p>
      {coreNavItems.map(renderLink)}
      <p className="mt-4 px-3 pb-1 text-[11px] font-semibold uppercase tracking-wider text-text-muted">
        {t.nav.groupGrowth}
      </p>
      {growthNavItems.map(renderLink)}
    </nav>
  );

  return (
    <div className="flex min-h-screen bg-background">
      <aside className="sticky top-0 hidden h-screen w-[288px] shrink-0 flex-col border-r border-border bg-surface lg:flex">
        <div className="flex h-16 shrink-0 items-center gap-2 border-b border-border px-5">
          <span className="flex h-8 w-8 items-center justify-center rounded-lg bg-primary text-white">
            <Sparkles className="h-4 w-4" />
          </span>
          <span className="text-base font-bold text-foreground">CareerOS AI</span>
        </div>
        {navContent}
        <div className="shrink-0 border-t border-border p-3">
          {tierCard}
          <Button
            variant="ghost"
            onClick={handleLogout}
            disabled={logoutMutation.isPending}
            className="w-full justify-start text-text-secondary hover:text-error"
          >
            <LogOut className="mr-2 h-4 w-4" />
            {t.shell.logout}
          </Button>
        </div>
      </aside>

      {mobileMenuOpen ? (
        <div className="fixed inset-0 z-50 flex lg:hidden">
          <div
            className="fixed inset-0 bg-secondary/50"
            onClick={() => setMobileMenuOpen(false)}
          />
          <aside className="relative z-10 flex w-[288px] flex-col bg-surface shadow-xl">
            <div className="flex h-16 shrink-0 items-center justify-between border-b border-border px-5">
              <span className="text-base font-bold text-foreground">CareerOS AI</span>
              <button
                type="button"
                onClick={() => setMobileMenuOpen(false)}
                className="flex h-9 w-9 items-center justify-center rounded-md text-text-secondary hover:bg-surface-muted"
                aria-label={t.shell.closeMenu}
              >
                <X className="h-5 w-5" />
              </button>
            </div>
            {navContent}
            <div className="space-y-3 border-t border-border p-3">
              {tierCard}
              <LanguageSwitcher className="w-full justify-center" />
              <Button
                variant="ghost"
                onClick={handleLogout}
                className="w-full justify-start text-text-secondary hover:text-error"
              >
                <LogOut className="mr-2 h-4 w-4" />
                {t.shell.logout}
              </Button>
            </div>
          </aside>
        </div>
      ) : null}

      <div className="flex min-w-0 flex-1 flex-col">
        <header className="sticky top-0 z-30 flex h-16 items-center justify-between gap-3 border-b border-border bg-surface/95 px-4 backdrop-blur lg:px-8">
          <div className="flex items-center gap-3">
            <button
              type="button"
              onClick={() => setMobileMenuOpen(true)}
              className="flex h-10 w-10 items-center justify-center rounded-md text-foreground hover:bg-surface-muted lg:hidden"
              aria-label={t.shell.openMenu}
            >
              <Menu className="h-5 w-5" />
            </button>
            <div className="text-sm font-medium text-text-secondary">
              {t.shell.workspace}
            </div>
          </div>
          <div className="flex items-center gap-2.5">
            <LanguageSwitcher />
            <Link
              href="/profile"
              className="flex items-center gap-2 rounded-full border border-border bg-surface py-1 pl-1 pr-3 text-xs font-medium text-foreground transition-colors hover:bg-surface-muted"
              title={t.shell.updateProfile}
            >
              <UserAvatar
                src={profileQuery.data?.avatar_url}
                name={profileQuery.data?.full_name}
                size="xs"
              />
              <span className="hidden max-w-[140px] truncate sm:inline">
                {profileQuery.data?.full_name ?? t.shell.updateProfile}
              </span>
            </Link>
          </div>
        </header>

        <main className="mx-auto w-full max-w-7xl flex-1 p-4 md:p-6 lg:p-8">
          {children}
        </main>
      </div>
    </div>
  );
}
