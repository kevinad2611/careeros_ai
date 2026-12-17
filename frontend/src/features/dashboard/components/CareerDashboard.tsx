"use client";

import {
  CheckCircle2,
  Circle,
  CircleDot,
  FileSearch,
  Globe,
  Sparkles,
  Upload,
} from "lucide-react";
import Link from "next/link";
import { useEffect } from "react";
import { QuotaBanner } from "@/components/shared/QuotaBanner";
import { UserAvatar } from "@/components/shared/UserAvatar";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { CareerContextBar } from "@/features/career-context/CareerContextBar";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Skeleton } from "@/components/ui/skeleton";
import { useLatestCareerQuery } from "@/features/career/hooks/use-career";
import { usePortfoliosQuery } from "@/features/portfolio/hooks/use-portfolio";
import { useUserProfileQuery } from "@/features/profile/hooks/use-profile";
import { getTaxonomyBreadcrumb } from "@/features/profile/taxonomy";
import { useResumesQuery } from "@/features/resume/hooks/use-resume";
import { useSubscriptionStatusQuery } from "@/features/subscription/hooks/use-subscription";
import { getDashboardDict, useI18n } from "@/lib/i18n";
import { DashboardActivityPanels } from "./DashboardActivityPanels";
import { DashboardKpiGrid } from "./DashboardKpiGrid";

export function CareerDashboard() {
  const { locale } = useI18n();
  const t = getDashboardDict(locale);

  useEffect(() => {
    document.title =
      locale === "vi"
        ? "Tổng quan Sự nghiệp | CareerOS AI"
        : "Career Dashboard | CareerOS AI";
  }, [locale]);

  const profileQuery = useUserProfileQuery();
  const subQuery = useSubscriptionStatusQuery();
  const resumesQuery = useResumesQuery();
  const careerQuery = useLatestCareerQuery();
  const portfoliosQuery = usePortfoliosQuery();

  const profile = profileQuery.data;
  const sub = subQuery.data;
  const resumes = resumesQuery.data;
  const career = careerQuery.data;
  const portfolios = portfoliosQuery.data;

  const completeness = Math.min(100, Math.max(0, profile?.completeness_score ?? 0));
  const hasUploadedResume = Boolean(resumes && resumes.length > 0);
  const hasAnalyzedResume = Boolean(
    resumes?.some((item) => typeof item.latest_ats_score === "number"),
  );
  const resumeProgressPct = hasAnalyzedResume ? 100 : hasUploadedResume ? 50 : 0;

  const hasRoadmap = Boolean(career?.latest_roadmap);
  const hasSkillGap = Boolean(career?.latest_skill_gap);
  const careerProgressPct =
    hasRoadmap && hasSkillGap ? 100 : hasRoadmap || hasSkillGap ? 50 : 0;

  const hasAnyPortfolio = Boolean(portfolios && portfolios.length > 0);
  const publishedPortfolios = (portfolios ?? []).filter((p) => p.is_published);
  const publishedPortfolio =
    publishedPortfolios.find((p) => (p.language ?? p.content.language) === locale) ??
    publishedPortfolios[0] ??
    null;
  const portfolioProgressPct = publishedPortfolio ? 100 : hasAnyPortfolio ? 50 : 0;
  const hasViPortfolio = publishedPortfolios.some((p) => (p.language ?? p.content.language) === "vi");
  const hasEnPortfolio = publishedPortfolios.some((p) => (p.language ?? p.content.language) === "en");
  const missingPortfolioLang: "VI" | "EN" | null =
    publishedPortfolio && (!hasViPortfolio || !hasEnPortfolio)
      ? !hasEnPortfolio
        ? "EN"
        : "VI"
      : null;
  const taxonomyBreadcrumb = getTaxonomyBreadcrumb(
    profile?.industry_group_code,
    profile?.industry_sector_code,
    profile?.specialization_code,
    locale,
  );

  const isKpiLoading =
    profileQuery.isLoading ||
    subQuery.isLoading ||
    resumesQuery.isLoading ||
    careerQuery.isLoading ||
    portfoliosQuery.isLoading;

  const checklist = [
    {
      label: t.checklist.stepResume,
      href: "/resume",
      progressPct: resumeProgressPct,
      done: resumeProgressPct >= 100,
    },
    {
      label: t.checklist.stepProfile,
      href: "/profile",
      progressPct: completeness,
      done: completeness >= 100,
    },
    {
      label: t.checklist.stepCareer,
      href: "/career",
      progressPct: careerProgressPct,
      done: careerProgressPct >= 100,
    },
    {
      label: t.checklist.stepPortfolio,
      href: "/portfolio",
      progressPct: portfolioProgressPct,
      done: portfolioProgressPct >= 100,
    },
  ];
  const completedStepsCount = checklist.filter((c) => c.done).length;
  const overallChecklistPct = Math.round(
    checklist.reduce((sum, item) => sum + item.progressPct, 0) / checklist.length,
  );

  return (
    <div className="space-y-6">
      <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
        <div className="flex min-w-0 items-center gap-3.5">
          <Link href="/profile" className="shrink-0" title={profile?.full_name ?? "Profile"}>
            <UserAvatar
              src={profile?.avatar_url}
              name={profile?.full_name}
              size="lg"
              className="ring-2 ring-primary/15 transition-opacity hover:opacity-90"
            />
          </Link>
          <div className="min-w-0 flex-1">
            {profileQuery.isLoading ? (
              <Skeleton className="h-8 w-56" />
            ) : (
              <h1 className="text-2xl font-bold tracking-tight text-foreground lg:text-3xl">
                {t.greeting(profile?.full_name)}
              </h1>
            )}
            <p className="mt-1 text-sm text-text-secondary">{t.subtitle}</p>
            {taxonomyBreadcrumb ? (
              <Badge
                variant="outline"
                className="mt-1.5 max-w-full whitespace-normal break-words text-left text-[11px] leading-snug"
              >
                {taxonomyBreadcrumb}
              </Badge>
            ) : null}
          </div>
        </div>
        <Button asChild>
          <Link href="/resume">
            <Upload className="mr-2 h-4 w-4" />
            {t.analyzeNewCv}
          </Link>
        </Button>
      </div>

      <CareerContextBar highlightDrift="all" />

      {sub ? (
        <QuotaBanner
          plan={sub.plan}
          remaining={sub.ai_quota_remaining}
          limit={sub.ai_quota_limit}
        />
      ) : null}

      <DashboardKpiGrid
        profile={profile}
        sub={sub}
        resumes={resumes}
        career={career}
        portfolios={portfolios}
        isLoading={isKpiLoading}
      />

      <Card>
        <CardHeader className="space-y-3 pb-4">
          <div className="flex flex-wrap items-center justify-between gap-2">
            <div className="flex items-center gap-2">
              <Sparkles className="h-4 w-4 text-ai-accent" />
              <CardTitle className="text-base">{t.checklist.title}</CardTitle>
            </div>
            <div className="flex items-center gap-2.5">
              <span className="font-mono text-xs text-text-secondary">
                {t.checklist.completedCount(completedStepsCount, checklist.length)}
              </span>
              <Badge
                variant={
                  overallChecklistPct >= 100
                    ? "success"
                    : overallChecklistPct > 0
                      ? "default"
                      : "outline"
                }
                className="font-mono text-[11px]"
              >
                {overallChecklistPct}%
              </Badge>
            </div>
          </div>
          <div
            role="progressbar"
            aria-label={t.checklist.overallProgress(overallChecklistPct)}
            aria-valuenow={overallChecklistPct}
            aria-valuemin={0}
            aria-valuemax={100}
            className="h-2 w-full overflow-hidden rounded-full bg-surface-muted"
          >
            <div
              className={`h-full rounded-full transition-all duration-300 ${
                overallChecklistPct >= 100 ? "bg-success" : "bg-primary"
              }`}
              style={{ width: `${overallChecklistPct}%` }}
            />
          </div>
        </CardHeader>
        <CardContent className="grid gap-3 md:grid-cols-2">
          {checklist.map((step) => {
            const isComplete = step.progressPct >= 100;
            const isInProgress = step.progressPct > 0 && !isComplete;
            return (
              <Link
                key={step.href}
                href={step.href}
                className="flex min-w-0 flex-col gap-2.5 rounded-lg border border-border p-3 text-sm transition-colors hover:bg-surface-muted"
              >
                <div className="flex min-w-0 items-center justify-between gap-2">
                  <div className="flex min-w-0 items-center gap-2.5">
                    {isComplete ? (
                      <CheckCircle2 className="h-5 w-5 shrink-0 text-success" />
                    ) : isInProgress ? (
                      <CircleDot className="h-5 w-5 shrink-0 text-primary" />
                    ) : (
                      <Circle className="h-5 w-5 shrink-0 text-text-muted" />
                    )}
                    <span
                      className={
                        isComplete
                          ? "truncate text-text-secondary line-through"
                          : "truncate font-medium text-foreground"
                      }
                      title={step.label}
                    >
                      {step.label}
                    </span>
                  </div>
                  <span
                    className={`shrink-0 font-mono text-xs font-semibold ${
                      isComplete
                        ? "text-success"
                        : isInProgress
                          ? "text-primary"
                          : "text-text-muted"
                    }`}
                  >
                    {step.progressPct}%
                  </span>
                </div>
                <div
                  role="progressbar"
                  aria-label={`${step.label} (${step.progressPct}%)`}
                  aria-valuenow={step.progressPct}
                  aria-valuemin={0}
                  aria-valuemax={100}
                  className="h-1.5 w-full overflow-hidden rounded-full bg-surface-muted"
                >
                  <div
                    className={`h-full rounded-full transition-all duration-300 ${
                      isComplete ? "bg-success" : isInProgress ? "bg-primary" : "bg-transparent"
                    }`}
                    style={{ width: `${step.progressPct}%` }}
                  />
                </div>
              </Link>
            );
          })}
        </CardContent>
      </Card>

      <DashboardActivityPanels
        resumes={resumes}
        career={career}
        isResumesLoading={resumesQuery.isLoading}
        isCareerLoading={careerQuery.isLoading}
      />

      <Card className="border-primary/20 bg-primary-soft/50">
        <CardContent className="flex flex-col gap-3 p-5 sm:flex-row sm:items-center sm:justify-between">
          {!publishedPortfolio ? (
            <>
              <div className="flex items-center gap-3">
                <Globe className="h-5 w-5 shrink-0 text-primary" />
                <p className="text-sm text-foreground">{t.bottomCta.unpublishedText}</p>
              </div>
              <Button size="sm" asChild>
                <Link href="/portfolio">{t.bottomCta.openGenerator}</Link>
              </Button>
            </>
          ) : missingPortfolioLang && sub?.entitlements?.bilingual_portfolio ? (
            <>
              <div className="flex items-center gap-3">
                <Globe className="h-5 w-5 shrink-0 text-primary" />
                <p className="text-sm font-medium text-foreground">
                  {t.bottomCta.missingLangTitle(missingPortfolioLang)}
                </p>
              </div>
              <Button size="sm" asChild>
                <Link href="/portfolio">{t.bottomCta.missingLangCta(missingPortfolioLang)}</Link>
              </Button>
            </>
          ) : (
            <>
              <div className="flex items-start gap-3">
                <FileSearch className="mt-0.5 h-5 w-5 shrink-0 text-primary" />
                <div>
                  <p className="text-sm font-semibold text-foreground">{t.bottomCta.jdMatchTitle}</p>
                  <p className="text-xs text-text-secondary">{t.bottomCta.jdMatchSubtitle}</p>
                </div>
              </div>
              <Button size="sm" className="shrink-0" asChild>
                <Link href="/resume?tab=jd-match">{t.bottomCta.jdMatchCta}</Link>
              </Button>
            </>
          )}
        </CardContent>
      </Card>
    </div>
  );
}
