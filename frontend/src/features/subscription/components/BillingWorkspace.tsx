"use client";

import {
  Activity,
  CheckCircle2,
  CreditCard,
  Crown,
  Gauge,
  ShieldCheck,
  Sparkles,
  Zap,
} from "lucide-react";
import { useSearchParams } from "next/navigation";
import { useEffect, useState } from "react";
import { EmptyState } from "@/components/shared/EmptyState";
import { Badge } from "@/components/ui/badge";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Skeleton } from "@/components/ui/skeleton";
import { getBillingDict, useI18n } from "@/lib/i18n";
import { cn } from "@/lib/utils";
import { useSubscriptionStatusQuery } from "../hooks/use-subscription";
import type { BillingTier, SubscriptionTier } from "../schemas";
import { TierComparisonMatrix } from "./TierComparisonMatrix";
import { VietcombankCheckoutCard } from "./VietcombankCheckoutCard";

export function BillingWorkspace() {
  const { locale, isVi } = useI18n();
  const t = getBillingDict(locale);
  const dateLocale = isVi ? "vi-VN" : "en-US";

  const searchParams = useSearchParams();
  const rawTierParam = searchParams.get("tier");
  const initialTier: BillingTier =
    rawTierParam === "job_hunt_pass"
      ? "job_hunt_pass"
      : rawTierParam === "professional"
        ? "professional"
        : "monthly_premium";

  const statusQuery = useSubscriptionStatusQuery();
  const [selectedTier, setSelectedTier] = useState<BillingTier>(initialTier);

  const sub = statusQuery.data;
  const activeTier: SubscriptionTier = sub?.billing_tier ?? (sub?.plan === "premium" ? "monthly_premium" : "free");

  useEffect(() => {
    if (activeTier === "job_hunt_pass") {
      setSelectedTier("monthly_premium");
    } else if (activeTier === "monthly_premium") {
      setSelectedTier("professional");
    }
  }, [activeTier]);

  if (statusQuery.isLoading) {
    return (
      <div className="space-y-4">
        <Skeleton className="h-28 w-full" />
        <Skeleton className="h-72 w-full" />
      </div>
    );
  }

  const isPaid = activeTier !== "free";
  const isProfessional = activeTier === "professional";
  const isMonthlyPremium = activeTier === "monthly_premium";
  const isJobHunt = activeTier === "job_hunt_pass";
  const isUnlimited = isPaid || (sub != null && sub.ai_quota_limit === null);
  const isDevBypass = !isPaid && isUnlimited;
  const used = sub?.ai_quota_used ?? 0;
  const limit = sub?.ai_quota_limit ?? 5;
  const bonusCredits = sub?.bonus_ai_credits ?? 0;
  const quotaPct = isUnlimited ? 100 : Math.min(100, Math.round((used / limit) * 100));
  const selectedPriceLabel =
    selectedTier === "job_hunt_pass"
      ? isVi
        ? "49.000 VNĐ"
        : "49,000 VND"
      : selectedTier === "professional"
        ? isVi
          ? "299.000 VNĐ"
          : "299,000 VND"
        : isVi
          ? "99.000 VNĐ"
          : "99,000 VND";
  const tierRank: Record<SubscriptionTier, number> = {
    free: 0,
    job_hunt_pass: 1,
    monthly_premium: 2,
    professional: 3,
  };
  const checkoutBlocked = isProfessional || tierRank[selectedTier] <= tierRank[activeTier];
  const usageHistory = sub?.recent_ai_usage ?? [];

  return (
    <div className="space-y-6">
      <Card>
        <CardContent className="flex flex-col gap-4 p-6 sm:flex-row sm:items-center sm:justify-between">
          <div className="space-y-1.5">
            <div className="flex flex-wrap items-center gap-2">
              <h2 className="text-lg font-bold text-foreground">
                {t.tierNames[activeTier]}
              </h2>
              <Badge
                variant={
                  isProfessional || isMonthlyPremium
                    ? "ai"
                    : isJobHunt
                      ? "warning"
                      : "default"
                }
              >
                {t.tierShortBadges[activeTier]}
              </Badge>
              {isPaid && typeof sub?.days_remaining === "number" ? (
                <Badge variant="outline" className="font-mono">
                  {t.daysLeft(sub.days_remaining)}
                </Badge>
              ) : null}
              <Badge variant={isDevBypass ? "warning" : "success"} className="gap-1">
                <ShieldCheck className="h-3 w-3" />
                {isDevBypass ? t.quotaPolicy.devBypassBadge : t.quotaPolicy.enforcedBadge}
              </Badge>
              {bonusCredits > 0 ? (
                <Badge variant="ai" className="font-mono">
                  +{bonusCredits} {isVi ? "lượt Referral" : "Referral credits"}
                </Badge>
              ) : null}
            </div>
            <p className="text-sm text-text-secondary">
              {isPaid && sub?.expires_at
                ? `${t.expiresAt}: ${new Date(sub.expires_at).toLocaleDateString(dateLocale)} · ${t.paidUsageLabel(used)}`
                : isUnlimited
                  ? `${t.unlimited} (${isVi ? "Chế độ Dev" : "Dev Mode"} · ${used})`
                  : `${t.quotaUsedLabel(used, limit)} (${sub?.billing_cycle_month ?? ""})`}
            </p>
          </div>
          <div className="w-full max-w-xs space-y-1.5">
            <div className="flex justify-between font-mono text-xs">
              <span>{isVi ? "Lượt dùng AI" : "AI Quota"}</span>
              <span>
                {isUnlimited
                  ? `${t.unlimited} (${used})`
                  : `${sub?.ai_quota_remaining ?? 0}/${limit} ${isVi ? "còn lại" : "left"}`}
              </span>
            </div>
            <div className="h-2 w-full overflow-hidden rounded-full bg-surface-muted">
              <div
                className={cn(
                  "h-full rounded-full transition-all",
                  isUnlimited ? "bg-ai-accent" : quotaPct >= 100 ? "bg-error" : "bg-primary",
                )}
                style={{ width: `${quotaPct}%` }}
              />
            </div>
          </div>
        </CardContent>
      </Card>

      <Card>
        <CardHeader className="pb-2">
          <CardTitle className="flex items-center gap-2 text-sm">
            <Gauge className="h-4 w-4 text-primary" />
            {t.quotaPolicy.title}
          </CardTitle>
          <p className="text-xs text-text-secondary">{t.quotaPolicy.subtitle}</p>
        </CardHeader>
        <CardContent className="space-y-4">
          <div className="grid gap-2.5 sm:grid-cols-2">
            {t.quotaPolicy.items.map((item) => (
              <div
                key={item.label}
                className="flex items-center justify-between gap-2 rounded-lg border border-border bg-surface-muted/40 px-3 py-2 text-xs"
              >
                <span className="text-foreground">{item.label}</span>
                <Badge variant="outline" className="font-mono text-[11px]">
                  {item.cost}
                </Badge>
              </div>
            ))}
          </div>

          <div className="rounded-lg border border-border bg-surface p-3.5">
            <div className="mb-2.5 flex items-center justify-between gap-2">
              <p className="flex items-center gap-1.5 text-xs font-semibold text-foreground">
                <Activity className="h-3.5 w-3.5 text-primary" />
                {t.quotaPolicy.usageLogTitle} ({sub?.billing_cycle_month ?? ""})
              </p>
              <Badge variant="outline" className="font-mono text-[11px]">
                {used}{" "}
                {isVi ? "lượt thực tế" : used === 1 ? "billable run" : "billable runs"}
              </Badge>
            </div>
            {usageHistory.length === 0 ? (
              <p className="text-xs text-text-secondary">{t.quotaPolicy.usageLogEmpty}</p>
            ) : (
              <div className="max-h-52 divide-y divide-border overflow-y-auto">
                {usageHistory.map((item) => (
                  <div
                    key={item.id}
                    className="flex flex-wrap items-center justify-between gap-2 py-2 text-xs"
                  >
                    <div className="min-w-0">
                      <p className="font-medium text-foreground">
                        {t.quotaPolicy.featureNames[item.feature] ?? item.feature}
                      </p>
                      <p className="font-mono text-[11px] text-text-muted">
                        {new Date(item.created_at).toLocaleString(dateLocale)} · {item.model} ·{" "}
                        {(item.latency_ms / 1000).toFixed(1)}s
                      </p>
                    </div>
                    <Badge variant="default" className="font-mono text-[11px]">
                      {t.quotaPolicy.usageCreditBadge}
                    </Badge>
                  </div>
                ))}
              </div>
            )}
          </div>
        </CardContent>
      </Card>

      <div className="grid gap-4 md:grid-cols-2 xl:grid-cols-4">
        <Card className={cn(activeTier === "free" && "border-primary/40")}>
          <CardHeader className="space-y-1">
            <div className="flex items-center justify-between gap-2">
              <CardTitle className="text-base">{t.freePlanTitle}</CardTitle>
              {activeTier === "free" ? <Badge variant="default">{t.activeBadge}</Badge> : null}
            </div>
            <p className="text-xs text-text-secondary">{t.freeSubtitle}</p>
            <p className="pt-2 font-mono text-2xl font-bold text-foreground">
              0 <span className="text-xs font-normal text-text-secondary">{t.freePerMonth}</span>
            </p>
          </CardHeader>
          <CardContent className="space-y-2 text-xs text-text-secondary">
            {t.freePerks.map((perk) => (
              <p key={perk} className="flex items-start gap-2">
                <CheckCircle2 className="mt-0.5 h-4 w-4 shrink-0 text-success" />
                <span>{perk}</span>
              </p>
            ))}
          </CardContent>
        </Card>

        <Card
          onClick={() => {
            if (tierRank.job_hunt_pass > tierRank[activeTier]) {
              setSelectedTier("job_hunt_pass");
            }
          }}
          className={cn(
            "transition-all",
            tierRank.job_hunt_pass > tierRank[activeTier] && "cursor-pointer",
            isJobHunt
              ? "border-warning ring-2 ring-warning/30"
              : selectedTier === "job_hunt_pass" && tierRank.job_hunt_pass > tierRank[activeTier]
                ? "border-primary ring-2 ring-primary/25"
                : "hover:border-primary/40",
          )}
        >
          <CardHeader className="space-y-1">
            <div className="flex items-center justify-between gap-2">
              <CardTitle className="flex items-center gap-1.5 text-base">
                <Zap className="h-4 w-4 text-warning" />
                {t.jobHuntTitle}
              </CardTitle>
              <Badge
                variant={
                  isJobHunt
                    ? "success"
                    : selectedTier === "job_hunt_pass"
                      ? "default"
                      : "warning"
                }
              >
                {isJobHunt
                  ? t.activeBadge
                  : selectedTier === "job_hunt_pass"
                    ? t.selectedBadge
                    : t.jobHuntBadge}
              </Badge>
            </div>
            <p className="text-xs text-text-secondary">{t.jobHuntSubtitle}</p>
            <p className="pt-2 font-mono text-2xl font-bold text-foreground">
              {isVi ? "49.000" : "49,000"}{" "}
              <span className="text-xs font-normal text-text-secondary">{t.jobHuntDuration}</span>
            </p>
          </CardHeader>
          <CardContent className="space-y-2 text-xs text-foreground">
            {t.jobHuntPerks.map((perk) => (
              <p key={perk} className="flex items-start gap-2">
                <CheckCircle2 className="mt-0.5 h-4 w-4 shrink-0 text-success" />
                <span>{perk}</span>
              </p>
            ))}
          </CardContent>
        </Card>

        <Card
          onClick={() => {
            if (tierRank.monthly_premium > tierRank[activeTier]) {
              setSelectedTier("monthly_premium");
            }
          }}
          className={cn(
            "transition-all",
            tierRank.monthly_premium > tierRank[activeTier] && "cursor-pointer",
            isMonthlyPremium
              ? "border-ai-accent ring-2 ring-ai-accent/30"
              : selectedTier === "monthly_premium" &&
                  tierRank.monthly_premium > tierRank[activeTier]
                ? "border-primary ring-2 ring-primary/25"
                : "hover:border-primary/40",
          )}
        >
          <CardHeader className="space-y-1">
            <div className="flex items-center justify-between gap-2">
              <CardTitle className="text-base">{t.premiumPlanTitle}</CardTitle>
              <Badge variant={isMonthlyPremium ? "success" : "ai"} className="gap-1">
                <Sparkles className="h-3 w-3" />
                {isMonthlyPremium
                  ? t.activeBadge
                  : selectedTier === "monthly_premium"
                    ? t.selectedBadge
                    : t.recommendedBadge}
              </Badge>
            </div>
            <p className="text-xs text-text-secondary">{t.premiumSubtitle}</p>
            <p className="pt-2 font-mono text-2xl font-bold text-primary">
              {isVi ? "99.000" : "99,000"}{" "}
              <span className="text-xs font-normal text-text-secondary">{t.perMonth}</span>
            </p>
          </CardHeader>
          <CardContent className="space-y-2 text-xs text-foreground">
            {t.premiumPerks.map((perk) => (
              <p key={perk} className="flex items-start gap-2">
                <CheckCircle2 className="mt-0.5 h-4 w-4 shrink-0 text-success" />
                <span>{perk}</span>
              </p>
            ))}
          </CardContent>
        </Card>

        <Card
          onClick={() => {
            if (!isProfessional) setSelectedTier("professional");
          }}
          className={cn(
            "transition-all",
            !isProfessional && "cursor-pointer",
            isProfessional
              ? "border-ai-accent ring-2 ring-ai-accent/30"
              : selectedTier === "professional"
                ? "border-primary ring-2 ring-primary/25"
                : "hover:border-primary/40",
          )}
        >
          <CardHeader className="space-y-1">
            <div className="flex items-center justify-between gap-2">
              <CardTitle className="flex items-center gap-1.5 text-base">
                <Crown className="h-4 w-4 text-ai-accent" />
                {t.proPlanTitle}
              </CardTitle>
              <Badge variant={isProfessional ? "success" : "ai"}>
                {isProfessional
                  ? t.activeBadge
                  : selectedTier === "professional"
                    ? t.selectedBadge
                    : "Executive"}
              </Badge>
            </div>
            <p className="text-xs text-text-secondary">{t.proSubtitle}</p>
            <p className="pt-2 font-mono text-2xl font-bold text-ai-accent">
              {isVi ? "299.000" : "299,000"}{" "}
              <span className="text-xs font-normal text-text-secondary">{t.perMonth}</span>
            </p>
          </CardHeader>
          <CardContent className="space-y-2 text-xs text-foreground">
            {t.proPerks.map((perk) => (
              <p key={perk} className="flex items-start gap-2">
                <CheckCircle2 className="mt-0.5 h-4 w-4 shrink-0 text-success" />
                <span>{perk}</span>
              </p>
            ))}
          </CardContent>
        </Card>
      </div>

      <TierComparisonMatrix activeTier={activeTier} />

      <VietcombankCheckoutCard
        selectedTier={selectedTier}
        selectedTierLabel={t.tierNames[selectedTier]}
        selectedPriceLabel={selectedPriceLabel}
        checkoutBlocked={checkoutBlocked}
        isProfessional={isProfessional}
        upgradeHint={isJobHunt ? t.upgradeFromJobHuntHint : null}
      />

      <Card>
        <CardHeader>
          <CardTitle className="text-base">{t.historyTitle}</CardTitle>
        </CardHeader>
        <CardContent>
          {!sub || sub.recent_payments.length === 0 ? (
            <EmptyState
              icon={CreditCard}
              title={t.noPayments}
              description={t.pageSubtitle}
              ctaLabel={t.result.backDashboard}
              ctaHref="/dashboard"
            />
          ) : (
            <div className="space-y-2.5">
              {sub.recent_payments.map((payment) => (
                <div
                  key={payment.payment_id}
                  className="flex flex-wrap items-center justify-between gap-3 rounded-lg border border-border p-4 text-sm"
                >
                  <div>
                    <div className="flex items-center gap-2">
                      <p className="font-semibold uppercase text-foreground">{payment.gateway}</p>
                      <Badge variant="outline" className="text-[11px]">
                        {payment.billing_tier === "job_hunt_pass"
                          ? t.tierShortBadges.job_hunt_pass
                          : payment.billing_tier === "professional"
                            ? t.tierShortBadges.professional
                            : t.tierShortBadges.monthly_premium}
                      </Badge>
                    </div>
                    <p className="font-mono text-xs text-text-secondary">
                      {new Date(payment.created_at).toLocaleString(dateLocale)}
                    </p>
                  </div>
                  <div className="flex items-center gap-3">
                    <span className="font-mono font-semibold text-foreground">
                      {payment.amount.toLocaleString(dateLocale)}{" "}
                      {isVi && payment.currency === "VND" ? "VNĐ" : payment.currency}
                    </span>
                    <Badge
                      variant={
                        payment.status === "succeeded"
                          ? "success"
                          : payment.status === "failed"
                            ? "error"
                            : "warning"
                      }
                    >
                      {payment.status === "succeeded"
                        ? t.statusLabels.succeeded
                        : payment.status === "failed"
                          ? t.statusLabels.failed
                          : t.statusLabels.pending}
                    </Badge>
                  </div>
                </div>
              ))}
            </div>
          )}
        </CardContent>
      </Card>
    </div>
  );
}
