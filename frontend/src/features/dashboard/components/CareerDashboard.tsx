"use client";

import { useQuery } from "@tanstack/react-query";
import {
  AlertTriangle,
  ArrowRight,
  CheckCircle2,
  Circle,
  CircleDot,
  FileSearch,
  Globe,
  MailCheck,
  Sparkles,
  Upload,
} from "lucide-react";
import Link from "next/link";
import { useEffect } from "react";
import { QuotaBanner } from "@/components/shared/QuotaBanner";
import { UserAvatar } from "@/components/shared/UserAvatar";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Skeleton } from "@/components/ui/skeleton";
import { CareerContextBar } from "@/features/career-context/CareerContextBar";
import { useCareerContextQuery } from "@/features/career-context/hooks";
import { useLatestCareerQuery } from "@/features/career/hooks/use-career";
import { usePortfoliosQuery } from "@/features/portfolio/hooks/use-portfolio";
import { useUserProfileQuery } from "@/features/profile/hooks/use-profile";
import { getTaxonomyBreadcrumb } from "@/features/profile/taxonomy";
import { useResumesQuery } from "@/features/resume/hooks/use-resume";
import { useSubscriptionStatusQuery } from "@/features/subscription/hooks/use-subscription";
import { apiRequest } from "@/lib/api-client";
import { getDashboardDict, useI18n } from "@/lib/i18n";
import { DashboardActivityPanels } from "./DashboardActivityPanels";
import { DashboardKpiGrid } from "./DashboardKpiGrid";

export function CareerDashboard() {
  const { locale, isVi } = useI18n();
  const t = getDashboardDict(locale);

  useEffect(() => {
    document.title = isVi
      ? "Tổng quan Sự nghiệp | CareerOS AI"
      : "Career Dashboard | CareerOS AI";
  }, [isVi]);

  const profileQuery = useUserProfileQuery();
  const subQuery = useSubscriptionStatusQuery();
  const resumesQuery = useResumesQuery();
  const careerQuery = useLatestCareerQuery();
  const portfoliosQuery = usePortfoliosQuery();
  const careerContextQuery = useCareerContextQuery();
  const invitationsQuery = useQuery({
    queryKey: ["candidate", "invitations"],
    refetchInterval: 60_000,
    queryFn: async () => {
      const res = await apiRequest<
        Array<{
          id: string;
          company_name: string;
          position_title: string;
          salary_offer_text: string;
          status: string;
        }>
      >("/employer/candidate/invitations");
      return res.data;
    },
  });
  const pendingInvitations = (invitationsQuery.data ?? []).filter(
    (inv) => inv.status === "pending",
  );

  const profile = profileQuery.data;
  const sub = subQuery.data;
  const resumes = resumesQuery.data;
  const career = careerQuery.data;
  const portfolios = portfoliosQuery.data;
  const careerCtx = careerContextQuery.data;

  // Step 1 — Profile completeness (dynamic from backend profile)
  const completeness = Math.min(100, Math.max(0, profile?.completeness_score ?? 0));
  const hasL4Occupation = Boolean(careerCtx?.occupation_explicitly_set);
  const profileSubStatus =
    completeness >= 100
      ? hasL4Occupation
        ? isVi
          ? "Hồ sơ đầy đủ · Đã gắn Nghề L4"
          : "Complete · L4 occupation bound"
        : isVi
          ? "Hồ sơ 100% · Chưa gắn Nghề L4"
          : "Profile 100% · Bind L4 occupation"
      : isVi
        ? `Hoàn thiện ${completeness}% thông tin cốt lõi`
        : `${completeness}% core profile completed`;

  // Step 2 — Resume & ATS scoring (dynamic based on newest CV vs scored CVs)
  const latestResume = resumes?.[0] ?? null;
  const latestScoredResume =
    resumes?.find((item) => typeof item.latest_ats_score === "number") ?? null;
  const newestResumeIsScored = Boolean(
    latestResume && typeof latestResume.latest_ats_score === "number",
  );
  const resumeProgressPct = newestResumeIsScored
    ? 100
    : latestScoredResume
      ? 75
      : latestResume
        ? 50
        : 0;
  const resumeSubStatus = newestResumeIsScored
    ? isVi
      ? `CV mới nhất đạt ATS ${latestResume?.latest_ats_score}/100`
      : `Latest CV scored ATS ${latestResume?.latest_ats_score}/100`
    : latestScoredResume
      ? isVi
        ? `CV mới nhất chưa chấm · Gần nhất ${latestScoredResume.latest_ats_score}/100`
        : `Newest CV unscored · Last ${latestScoredResume.latest_ats_score}/100`
      : latestResume
        ? isVi
          ? "Đã có file CV · Chưa chấm ATS"
          : "CV uploaded · Not ATS-scored yet"
        : isVi
          ? "Chưa có CV nào"
          : "No CV uploaded yet";

  // Step 3 — Single Active 12-Month Roadmap & Real Milestone Execution Progress
  const activeRoadmap = career?.latest_roadmap ?? null;
  const activeSkillGap = career?.latest_skill_gap ?? null;
  const totalMilestones = activeRoadmap?.roadmap.length ?? 0;
  const completedMilestones =
    activeRoadmap?.roadmap.filter((m) => m.completed).length ?? 0;
  const isRoadmapOutOfSync = Boolean(careerCtx?.roadmap_out_of_sync);
  const careerProgressPct = !activeRoadmap
    ? 0
    : isRoadmapOutOfSync
      ? 50
      : Math.min(
          100,
          (activeSkillGap ? 20 : 10) +
            (totalMilestones > 0
              ? Math.round((completedMilestones / totalMilestones) * 80)
              : 0),
        );
  const careerSubStatus = !activeRoadmap
    ? isVi
      ? "Chưa khởi tạo lộ trình 12 tháng"
      : "No active 12-month roadmap yet"
    : isRoadmapOutOfSync
      ? isVi
        ? "Lệch mục tiêu mới — tạo lại để ghi đè"
        : "Out of sync — regenerate to overwrite"
      : isVi
        ? `${completedMilestones}/${totalMilestones} mốc hoàn thành${
            activeSkillGap ? ` · Sẵn sàng ${activeSkillGap.readiness_score}%` : ""
          }`
        : `${completedMilestones}/${totalMilestones} milestones done${
            activeSkillGap ? ` · ${activeSkillGap.readiness_score}% ready` : ""
          }`;

  // Step 4 — Published Portfolio & Career Sync
  const hasAnyPortfolio = Boolean(portfolios && portfolios.length > 0);
  const publishedPortfolios = (portfolios ?? []).filter((p) => p.is_published);
  const publishedPortfolio =
    publishedPortfolios.find((p) => (p.language ?? p.content.language) === locale) ??
    publishedPortfolios[0] ??
    null;
  const isPortfolioOutOfSync = Boolean(careerCtx?.portfolio_out_of_sync);
  const portfolioProgressPct = publishedPortfolio
    ? isPortfolioOutOfSync
      ? 75
      : 100
    : hasAnyPortfolio
      ? 50
      : 0;
  const portfolioSubStatus = publishedPortfolio
    ? isPortfolioOutOfSync
      ? isVi
        ? "Đã xuất bản · Cần đồng bộ chức danh mới"
        : "Published · Needs role sync"
      : isVi
        ? `Đã xuất bản (${(publishedPortfolio.language ?? "vi").toUpperCase()})`
        : `Published (${(publishedPortfolio.language ?? "en").toUpperCase()})`
    : hasAnyPortfolio
      ? isVi
        ? "Đang ở trạng thái bản nháp"
        : "Saved as draft"
      : isVi
        ? "Chưa tạo Portfolio công khai"
        : "Not created yet";

  const hasViPortfolio = publishedPortfolios.some(
    (p) => (p.language ?? p.content.language) === "vi",
  );
  const hasEnPortfolio = publishedPortfolios.some(
    (p) => (p.language ?? p.content.language) === "en",
  );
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

  // Logical 4-step dynamic progression: 1. Profile → 2. Resume → 3. Single Active Roadmap → 4. Portfolio
  const checklist = [
    {
      stepNum: 1,
      label: t.checklist.stepProfile,
      subStatus: profileSubStatus,
      href: "/profile",
      progressPct: completeness,
      done: completeness >= 100,
      hasWarning: false,
    },
    {
      stepNum: 2,
      label: t.checklist.stepResume,
      subStatus: resumeSubStatus,
      href: "/resume",
      progressPct: resumeProgressPct,
      done: resumeProgressPct >= 100,
      hasWarning: Boolean(latestResume && !newestResumeIsScored),
    },
    {
      stepNum: 3,
      label: t.checklist.stepCareer,
      subStatus: careerSubStatus,
      href: "/career",
      progressPct: careerProgressPct,
      done: careerProgressPct >= 100,
      hasWarning: isRoadmapOutOfSync,
    },
    {
      stepNum: 4,
      label: t.checklist.stepPortfolio,
      subStatus: portfolioSubStatus,
      href: "/portfolio",
      progressPct: portfolioProgressPct,
      done: portfolioProgressPct >= 100,
      hasWarning: isPortfolioOutOfSync,
    },
  ];

  const completedStepsCount = checklist.filter((c) => c.done).length;
  const overallChecklistPct = Math.round(
    checklist.reduce((sum, item) => sum + item.progressPct, 0) / checklist.length,
  );
  const nextRecommendedStep = checklist.find((c) => !c.done) ?? null;

  return (
    <div className="space-y-6">
      {/* 1. HEADER & PRIMARY CTA */}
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
        <Button className="shrink-0" asChild>
          <Link href="/resume">
            <Upload className="mr-2 h-4 w-4" />
            {t.analyzeNewCv}
          </Link>
        </Button>
      </div>

      {/* 2. UNIFIED CAREER CONTEXT BAR */}
      <CareerContextBar highlightDrift="all" />

      {/* 2B. LIVE INTERVIEW INVITATION ALERT (WHEN EMPLOYER INVITED CANDIDATE) */}
      {pendingInvitations.length > 0 ? (
        <Card className="border-primary/40 bg-primary/5 shadow-sm">
          <CardContent className="flex flex-col gap-3 p-4 sm:flex-row sm:items-center sm:justify-between">
            <div className="flex items-start gap-3">
              <span className="mt-0.5 flex h-9 w-9 shrink-0 items-center justify-center rounded-lg bg-primary text-white">
                <MailCheck className="h-5 w-5" />
              </span>
              <div className="min-w-0 space-y-0.5">
                <p className="text-sm font-bold text-foreground">
                  {isVi
                    ? `Bạn có ${pendingInvitations.length} lời mời phỏng vấn mới đang chờ phản hồi!`
                    : `You have ${pendingInvitations.length} pending interview invitation(s)!`}
                </p>
                <p className="text-xs text-text-secondary">
                  {pendingInvitations[0]?.company_name} ·{" "}
                  <strong>{pendingInvitations[0]?.position_title}</strong> (
                  {pendingInvitations[0]?.salary_offer_text})
                  {pendingInvitations.length > 1
                    ? isVi
                      ? ` và ${pendingInvitations.length - 1} lời mời khác`
                      : ` and ${pendingInvitations.length - 1} more`
                    : ""}
                </p>
              </div>
            </div>
            <Button size="sm" className="shrink-0" asChild>
              <Link href="/invitations">
                {isVi ? "Xem & Phản hồi ngay" : "Review & Respond"}
                <ArrowRight className="ml-1.5 h-4 w-4" />
              </Link>
            </Button>
          </CardContent>
        </Card>
      ) : null}

      {/* 3. QUOTA WARNING BANNER (ONLY WHEN LOW / EXHAUSTED) */}
      {sub ? (
        <QuotaBanner
          plan={sub.plan}
          remaining={sub.ai_quota_remaining}
          limit={sub.ai_quota_limit}
        />
      ) : null}

      {/* 4. 4 UNIFIED KPI CARDS */}
      <DashboardKpiGrid
        profile={profile}
        sub={sub}
        resumes={resumes}
        career={career}
        portfolios={portfolios}
        isLoading={isKpiLoading}
      />

      {/* 5. DYNAMIC 4-STEP QUICK-START & EXECUTION TRACKER */}
      <Card>
        <CardHeader className="space-y-3 pb-4">
          <div className="flex flex-wrap items-center justify-between gap-2">
            <div className="space-y-0.5">
              <div className="flex items-center gap-2">
                <Sparkles className="h-4 w-4 shrink-0 text-ai-accent" />
                <CardTitle className="text-base">{t.checklist.title}</CardTitle>
              </div>
              <p className="text-xs text-text-secondary">
                {nextRecommendedStep
                  ? isVi
                    ? `Gợi ý tiếp theo: Bước ${nextRecommendedStep.stepNum} — ${nextRecommendedStep.label}`
                    : `Next recommended: Step ${nextRecommendedStep.stepNum} — ${nextRecommendedStep.label}`
                  : isVi
                    ? "Toàn bộ 4 bước sự nghiệp đều đã hoàn tất và đồng bộ theo hồ sơ hiện tại."
                    : "All 4 career steps are complete and synced with your current profile."}
              </p>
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

        <CardContent className="grid gap-3 sm:grid-cols-2 xl:grid-cols-4">
          {checklist.map((step) => {
            const isComplete = step.progressPct >= 100;
            const isInProgress = step.progressPct > 0 && !isComplete;
            const isNext = nextRecommendedStep?.stepNum === step.stepNum;
            return (
              <Link
                key={step.href}
                href={step.href}
                className={`flex min-w-0 flex-col justify-between gap-2.5 rounded-xl border p-3.5 text-sm transition-colors hover:bg-surface-muted/70 ${
                  isNext
                    ? "border-primary/50 bg-primary-soft/30"
                    : "border-border bg-surface"
                }`}
              >
                <div className="space-y-2">
                  <div className="flex items-center justify-between gap-2">
                    <div className="flex items-center gap-1.5">
                      {isComplete ? (
                        <CheckCircle2 className="h-4 w-4 shrink-0 text-success" />
                      ) : step.hasWarning ? (
                        <AlertTriangle className="h-4 w-4 shrink-0 text-warning" />
                      ) : isInProgress ? (
                        <CircleDot className="h-4 w-4 shrink-0 text-primary" />
                      ) : (
                        <Circle className="h-4 w-4 shrink-0 text-text-muted" />
                      )}
                      <span className="font-mono text-[11px] font-semibold text-text-secondary">
                        {isVi ? `Bước ${step.stepNum}` : `Step ${step.stepNum}`}
                      </span>
                      {isNext ? (
                        <Badge variant="default" className="px-1.5 py-0 text-[10px]">
                          {isVi ? "Tiếp theo" : "Next"}
                        </Badge>
                      ) : null}
                    </div>
                    <span
                      className={`shrink-0 font-mono text-xs font-semibold ${
                        isComplete
                          ? "text-success"
                          : step.hasWarning
                            ? "text-warning"
                            : isInProgress
                              ? "text-primary"
                              : "text-text-muted"
                      }`}
                    >
                      {step.progressPct}%
                    </span>
                  </div>

                  <p
                    className={`text-xs font-semibold leading-snug ${
                      isComplete ? "text-text-secondary" : "text-foreground"
                    }`}
                  >
                    {step.label}
                  </p>
                  <p className="text-[11px] leading-snug text-text-secondary">
                    {step.subStatus}
                  </p>
                </div>

                <div className="space-y-1.5 pt-1">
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
                        isComplete
                          ? "bg-success"
                          : step.hasWarning
                            ? "bg-warning"
                            : isInProgress
                              ? "bg-primary"
                              : "bg-transparent"
                      }`}
                      style={{ width: `${step.progressPct}%` }}
                    />
                  </div>
                  <span className="inline-flex items-center gap-1 text-[11px] font-medium text-primary">
                    {isComplete
                      ? isVi
                        ? "Xem chi tiết"
                        : "View details"
                      : isVi
                        ? "Thực hiện ngay"
                        : "Continue"}
                    <ArrowRight className="h-3 w-3" />
                  </span>
                </div>
              </Link>
            );
          })}
        </CardContent>
      </Card>

      {/* 6. PRIMARY EXECUTION PANELS (ROADMAP ACTIONS LEFT + CV HISTORY RIGHT) */}
      <DashboardActivityPanels
        resumes={resumes}
        career={career}
        isResumesLoading={resumesQuery.isLoading}
        isCareerLoading={careerQuery.isLoading}
      />

      {/* 7. CONTEXTUAL BOTTOM CTA */}
      <Card className="border-primary/20 bg-primary-soft/50">
        <CardContent className="flex flex-col gap-3 p-5 sm:flex-row sm:items-center sm:justify-between">
          {!publishedPortfolio ? (
            <>
              <div className="flex items-center gap-3">
                <Globe className="h-5 w-5 shrink-0 text-primary" />
                <p className="text-sm text-foreground">{t.bottomCta.unpublishedText}</p>
              </div>
              <Button size="sm" className="shrink-0" asChild>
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
              <Button size="sm" className="shrink-0" asChild>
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
