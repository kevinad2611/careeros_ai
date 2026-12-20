"use client";

import { Check, Copy, ExternalLink, Eye, Globe, Info, QrCode } from "lucide-react";
import Link from "next/link";
import { useState } from "react";
import { toast } from "sonner";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader } from "@/components/ui/card";
import { Skeleton } from "@/components/ui/skeleton";
import type { CareerState } from "@/features/career/schemas";
import { QrCodeDialog } from "@/features/portfolio/components/QrCodeDialog";
import type { PortfolioItem } from "@/features/portfolio/schemas";
import type { ProfileResponse } from "@/features/profile/schemas";
import type { ResumeListItem } from "@/features/resume/schemas";
import type { SubscriptionStatus } from "@/features/subscription/schemas";
import { getDashboardDict, useI18n } from "@/lib/i18n";

interface DashboardKpiGridProps {
  profile: ProfileResponse | undefined;
  sub: SubscriptionStatus | undefined;
  resumes: ResumeListItem[] | undefined;
  career: CareerState | undefined;
  portfolios: PortfolioItem[] | undefined;
  isLoading: boolean;
}

function getQuotaBarClass(isPremium: boolean, remaining: number): string {
  if (isPremium) return "bg-ai-accent";
  if (remaining <= 0) return "bg-error";
  return remaining <= 1 ? "bg-warning" : "bg-primary";
}

export function DashboardKpiGrid({
  profile,
  sub,
  resumes,
  career,
  portfolios,
  isLoading,
}: DashboardKpiGridProps) {
  const { locale } = useI18n();
  const kpi = getDashboardDict(locale).kpi;
  const [copied, setCopied] = useState(false);
  const [qrOpen, setQrOpen] = useState(false);

  const analyzedResume = resumes?.find((item) => typeof item.latest_ats_score === "number");
  const latestResume = resumes?.[0];

  const activeTier = sub?.billing_tier ?? (sub?.plan === "premium" ? "monthly_premium" : "free");
  const isPaid = activeTier !== "free";
  const isMonthlyPremium = activeTier === "monthly_premium" || activeTier === "professional";
  const isJobHunt = activeTier === "job_hunt_pass";
  const isUnlimited = isPaid || (sub != null && sub.ai_quota_limit === null);
  const quotaLimit = sub?.ai_quota_limit ?? 5;
  const quotaUsed = sub?.ai_quota_used ?? 0;
  const quotaRemaining = sub?.ai_quota_remaining ?? Math.max(0, quotaLimit - quotaUsed);
  const quotaUsedPct = isUnlimited
    ? 100
    : quotaLimit > 0
      ? Math.min(100, Math.round((quotaUsed / quotaLimit) * 100))
      : 0;
  const quotaBarClass = getQuotaBarClass(isUnlimited, quotaRemaining);
  const hasPortfolioAnalytics = Boolean(sub?.entitlements?.portfolio_analytics);
  const tierBadgeLabel =
    activeTier === "professional"
      ? "Professional"
      : activeTier === "monthly_premium"
        ? locale === "vi"
          ? "Premium Tháng"
          : "Monthly Premium"
        : isJobHunt
          ? locale === "vi"
            ? "Săn việc 14 ngày"
            : "14-Day Pass"
          : isUnlimited
            ? kpi.devUnlimited
            : kpi.freePlan;

  const scoreTone =
    analyzedResume && typeof analyzedResume.latest_ats_score === "number"
      ? analyzedResume.latest_ats_score >= 75
        ? "text-success"
        : analyzedResume.latest_ats_score >= 50
          ? "text-warning"
          : "text-error"
      : "text-foreground";

  const roadmap = career?.latest_roadmap ?? null;
  const totalActions = roadmap?.roadmap.length ?? 12;
  const completedActions = roadmap?.roadmap.filter((m) => m.completed).length ?? 0;
  const roadmapLabel = roadmap
    ? `${roadmap.current_role} → ${roadmap.target_role}`
    : profile?.current_role && profile?.target_role
      ? `${profile.current_role} → ${profile.target_role}`
      : kpi.noRoadmap;

  const publishedPortfolios = (portfolios ?? []).filter((p) => p.is_published);
  const publishedPortfolio =
    publishedPortfolios.find((p) => (p.language ?? p.content.language) === locale) ??
    publishedPortfolios[0] ??
    portfolios?.[0] ??
    null;
  const cleanPortfolioSlug = publishedPortfolio?.slug.trim() ?? "";
  const cleanPortfolioPath = cleanPortfolioSlug ? `/p/${cleanPortfolioSlug}` : "";
  const publishedLangs = Array.from(
    new Set(publishedPortfolios.map((p) => (p.language ?? p.content.language ?? "vi").toUpperCase())),
  );

  async function handleCopyPortfolioLink() {
    if (!publishedPortfolio || !cleanPortfolioSlug) return;
    const targetUrl =
      publishedPortfolio.portfolio_url.replace(/\/p\/\s+/, "/p/").trim() ||
      `${window.location.origin}${cleanPortfolioPath}`;
    await navigator.clipboard.writeText(targetUrl);
    setCopied(true);
    toast.success(kpi.copiedToast);
    window.setTimeout(() => setCopied(false), 2000);
  }

  return (
    <>
      <section className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
        <Card>
          <CardHeader className="pb-2">
            <p className="text-xs font-medium text-text-secondary">{kpi.latestAts}</p>
          </CardHeader>
          <CardContent className="space-y-1">
            {isLoading ? (
              <Skeleton className="h-9 w-24" />
            ) : analyzedResume && typeof analyzedResume.latest_ats_score === "number" ? (
              <>
                <p className={`font-mono text-3xl font-bold ${scoreTone}`}>
                  {analyzedResume.latest_ats_score}
                  <span className="text-lg font-medium text-text-secondary">/100</span>
                </p>
                <p className="truncate text-xs text-text-secondary" title={analyzedResume.file_name}>
                  {analyzedResume.file_name}
                </p>
                <Link href="/resume" className="inline-block text-xs font-medium text-primary hover:underline">
                  {kpi.viewAnalysis}
                </Link>
              </>
            ) : (
              <>
                <p className="font-mono text-3xl font-bold text-foreground">--/100</p>
                <Link href="/resume" className="text-xs font-medium text-primary hover:underline">
                  {latestResume ? kpi.analyzeFile(latestResume.file_name) : kpi.uploadToScore}
                </Link>
              </>
            )}
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="pb-2">
            <p className="text-xs font-medium text-text-secondary">{kpi.aiQuota}</p>
          </CardHeader>
          <CardContent className="space-y-2">
            {isLoading ? (
              <Skeleton className="h-9 w-28" />
            ) : (
              <>
                <div className="flex items-center justify-between gap-2">
                  <p className="font-mono text-3xl font-bold text-foreground">
                    {isUnlimited ? "∞" : `${quotaUsed}/${quotaLimit}`}
                  </p>
                  <Badge
                    variant={
                      isMonthlyPremium
                        ? "ai"
                        : isJobHunt
                          ? "warning"
                          : isUnlimited
                            ? "success"
                            : quotaRemaining <= 0
                              ? "error"
                              : "default"
                    }
                  >
                    {tierBadgeLabel}
                  </Badge>
                </div>
                <div className="h-1.5 w-full rounded-full bg-surface-muted">
                  <div
                    className={`h-full rounded-full transition-all ${quotaBarClass}`}
                    style={{ width: `${quotaUsedPct}%` }}
                  />
                </div>
                <p className="text-xs text-text-secondary">
                  {isUnlimited
                    ? `${kpi.unlimitedQuota} (${quotaUsed})${
                        isPaid && typeof sub?.days_remaining === "number"
                          ? locale === "vi"
                            ? ` · Còn ${sub.days_remaining} ngày`
                            : ` · ${sub.days_remaining}d left`
                          : ""
                      }`
                    : quotaRemaining <= 0
                      ? kpi.exhaustedQuota
                      : kpi.quotaSummary(quotaUsed, quotaRemaining)}
                </p>
              </>
            )}
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="pb-2">
            <p className="text-xs font-medium text-text-secondary">{kpi.careerRoadmap}</p>
          </CardHeader>
          <CardContent className="space-y-1">
            {isLoading ? (
              <Skeleton className="h-9 w-24" />
            ) : (
              <>
                <div className="flex flex-wrap items-center justify-between gap-2">
                  <div className="flex items-baseline gap-1.5">
                    <p className="font-mono text-3xl font-bold text-foreground">
                      {completedActions}/{totalActions}
                    </p>
                    <span className="text-[11px] text-text-muted">{kpi.milestonesChecked}</span>
                  </div>
                  {career?.latest_skill_gap ? (
                    <span
                      className="group relative inline-flex cursor-help items-center"
                      title={kpi.readinessTooltip(
                        completedActions,
                        totalActions,
                        career.latest_skill_gap.readiness_score,
                      )}
                    >
                      <Badge variant="ai" className="gap-1">
                        {kpi.readiness(career.latest_skill_gap.readiness_score)}
                        <Info className="h-3 w-3 opacity-80" />
                      </Badge>
                      <span
                        role="tooltip"
                        className="pointer-events-none absolute right-0 top-full z-20 mt-1.5 hidden w-64 rounded-lg border border-border bg-secondary p-2.5 text-[11px] font-normal leading-relaxed text-white shadow-lg group-hover:block"
                      >
                        {kpi.readinessTooltip(
                          completedActions,
                          totalActions,
                          career.latest_skill_gap.readiness_score,
                        )}
                      </span>
                    </span>
                  ) : roadmap ? (
                    <Badge variant="success">{kpi.initialized}</Badge>
                  ) : null}
                </div>
                <div className="h-1.5 w-full overflow-hidden rounded-full bg-surface-muted">
                  <div
                    className="h-full rounded-full bg-ai-accent transition-all"
                    style={{
                      width: `${totalActions > 0 ? Math.round((completedActions / totalActions) * 100) : 0}%`,
                    }}
                  />
                </div>
                {career?.latest_skill_gap ? (
                  <p className="text-[11px] leading-snug text-text-muted">{kpi.readinessHint}</p>
                ) : null}
                <p className="line-clamp-2 text-xs leading-snug text-text-secondary" title={roadmapLabel}>
                  {roadmapLabel}
                </p>
                <Link href="/career" className="inline-block text-xs font-medium text-primary hover:underline">
                  {roadmap ? kpi.continueRoadmap : kpi.createRoadmap}
                </Link>
              </>
            )}
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="pb-2">
            <p className="text-xs font-medium text-text-secondary">{kpi.portfolioStatus}</p>
          </CardHeader>
          <CardContent className="space-y-2.5">
            {isLoading ? (
              <Skeleton className="h-9 w-28" />
            ) : publishedPortfolio ? (
              <>
                <div className="flex flex-wrap items-center gap-1.5">
                  <Badge variant={publishedPortfolio.is_published ? "success" : "warning"}>
                    {publishedPortfolio.is_published ? kpi.published : kpi.draft}
                  </Badge>
                  {publishedLangs.map((code) => (
                    <Badge key={code} variant="outline" className="font-mono text-[10px]">
                      {code}
                    </Badge>
                  ))}
                </div>
                <div className="space-y-2">
                  <Link
                    href={cleanPortfolioPath}
                    target="_blank"
                    rel="noopener noreferrer"
                    className="inline-flex max-w-full items-center gap-1 truncate font-mono text-xs font-medium text-primary hover:underline"
                  >
                    <span className="truncate">{cleanPortfolioPath}</span>
                    <ExternalLink className="h-3 w-3 shrink-0" />
                  </Link>

                  {hasPortfolioAnalytics ? (
                    <div className="flex flex-wrap items-center gap-2 text-[11px] text-text-secondary">
                      <span className="inline-flex items-center gap-1 font-mono">
                        <Eye className="h-3 w-3 text-primary" />
                        {publishedPortfolio.view_count ?? 0}
                      </span>
                      <span className="inline-flex items-center gap-1 font-mono">
                        <QrCode className="h-3 w-3 text-ai-accent" />
                        {publishedPortfolio.qr_scan_count ?? 0} QR
                      </span>
                      {publishedPortfolio.custom_domain ? (
                        <span className="inline-flex items-center gap-1 truncate font-mono text-primary">
                          <Globe className="h-3 w-3 shrink-0" />
                          {publishedPortfolio.custom_domain}
                        </span>
                      ) : null}
                    </div>
                  ) : null}

                  <div className="flex flex-wrap items-center gap-1.5">
                    <Button
                      type="button"
                      size="sm"
                      variant="outline"
                      className="h-7 px-2.5 text-[11px]"
                      onClick={() => void handleCopyPortfolioLink()}
                    >
                      {copied ? (
                        <Check className="mr-1 h-3 w-3 text-success" />
                      ) : (
                        <Copy className="mr-1 h-3 w-3" />
                      )}
                      {copied ? kpi.copiedLink : kpi.copyLink}
                    </Button>
                    {publishedPortfolio.qr_url ? (
                      <Button
                        type="button"
                        size="sm"
                        variant="outline"
                        className="h-7 px-2.5 text-[11px]"
                        onClick={() => setQrOpen(true)}
                      >
                        <QrCode className="mr-1 h-3 w-3" />
                        {kpi.quickQr}
                      </Button>
                    ) : null}
                  </div>

                  <Link href="/portfolio" className="block text-xs text-text-secondary hover:text-foreground">
                    {kpi.managePortfolio}
                  </Link>
                </div>
              </>
            ) : (
              <>
                <Badge variant="outline">{kpi.unpublished}</Badge>
                <div>
                  <Link href="/portfolio" className="text-xs font-medium text-primary hover:underline">
                    {kpi.createPortfolio}
                  </Link>
                </div>
              </>
            )}
          </CardContent>
        </Card>
      </section>

      {publishedPortfolio?.qr_url ? (
        <QrCodeDialog
          open={qrOpen}
          onClose={() => setQrOpen(false)}
          qrUrl={publishedPortfolio.qr_url}
          portfolioUrl={publishedPortfolio.portfolio_url}
          slug={publishedPortfolio.slug}
        />
      ) : null}
    </>
  );
}
