"use client";

import {
  Activity,
  ArrowLeft,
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
  Layers,
  Lock,
  ShieldCheck,
  Sliders,
  Users,
} from "lucide-react";
import Link from "next/link";
import { usePathname } from "next/navigation";
import type { ReactNode } from "react";
import { LanguageSwitcher } from "@/components/shared/LanguageSwitcher";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent } from "@/components/ui/card";
import { Skeleton } from "@/components/ui/skeleton";
import { getAdminDict, useI18n } from "@/lib/i18n";
import { cn } from "@/lib/utils";
import { useAdminPermissionsQuery } from "../hooks";

interface AdminShellProps {
  children: ReactNode;
}

export function AdminShell({ children }: AdminShellProps) {
  const pathname = usePathname();
  const { locale } = useI18n();
  const t = getAdminDict(locale);
  const permsQuery = useAdminPermissionsQuery();

  if (permsQuery.isLoading) {
    return (
      <div className="mx-auto max-w-6xl space-y-4 p-6">
        <Skeleton className="h-14 w-full" />
        <Skeleton className="h-72 w-full" />
      </div>
    );
  }

  if (permsQuery.isError || !permsQuery.data) {
    return (
      <div className="flex min-h-screen items-center justify-center bg-background p-6">
        <Card className="w-full max-w-md border-error/30">
          <CardContent className="space-y-4 p-6 text-center">
            <div className="mx-auto flex h-12 w-12 items-center justify-center rounded-full bg-error/10 text-error">
              <Lock className="h-6 w-6" />
            </div>
            <h1 className="text-lg font-bold text-foreground">{t.forbidden.title}</h1>
            <p className="text-sm text-text-secondary">{t.forbidden.desc}</p>
            <Button asChild className="w-full">
              <Link href="/dashboard">
                <ArrowLeft className="mr-2 h-4 w-4" />
                {t.forbidden.cta}
              </Link>
            </Button>
          </CardContent>
        </Card>
      </div>
    );
  }

  const permSet = new Set(permsQuery.data.permissions);
  const navItems = [
    {
      href: "/admin",
      label: t.nav.dashboard,
      icon: Activity,
      required: "admin.dashboard:read",
    },
    {
      href: "/admin/plans",
      label: t.nav.plans,
      icon: Layers,
      required: "plans:read",
    },
    {
      href: "/admin/reconciliations",
      label: t.nav.reconciliations,
      icon: Building2,
      required: "payments:read",
    },
    {
      href: "/admin/payment-gateways",
      label: locale === "vi" ? "Cổng Thanh toán" : "Payment Gateways",
      icon: CreditCard,
      required: "payments:read",
    },
    {
      href: "/admin/revenue",
      label: locale === "vi" ? "Phân tích Doanh thu" : "Revenue Analytics",
      icon: DollarSign,
      required: "payments:read",
    },
    {
      href: "/admin/ai-ops",
      label: locale === "vi" ? "Vận hành AI (FinOps)" : "AI Operations (FinOps)",
      icon: Cpu,
      required: "ai_governance:read",
    },
    {
      href: "/admin/taxonomy",
      label: t.nav.taxonomy,
      icon: FolderTree,
      required: "master_data:read",
    },
    {
      href: "/admin/occupations",
      label: locale === "vi" ? "Nghề nghiệp L4 & Cấp bậc" : "Occupations L4 & Levels",
      icon: Briefcase,
      required: "master_data:read",
    },
    {
      href: "/admin/career-paths",
      label: locale === "vi" ? "Đồ thị Lộ trình & Pháp lý" : "Career Paths & Licensing",
      icon: GitBranch,
      required: "master_data:read",
    },
    {
      href: "/admin/career-reviews",
      label: locale === "vi" ? "Thẩm định & Xuất bản" : "Review & Publication",
      icon: CheckSquare,
      required: "master_data:read",
    },
    {
      href: "/admin/flags",
      label: t.nav.flags,
      icon: Flag,
      required: "feature_flags:read",
    },
    {
      href: "/admin/configs",
      label: t.nav.configs,
      icon: Sliders,
      required: "configs:read",
    },
    {
      href: "/admin/backups",
      label: locale === "vi" ? "Sao lưu & Khôi phục DB" : "DB Backup & Restore",
      icon: Database,
      required: "configs:read",
    },
    {
      href: "/admin/users",
      label: t.nav.users,
      icon: Users,
      required: "users:read",
    },
    {
      href: "/admin/audit",
      label: t.nav.audit,
      icon: FileSearch,
      required: "audit_logs:read",
    },
  ].filter((item) => permSet.has(item.required));

  return (
    <div className="min-h-screen bg-background">
      <header className="sticky top-0 z-30 border-b border-border bg-surface/95 backdrop-blur">
        <div className="mx-auto flex h-16 max-w-7xl items-center justify-between gap-3 px-4 sm:px-6">
          <div className="flex items-center gap-2.5">
            <span className="flex h-8 w-8 items-center justify-center rounded-lg bg-primary text-white">
              <ShieldCheck className="h-4 w-4" />
            </span>
            <span className="text-sm font-bold text-foreground">{t.brandTitle}</span>
            <Badge variant="ai" className="text-[11px]">
              {t.brandBadge}
            </Badge>
          </div>
          <div className="flex items-center gap-2">
            <div className="hidden flex-wrap gap-1 sm:flex">
              {permsQuery.data.roles.map((r) => (
                <Badge key={r} variant="outline" className="font-mono text-[10px]">
                  {r}
                </Badge>
              ))}
            </div>
            <LanguageSwitcher />
            <Button size="sm" variant="outline" asChild>
              <Link href="/dashboard">
                <ArrowLeft className="mr-1.5 h-3.5 w-3.5" />
                {t.backToApp}
              </Link>
            </Button>
          </div>
        </div>
      </header>

      <div className="mx-auto grid max-w-7xl gap-6 px-4 py-6 sm:px-6 lg:grid-cols-12">
        <aside className="lg:col-span-3">
          <nav aria-label={t.brandTitle} className="flex flex-col gap-1.5">
            {navItems.map((item) => {
              const Icon = item.icon;
              const active = pathname === item.href;
              return (
                <Link
                  key={item.href}
                  href={item.href}
                  className={cn(
                    "flex items-center gap-2.5 rounded-xl border px-3.5 py-2.5 text-sm font-medium transition-colors",
                    active
                      ? "border-primary bg-primary-soft/80 text-primary"
                      : "border-transparent text-text-secondary hover:border-border hover:bg-surface hover:text-foreground",
                  )}
                >
                  <Icon className="h-4 w-4 shrink-0" />
                  <span className="truncate">{item.label}</span>
                </Link>
              );
            })}
          </nav>
        </aside>

        <main className="min-w-0 lg:col-span-9">{children}</main>
      </div>
    </div>
  );
}
