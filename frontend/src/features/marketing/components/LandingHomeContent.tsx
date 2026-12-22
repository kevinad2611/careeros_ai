"use client";

import {
  ArrowRight,
  Building2,
  Compass,
  FileText,
  Globe,
  ShieldCheck,
  Sparkles,
  Upload,
} from "lucide-react";
import Link from "next/link";
import { useEffect } from "react";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { getMarketingDict, useI18n } from "@/lib/i18n";
import { HeroPreviewCard } from "./HeroPreviewCard";
import { LandingNavbar } from "./LandingNavbar";
import { PricingSection } from "./PricingSection";
import { TargetRolesTabs } from "./TargetRolesTabs";

const STEP_ICONS = [Upload, FileText, Compass, Globe] as const;

export function LandingHomeContent() {
  const { locale } = useI18n();
  const t = getMarketingDict(locale);

  useEffect(() => {
    document.title =
      locale === "vi"
        ? "CareerOS AI — Nền tảng AI Phát triển Sự nghiệp Đa ngành"
        : "CareerOS AI — Cross-Industry AI Career Platform";
  }, [locale]);

  return (
    <div className="min-h-screen w-full overflow-x-clip bg-background">
      <LandingNavbar />

      <main className="mx-auto max-w-7xl px-4 sm:px-6 lg:px-8">
        <section className="grid items-center gap-8 py-10 sm:py-14 lg:grid-cols-12 lg:gap-10 lg:py-20">
          <div className="min-w-0 space-y-5 sm:space-y-6 lg:col-span-7">
            <Badge
              variant="ai"
              className="max-w-full shrink gap-1.5 whitespace-normal break-words px-3 py-1 text-left leading-snug"
            >
              <Sparkles className="h-3.5 w-3.5 shrink-0" />
              <span>{t.hero.badge}</span>
            </Badge>
            <h1 className="text-3xl font-bold tracking-tight text-foreground sm:text-4xl lg:text-5xl">
              {t.hero.title}
            </h1>
            <p className="max-w-2xl text-base text-text-secondary">{t.hero.subtitle}</p>
            <div className="flex flex-wrap gap-3">
              <Button size="lg" asChild>
                <Link href="/register">
                  {t.hero.primaryCta}
                  <ArrowRight className="ml-2 h-4 w-4" />
                </Link>
              </Button>
              <Button variant="outline" size="lg" asChild>
                <a href="#pricing">{t.hero.secondaryCta}</a>
              </Button>
            </div>
            <p className="text-xs text-text-muted">{t.hero.footnote}</p>
          </div>

          <div className="min-w-0 lg:col-span-5">
            <HeroPreviewCard />
          </div>
        </section>

        <section id="features" className="border-t border-border py-14">
          <div className="grid gap-5 sm:grid-cols-2 lg:grid-cols-4">
            {t.steps.map((item, idx) => {
              const Icon = STEP_ICONS[idx] ?? Sparkles;
              return (
                <Card key={item.step}>
                  <CardHeader className="space-y-3">
                    <div className="flex items-center justify-between">
                      <span className="flex h-10 w-10 items-center justify-center rounded-lg bg-primary-soft text-primary">
                        <Icon className="h-5 w-5" />
                      </span>
                      <span className="font-mono text-xs font-semibold text-text-muted">
                        {locale === "vi" ? "BƯỚC" : "STEP"} {item.step}
                      </span>
                    </div>
                    <CardTitle className="text-base">{item.title}</CardTitle>
                  </CardHeader>
                  <CardContent>
                    <p className="text-sm text-text-secondary">{item.description}</p>
                  </CardContent>
                </Card>
              );
            })}
          </div>
        </section>

        <TargetRolesTabs />
        <PricingSection />

        <section className="border-t border-border py-14">
          <Card className="overflow-hidden border-primary/25 bg-gradient-to-br from-primary/5 via-surface to-surface">
            <CardContent className="flex flex-col items-start justify-between gap-6 p-5 sm:p-8 lg:flex-row lg:items-center">
              <div className="min-w-0 max-w-2xl space-y-2.5">
                <Badge
                  variant="ai"
                  className="max-w-full gap-1.5 whitespace-normal break-words text-left leading-snug"
                >
                  <Building2 className="h-3.5 w-3.5 shrink-0" />
                  <span>
                    {locale === "vi"
                      ? "CareerOS Business · Phân hệ Doanh nghiệp Độc lập"
                      : "CareerOS Business · Isolated Employer Portal"}
                  </span>
                </Badge>
                <h2 className="text-2xl font-bold tracking-tight text-foreground sm:text-3xl">
                  {locale === "vi"
                    ? "Bạn là Doanh nghiệp, Nhà máy hoặc Bộ phận Tuyển dụng?"
                    : "Hiring for your Company, Factory, or HR Team?"}
                </h2>
                <p className="text-sm text-text-secondary sm:text-base">
                  {locale === "vi"
                    ? "Đăng tin tuyển dụng theo ca kíp & phúc lợi BLLĐ 2019, lọc khớp ứng viên quanh KCN theo địa giới 2 cấp, phân quyền nhân sự HR 5 cấp bậc và cô lập dữ liệu hoàn toàn giữa các doanh nghiệp."
                    : "Post structured jobs, match verified local candidates by radius & skills, manage 5-tier HR RBAC permissions, with strict multi-tenant data isolation."}
                </p>
                <p className="flex items-center gap-1.5 text-xs text-text-muted">
                  <ShieldCheck className="h-3.5 w-3.5 text-success" />
                  <span>
                    {locale === "vi"
                      ? "Tài khoản Doanh nghiệp tách biệt hoàn toàn khỏi tài khoản Ứng viên · Bảo vệ PII 3 tầng."
                      : "Strictly isolated from Candidate accounts · 3-tier PDPL 2026 PII protection."}
                  </span>
                </p>
              </div>
              <div className="flex w-full shrink-0 flex-wrap gap-2.5 lg:w-auto">
                <Button size="lg" className="w-full sm:w-auto" asChild>
                  <Link href="/employer/register">
                    <Building2 className="mr-2 h-4 w-4 shrink-0" />
                    {locale === "vi" ? "Đăng ký Nhà tuyển dụng" : "Employer Sign Up"}
                  </Link>
                </Button>
                <Button variant="outline" size="lg" className="w-full sm:w-auto" asChild>
                  <Link href="/employer/login">
                    {locale === "vi" ? "Đăng nhập B2B" : "Employer Sign In"}
                  </Link>
                </Button>
              </div>
            </CardContent>
          </Card>
        </section>
      </main>

      <footer className="border-t border-border bg-surface py-8">
        <div className="mx-auto flex max-w-7xl flex-col items-center justify-between gap-4 px-4 text-xs text-text-secondary sm:flex-row sm:px-6 lg:px-8">
          <p>© {new Date().getFullYear()} {t.footer.copyright}</p>
          <div className="flex flex-wrap gap-5">
            <Link href="/employer/login" className="font-medium text-primary hover:underline">
              {locale === "vi" ? "Cổng Nhà tuyển dụng (B2B)" : "Employer Portal (B2B)"}
            </Link>
            <Link href="/login" className="hover:text-foreground">
              {t.footer.login}
            </Link>
            <Link href="/register" className="hover:text-foreground">
              {t.footer.register}
            </Link>
          </div>
        </div>
      </footer>
    </div>
  );
}
