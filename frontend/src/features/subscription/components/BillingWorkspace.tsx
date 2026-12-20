"use client";

import { useQuery } from "@tanstack/react-query";
import {
  Activity,
  ArrowRight,
  Check,
  CheckCircle2,
  ChevronDown,
  ChevronUp,
  CreditCard,
  Crown,
  Gauge,
  Layers,
  ShieldCheck,
  Sparkles,
  Zap,
} from "lucide-react";
import { useSearchParams } from "next/navigation";
import { useCallback, useEffect, useState } from "react";
import { EmptyState } from "@/components/shared/EmptyState";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Skeleton } from "@/components/ui/skeleton";
import { apiRequest } from "@/lib/api-client";
import { getBillingDict, useI18n } from "@/lib/i18n";
import { cn } from "@/lib/utils";
import { useSubscriptionStatusQuery } from "../hooks/use-subscription";
import type { BillingTier, SubscriptionTier } from "../schemas";
import { TierComparisonMatrix } from "./TierComparisonMatrix";
import { type BillingOrder, VietcombankCheckoutCard } from "./VietcombankCheckoutCard";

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
  const ordersQuery = useQuery<BillingOrder[]>({
    queryKey: ["billing", "orders"],
    queryFn: async () => {
      const res = await apiRequest<BillingOrder[]>("/billing/orders", { method: "GET" });
      return res.data;
    },
  });

  const [selectedTier, setSelectedTier] = useState<BillingTier>(initialTier);
  const [orderProgress, setOrderProgress] = useState<{
    hasActivePending: boolean;
    isJustPaid: boolean;
  }>({ hasActivePending: false, isJustPaid: false });
  const [showComparison, setShowComparison] = useState(false);
  const [showQuotaDetails, setShowQuotaDetails] = useState(false);

  const handleOrderStateChange = useCallback(
    (state: { hasActivePending: boolean; isJustPaid: boolean }) => {
      setOrderProgress((prev) =>
        prev.hasActivePending === state.hasActivePending && prev.isJustPaid === state.isJustPaid
          ? prev
          : state,
      );
    },
    [],
  );

  const sub = statusQuery.data;
  const activeTier: SubscriptionTier =
    sub?.billing_tier ?? (sub?.plan === "premium" ? "monthly_premium" : "free");

  useEffect(() => {
    if (activeTier === "job_hunt_pass") {
      setSelectedTier("monthly_premium");
    } else if (activeTier === "monthly_premium") {
      setSelectedTier("professional");
    }
  }, [activeTier]);

  function scrollToSection(id: string) {
    if (typeof document === "undefined") return;
    const el = document.getElementById(id);
    el?.scrollIntoView({ behavior: "smooth", block: "start" });
  }

  function selectPlanAndProceed(tier: BillingTier) {
    setSelectedTier(tier);
    window.setTimeout(() => scrollToSection("billing-checkout"), 60);
  }

  if (statusQuery.isLoading) {
    return (
      <div className="space-y-4">
        <Skeleton className="h-24 w-full" />
        <Skeleton className="h-16 w-full" />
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

  const selectedDurationLabel =
    selectedTier === "job_hunt_pass"
      ? isVi
        ? "14 ngày"
        : "14 days"
      : isVi
        ? "30 ngày"
        : "30 days";

  const tierRank: Record<SubscriptionTier, number> = {
    free: 0,
    job_hunt_pass: 1,
    monthly_premium: 2,
    professional: 3,
  };
  const checkoutBlocked = isProfessional || tierRank[selectedTier] <= tierRank[activeTier];
  const usageHistory = sub?.recent_ai_usage ?? [];
  const billingOrders = ordersQuery.data ?? [];
  const legacyPayments = sub?.recent_payments ?? [];

  // Derive current 3-step state accurately
  const currentStep = orderProgress.isJustPaid
    ? 4
    : orderProgress.hasActivePending
      ? 3
      : !checkoutBlocked
        ? 2
        : 1;

  const steps = [
    {
      num: 1,
      title: isVi ? "Chọn gói dịch vụ" : "Select Plan",
      desc: isVi ? "So sánh quyền lợi & giá" : "Compare perks & pricing",
      targetId: "billing-step-1",
    },
    {
      num: 2,
      title: isVi ? "Xác nhận & Tạo đơn" : "Confirm & Create Order",
      desc: isVi ? "Kiểm tra số tiền & cổng" : "Verify amount & gateway",
      targetId: "billing-checkout",
    },
    {
      num: 3,
      title: isVi ? "Quét VietQR & Kích hoạt" : "Pay VietQR & Activate",
      desc: isVi ? "Tự động mở khóa tức thì" : "Instant webhook activation",
      targetId: "billing-checkout",
    },
  ];

  function orderStatusBadge(status: string) {
    if (status === "paid" || status === "succeeded") {
      return <Badge variant="success">{isVi ? "Đã thanh toán" : "Paid"}</Badge>;
    }
    if (status === "pending") {
      return <Badge variant="warning">{isVi ? "Chờ thanh toán" : "Pending"}</Badge>;
    }
    if (status === "expired") {
      return <Badge variant="outline">{isVi ? "Hết hạn" : "Expired"}</Badge>;
    }
    if (status === "cancelled") {
      return <Badge variant="outline">{isVi ? "Đã hủy" : "Cancelled"}</Badge>;
    }
    if (status === "refunded") {
      return <Badge variant="outline">{isVi ? "Đã hoàn tiền" : "Refunded"}</Badge>;
    }
    return <Badge variant="error">{isVi ? "Thất bại" : "Failed"}</Badge>;
  }

  function planBadgeLabel(planCode: string): string {
    if (planCode === "job_hunt_pass") return t.tierShortBadges.job_hunt_pass;
    if (planCode === "professional") return t.tierShortBadges.professional;
    if (planCode === "monthly_premium" || planCode === "premium") {
      return t.tierShortBadges.monthly_premium;
    }
    return planCode;
  }

  function gatewayLabel(code: string): string {
    if (code === "payos") return "payOS VietQR";
    if (code === "sepay") return "SePay VietQR";
    if (code === "vietcombank") return "Vietcombank";
    return code.toUpperCase();
  }

  return (
    <div className="space-y-6">
      {/* COMPACT CURRENT PLAN & AI QUOTA BAR */}
      <Card>
        <CardContent className="flex flex-col gap-4 p-5 sm:flex-row sm:items-center sm:justify-between">
          <div className="space-y-1.5">
            <div className="flex flex-wrap items-center gap-2">
              <h2 className="text-base font-bold text-foreground sm:text-lg">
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
            <p className="text-xs text-text-secondary sm:text-sm">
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

      {/* 3-STEP CHECKOUT PROGRESS STEPPER */}
      <nav
        aria-label={isVi ? "Tiến trình thanh toán 3 bước" : "3-step checkout progress"}
        className="grid gap-2.5 sm:grid-cols-3"
      >
        {steps.map((step) => {
          const isCompleted = currentStep > step.num;
          const isCurrent = currentStep === step.num;
          return (
            <button
              key={step.num}
              type="button"
              onClick={() => scrollToSection(step.targetId)}
              className={cn(
                "flex items-center gap-3 rounded-xl border p-3 text-left transition-colors",
                isCurrent
                  ? "border-primary bg-primary-soft/50 shadow-sm"
                  : isCompleted
                    ? "border-success/40 bg-success/5"
                    : "border-border bg-surface hover:bg-surface-muted/50",
              )}
            >
              <span
                className={cn(
                  "flex h-7 w-7 shrink-0 items-center justify-center rounded-full text-xs font-bold",
                  isCompleted
                    ? "bg-success text-white"
                    : isCurrent
                      ? "bg-primary text-white"
                      : "bg-surface-muted text-text-secondary",
                )}
              >
                {isCompleted ? <Check className="h-4 w-4" /> : step.num}
              </span>
              <div className="min-w-0">
                <p className="truncate text-xs font-semibold text-foreground">
                  {isVi ? `Bước ${step.num}: ${step.title}` : `Step ${step.num}: ${step.title}`}
                </p>
                <p className="truncate text-[11px] text-text-secondary">{step.desc}</p>
              </div>
            </button>
          );
        })}
      </nav>

      {/* STEP 1: CHOOSE PLAN (IMMEDIATELY ACCESSIBLE ABOVE THE FOLD) */}
      <section id="billing-step-1" className="scroll-mt-20 space-y-3">
        <div className="flex flex-wrap items-center justify-between gap-2">
          <div className="flex items-center gap-2">
            <span className="flex h-6 w-6 shrink-0 items-center justify-center rounded-full bg-primary text-xs font-bold text-white">
              1
            </span>
            <h3 className="text-base font-bold text-foreground">
              {isVi ? "Bước 1: Chọn gói dịch vụ phù hợp" : "Step 1: Choose Your Plan"}
            </h3>
          </div>
          <span className="text-xs text-text-secondary">
            {isVi
              ? "Chọn gói muốn nâng cấp để tiếp tục sang Bước 2"
              : "Pick an upgrade plan to continue to Step 2"}
          </span>
        </div>

        <div className="grid gap-4 md:grid-cols-2 xl:grid-cols-4">
          {/* Free */}
          <Card className={cn("flex flex-col justify-between", activeTier === "free" && "border-primary/40")}>
            <div>
              <CardHeader className="space-y-1.5 pb-3">
                <div className="flex flex-wrap items-center justify-between gap-1.5">
                  <CardTitle className="text-[15px] leading-snug">{t.freePlanTitle}</CardTitle>
                  {activeTier === "free" ? (
                    <Badge variant="default" className="shrink-0">
                      {t.activeBadge}
                    </Badge>
                  ) : null}
                </div>
                <p className="text-xs text-text-secondary">{t.freeSubtitle}</p>
                <p className="pt-1.5 font-mono text-2xl font-bold text-foreground">
                  0{" "}
                  <span className="whitespace-nowrap text-xs font-normal text-text-secondary">
                    {t.freePerMonth}
                  </span>
                </p>
              </CardHeader>
              <CardContent className="space-y-2 pb-4 text-xs text-text-secondary">
                {t.freePerks.map((perk) => (
                  <p key={perk} className="flex items-start gap-2">
                    <CheckCircle2 className="mt-0.5 h-3.5 w-3.5 shrink-0 text-success" />
                    <span>{perk}</span>
                  </p>
                ))}
              </CardContent>
            </div>
            <div className="px-6 pb-5">
              <Button type="button" size="sm" variant="outline" className="w-full" disabled>
                {activeTier === "free"
                  ? t.activeBadge
                  : isVi
                    ? "Đã bao gồm"
                    : "Included"}
              </Button>
            </div>
          </Card>

          {/* Job-Hunt Pass */}
          <Card
            className={cn(
              "flex flex-col justify-between transition-all",
              isJobHunt
                ? "border-warning ring-2 ring-warning/30"
                : selectedTier === "job_hunt_pass" && tierRank.job_hunt_pass > tierRank[activeTier]
                  ? "border-primary ring-2 ring-primary/25"
                  : "hover:border-primary/40",
            )}
          >
            <div>
              <CardHeader className="space-y-1.5 pb-3">
                <div className="flex flex-wrap items-center justify-between gap-1.5">
                  <CardTitle className="flex items-center gap-1.5 text-[15px] leading-snug">
                    <Zap className="h-4 w-4 shrink-0 text-warning" />
                    <span>{t.jobHuntTitle}</span>
                  </CardTitle>
                  <Badge
                    variant={
                      isJobHunt
                        ? "success"
                        : selectedTier === "job_hunt_pass"
                          ? "default"
                          : "warning"
                    }
                    className="shrink-0"
                  >
                    {isJobHunt
                      ? t.activeBadge
                      : selectedTier === "job_hunt_pass"
                        ? t.selectedBadge
                        : t.jobHuntBadge}
                  </Badge>
                </div>
                <p className="text-xs text-text-secondary">{t.jobHuntSubtitle}</p>
                <p className="pt-1.5 font-mono text-2xl font-bold text-foreground">
                  {isVi ? "49.000" : "49,000"}{" "}
                  <span className="whitespace-nowrap text-xs font-normal text-text-secondary">
                    {t.jobHuntDuration}
                  </span>
                </p>
              </CardHeader>
              <CardContent className="space-y-2 pb-4 text-xs text-foreground">
                {t.jobHuntPerks.map((perk) => (
                  <p key={perk} className="flex items-start gap-2">
                    <CheckCircle2 className="mt-0.5 h-3.5 w-3.5 shrink-0 text-success" />
                    <span>{perk}</span>
                  </p>
                ))}
              </CardContent>
            </div>
            <div className="px-6 pb-5">
              {tierRank.job_hunt_pass > tierRank[activeTier] ? (
                <Button
                  type="button"
                  size="sm"
                  variant={selectedTier === "job_hunt_pass" ? "default" : "outline"}
                  className="w-full"
                  onClick={() => selectPlanAndProceed("job_hunt_pass")}
                >
                  {selectedTier === "job_hunt_pass"
                    ? isVi
                      ? "Đang chọn · Bước 2"
                      : "Selected · Step 2"
                    : isVi
                      ? "Chọn gói này"
                      : "Select Plan"}
                  <ArrowRight className="ml-1.5 h-3.5 w-3.5" />
                </Button>
              ) : (
                <Button type="button" size="sm" variant="outline" className="w-full" disabled>
                  {isJobHunt ? t.activeBadge : isVi ? "Đã bao gồm" : "Included"}
                </Button>
              )}
            </div>
          </Card>

          {/* Monthly Premium */}
          <Card
            className={cn(
              "flex flex-col justify-between transition-all",
              isMonthlyPremium
                ? "border-ai-accent ring-2 ring-ai-accent/30"
                : selectedTier === "monthly_premium" &&
                    tierRank.monthly_premium > tierRank[activeTier]
                  ? "border-primary ring-2 ring-primary/25"
                  : "hover:border-primary/40",
            )}
          >
            <div>
              <CardHeader className="space-y-1.5 pb-3">
                <div className="flex flex-wrap items-center justify-between gap-1.5">
                  <CardTitle className="text-[15px] leading-snug">{t.premiumPlanTitle}</CardTitle>
                  <Badge variant={isMonthlyPremium ? "success" : "ai"} className="shrink-0 gap-1">
                    <Sparkles className="h-3 w-3" />
                    {isMonthlyPremium
                      ? t.activeBadge
                      : selectedTier === "monthly_premium"
                        ? t.selectedBadge
                        : t.recommendedBadge}
                  </Badge>
                </div>
                <p className="text-xs text-text-secondary">{t.premiumSubtitle}</p>
                <p className="pt-1.5 font-mono text-2xl font-bold text-primary">
                  {isVi ? "99.000" : "99,000"}{" "}
                  <span className="whitespace-nowrap text-xs font-normal text-text-secondary">
                    {t.perMonth}
                  </span>
                </p>
              </CardHeader>
              <CardContent className="space-y-2 pb-4 text-xs text-foreground">
                {t.premiumPerks.map((perk) => (
                  <p key={perk} className="flex items-start gap-2">
                    <CheckCircle2 className="mt-0.5 h-3.5 w-3.5 shrink-0 text-success" />
                    <span>{perk}</span>
                  </p>
                ))}
              </CardContent>
            </div>
            <div className="px-6 pb-5">
              {tierRank.monthly_premium > tierRank[activeTier] ? (
                <Button
                  type="button"
                  size="sm"
                  variant={selectedTier === "monthly_premium" ? "default" : "outline"}
                  className="w-full"
                  onClick={() => selectPlanAndProceed("monthly_premium")}
                >
                  {selectedTier === "monthly_premium"
                    ? isVi
                      ? "Đang chọn · Bước 2"
                      : "Selected · Step 2"
                    : isVi
                      ? "Chọn gói này"
                      : "Select Plan"}
                  <ArrowRight className="ml-1.5 h-3.5 w-3.5" />
                </Button>
              ) : (
                <Button type="button" size="sm" variant="outline" className="w-full" disabled>
                  {isMonthlyPremium ? t.activeBadge : isVi ? "Đã bao gồm" : "Included"}
                </Button>
              )}
            </div>
          </Card>

          {/* Professional */}
          <Card
            className={cn(
              "flex flex-col justify-between transition-all",
              isProfessional
                ? "border-ai-accent ring-2 ring-ai-accent/30"
                : selectedTier === "professional"
                  ? "border-primary ring-2 ring-primary/25"
                  : "hover:border-primary/40",
            )}
          >
            <div>
              <CardHeader className="space-y-1.5 pb-3">
                <div className="flex flex-wrap items-center justify-between gap-1.5">
                  <CardTitle className="flex items-center gap-1.5 text-[15px] leading-snug">
                    <Crown className="h-4 w-4 shrink-0 text-ai-accent" />
                    <span>{t.proPlanTitle}</span>
                  </CardTitle>
                  <Badge variant={isProfessional ? "success" : "ai"} className="shrink-0">
                    {isProfessional
                      ? t.activeBadge
                      : selectedTier === "professional"
                        ? t.selectedBadge
                        : "Executive"}
                  </Badge>
                </div>
                <p className="text-xs text-text-secondary">{t.proSubtitle}</p>
                <p className="pt-1.5 font-mono text-2xl font-bold text-ai-accent">
                  {isVi ? "299.000" : "299,000"}{" "}
                  <span className="whitespace-nowrap text-xs font-normal text-text-secondary">
                    {t.perMonth}
                  </span>
                </p>
              </CardHeader>
              <CardContent className="space-y-2 pb-4 text-xs text-foreground">
                {t.proPerks.map((perk) => (
                  <p key={perk} className="flex items-start gap-2">
                    <CheckCircle2 className="mt-0.5 h-3.5 w-3.5 shrink-0 text-success" />
                    <span>{perk}</span>
                  </p>
                ))}
              </CardContent>
            </div>
            <div className="px-6 pb-5">
              {!isProfessional ? (
                <Button
                  type="button"
                  size="sm"
                  variant={selectedTier === "professional" ? "default" : "outline"}
                  className="w-full"
                  onClick={() => selectPlanAndProceed("professional")}
                >
                  {selectedTier === "professional"
                    ? isVi
                      ? "Đang chọn · Bước 2"
                      : "Selected · Step 2"
                    : isVi
                      ? "Chọn gói này"
                      : "Select Plan"}
                  <ArrowRight className="ml-1.5 h-3.5 w-3.5" />
                </Button>
              ) : (
                <Button type="button" size="sm" variant="outline" className="w-full" disabled>
                  {t.activeBadge}
                </Button>
              )}
            </div>
          </Card>
        </div>
      </section>

      {/* STEP 2 & STEP 3: SECURE CHECKOUT FLOW */}
      <VietcombankCheckoutCard
        selectedTier={selectedTier}
        selectedTierLabel={t.tierNames[selectedTier]}
        selectedPriceLabel={selectedPriceLabel}
        selectedDurationLabel={selectedDurationLabel}
        checkoutBlocked={checkoutBlocked}
        isProfessional={isProfessional}
        upgradeHint={isJobHunt ? t.upgradeFromJobHuntHint : null}
        onOrderStateChange={handleOrderStateChange}
      />

      {/* COLLAPSIBLE COMPARISON MATRIX (KEEP CHECKOUT FUNNEL FOCUSED) */}
      <Card>
        <CardHeader className="p-4">
          <button
            type="button"
            onClick={() => setShowComparison((prev) => !prev)}
            className="flex w-full items-center justify-between gap-2 text-left"
          >
            <div className="flex items-center gap-2">
              <Layers className="h-4 w-4 shrink-0 text-primary" />
              <span className="text-sm font-semibold text-foreground">
                {isVi
                  ? "So sánh chi tiết 13 quyền lợi giữa 4 gói"
                  : "Compare All 13 Features Across 4 Plans"}
              </span>
            </div>
            <span className="flex items-center gap-1 text-xs text-primary">
              {showComparison ? (isVi ? "Thu gọn" : "Hide") : isVi ? "Xem bảng so sánh" : "Expand"}
              {showComparison ? (
                <ChevronUp className="h-4 w-4" />
              ) : (
                <ChevronDown className="h-4 w-4" />
              )}
            </span>
          </button>
        </CardHeader>
        {showComparison ? (
          <CardContent className="border-t border-border p-4">
            <TierComparisonMatrix activeTier={activeTier} />
          </CardContent>
        ) : null}
      </Card>

      {/* COLLAPSIBLE AI QUOTA POLICY & USAGE LOG */}
      <Card>
        <CardHeader className="p-4">
          <button
            type="button"
            onClick={() => setShowQuotaDetails((prev) => !prev)}
            className="flex w-full flex-wrap items-center justify-between gap-2 text-left"
          >
            <div className="flex flex-wrap items-center gap-2">
              <Gauge className="h-4 w-4 shrink-0 text-primary" />
              <span className="text-sm font-semibold text-foreground">{t.quotaPolicy.title}</span>
              <Badge variant="outline" className="font-mono text-[11px]">
                {used}{" "}
                {isVi ? "lượt thực tế" : used === 1 ? "billable run" : "billable runs"}
              </Badge>
            </div>
            <span className="flex items-center gap-1 text-xs text-primary">
              {showQuotaDetails ? (isVi ? "Thu gọn" : "Hide") : isVi ? "Xem chi tiết" : "Details"}
              {showQuotaDetails ? (
                <ChevronUp className="h-4 w-4" />
              ) : (
                <ChevronDown className="h-4 w-4" />
              )}
            </span>
          </button>
        </CardHeader>
        {showQuotaDetails ? (
          <CardContent className="space-y-4 border-t border-border p-4">
            <p className="text-xs text-text-secondary">{t.quotaPolicy.subtitle}</p>
            <div className="grid gap-2.5 sm:grid-cols-2">
              {t.quotaPolicy.items.map((item) => (
                <div
                  key={item.label}
                  className="flex items-center justify-between gap-2 rounded-lg border border-border bg-surface-muted/40 px-3 py-2 text-xs"
                >
                  <span className="text-foreground">{item.label}</span>
                  <Badge variant="outline" className="shrink-0 font-mono text-[11px]">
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
        ) : null}
      </Card>

      {/* UNIFIED TRANSACTION & ORDER HISTORY */}
      <Card>
        <CardHeader className="pb-3">
          <div className="flex flex-wrap items-center justify-between gap-2">
            <CardTitle className="text-base">
              {isVi ? "Lịch sử đơn hàng & giao dịch" : "Order & Payment History"}
            </CardTitle>
            <Badge variant="outline" className="font-mono text-[11px]">
              {billingOrders.length + legacyPayments.length}{" "}
              {isVi ? "giao dịch" : "records"}
            </Badge>
          </div>
        </CardHeader>
        <CardContent>
          {billingOrders.length === 0 && legacyPayments.length === 0 ? (
            <EmptyState
              icon={CreditCard}
              title={t.noPayments}
              description={t.pageSubtitle}
              ctaLabel={t.result.backDashboard}
              ctaHref="/dashboard"
            />
          ) : (
            <div className="space-y-2.5">
              {billingOrders.map((order) => (
                <div
                  key={order.id}
                  className="flex flex-wrap items-center justify-between gap-3 rounded-lg border border-border p-3.5 text-sm"
                >
                  <div className="min-w-0 space-y-0.5">
                    <div className="flex flex-wrap items-center gap-2">
                      <span className="font-mono text-xs font-bold text-foreground">
                        {order.order_code}
                      </span>
                      <Badge variant="outline" className="text-[11px]">
                        {planBadgeLabel(order.plan_code)}
                      </Badge>
                      <Badge variant="default" className="text-[10px]">
                        {gatewayLabel(order.gateway_code)}
                      </Badge>
                    </div>
                    <p className="font-mono text-xs text-text-secondary">
                      {new Date(order.created_at).toLocaleString(dateLocale)} · Ref:{" "}
                      {order.payment_reference}
                    </p>
                  </div>
                  <div className="flex items-center gap-3">
                    <span className="font-mono text-sm font-semibold text-foreground">
                      {order.amount_vnd.toLocaleString(dateLocale)}{" "}
                      {isVi ? "VNĐ" : order.currency}
                    </span>
                    {orderStatusBadge(order.status)}
                  </div>
                </div>
              ))}

              {legacyPayments.map((payment) => (
                <div
                  key={payment.payment_id}
                  className="flex flex-wrap items-center justify-between gap-3 rounded-lg border border-border/70 bg-surface-muted/30 p-3.5 text-sm"
                >
                  <div className="min-w-0 space-y-0.5">
                    <div className="flex flex-wrap items-center gap-2">
                      <span className="text-xs font-semibold uppercase text-foreground">
                        {payment.gateway}
                      </span>
                      <Badge variant="outline" className="text-[11px]">
                        {planBadgeLabel(payment.billing_tier)}
                      </Badge>
                      <Badge variant="outline" className="text-[10px] text-text-muted">
                        {isVi ? "Lịch sử cũ" : "Legacy"}
                      </Badge>
                    </div>
                    <p className="font-mono text-xs text-text-secondary">
                      {new Date(payment.created_at).toLocaleString(dateLocale)}
                    </p>
                  </div>
                  <div className="flex items-center gap-3">
                    <span className="font-mono text-sm font-semibold text-foreground">
                      {payment.amount.toLocaleString(dateLocale)}{" "}
                      {isVi && payment.currency === "VND" ? "VNĐ" : payment.currency}
                    </span>
                    {orderStatusBadge(payment.status)}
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
