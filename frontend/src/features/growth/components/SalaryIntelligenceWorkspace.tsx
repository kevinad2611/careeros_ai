"use client";

import { Crown, DollarSign, Loader2, Sparkles, TrendingUp } from "lucide-react";
import { useEffect, useState, type FormEvent } from "react";
import { OutputLanguageSelector } from "@/components/shared/OutputLanguageSelector";
import { QuotaBanner } from "@/components/shared/QuotaBanner";
import { TierFeatureGateCard } from "@/components/shared/TierFeatureGateCard";
import {
  UpgradePaywallModal,
  type RequiredUpgradeTier,
} from "@/components/shared/UpgradePaywallModal";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { useCareerContextQuery } from "@/features/career-context/hooks";
import { useUserProfileQuery } from "@/features/profile/hooks/use-profile";
import { useSubscriptionStatusQuery } from "@/features/subscription/hooks/use-subscription";
import { ApiClientError } from "@/lib/api-client";
import { useI18n, type Locale } from "@/lib/i18n";
import { useAnalyzeSalaryMutation, useSalaryReportsQuery } from "../hooks";
import type { SeniorityLevel } from "../schemas";

function formatMillionsVnd(amount: number, isVi: boolean): string {
  const m = amount / 1_000_000;
  return isVi ? `${m.toFixed(1)} triệu` : `${m.toFixed(1)}M VND`;
}

export function SalaryIntelligenceWorkspace() {
  const { locale, isVi } = useI18n();
  const profileQuery = useUserProfileQuery();
  const careerCtxQuery = useCareerContextQuery();
  const subQuery = useSubscriptionStatusQuery();
  const reportsQuery = useSalaryReportsQuery();
  const analyzeMutation = useAnalyzeSalaryMutation();

  const [roleTitle, setRoleTitle] = useState("");
  const [seniority, setSeniority] = useState<SeniorityLevel>("mid");
  const [location, setLocation] = useState("Ho Chi Minh City, Vietnam");
  const [outputLanguage, setOutputLanguage] = useState<Locale>(locale);
  const [selectedId, setSelectedId] = useState<string | null>(null);
  const [paywallOpen, setPaywallOpen] = useState(false);
  const [paywallReason, setPaywallReason] = useState<string | undefined>(undefined);
  const [paywallTier, setPaywallTier] = useState<RequiredUpgradeTier>("monthly_premium");

  const canSalary = subQuery.data?.entitlements?.salary_intelligence ?? false;
  const canExecSalary = subQuery.data?.entitlements?.executive_salary_forecast ?? false;
  const isExecSeniority = seniority === "manager" || seniority === "director";

  useEffect(() => {
    setOutputLanguage(locale);
  }, [locale]);

  useEffect(() => {
    if (!roleTitle && profileQuery.data?.target_role) {
      setRoleTitle(profileQuery.data.target_role);
    }
  }, [profileQuery.data, roleTitle]);

  useEffect(() => {
    const ctx = careerCtxQuery.data;
    if (!ctx) return;
    if (ctx.normalized_market_region) {
      setLocation(ctx.normalized_market_region);
    }
    const lvl = ctx.job_level_code;
    if (
      lvl === "junior" ||
      lvl === "mid" ||
      lvl === "senior" ||
      lvl === "manager" ||
      lvl === "director"
    ) {
      setSeniority(lvl);
    }
  }, [careerCtxQuery.data]);

  const activeReport =
    reportsQuery.data?.find((r) => r.report_id === selectedId) ??
    analyzeMutation.data ??
    reportsQuery.data?.[0] ??
    null;

  async function handleAnalyze(e: FormEvent<HTMLFormElement>) {
    e.preventDefault();
    if (!roleTitle.trim()) return;
    if (!canSalary) {
      setPaywallTier("monthly_premium");
      setPaywallReason(
        isVi
          ? "Trí tuệ Lương & Skill ROI yêu cầu Gói Premium Tháng (99.000 VNĐ/30 ngày) hoặc Professional (299.000 VNĐ/30 ngày)."
          : "Salary Intelligence & Skill ROI require Monthly Premium (99k) or Professional (299k).",
      );
      setPaywallOpen(true);
      return;
    }
    if (isExecSeniority && !canExecSalary) {
      setPaywallTier("professional");
      setPaywallReason(
        isVi
          ? "Khung lương cấp Manager / Director & Dự báo Thăng tiến chuyên sâu thuộc Gói Professional (299.000 VNĐ/30 ngày)."
          : "Manager / Director benchmarks and Promotion Forecasts require the Professional plan (299k VND/30d).",
      );
      setPaywallOpen(true);
      return;
    }
    try {
      const created = await analyzeMutation.mutateAsync({
        role_title: roleTitle.trim(),
        seniority_level: seniority,
        location: location.trim() || "Ho Chi Minh City, Vietnam",
        language: outputLanguage,
      });
      setSelectedId(created.report_id);
    } catch (error) {
      if (error instanceof ApiClientError && error.status === 402) {
        setPaywallTier(
          error.code === "FEATURE_REQUIRES_PROFESSIONAL"
            ? "professional"
            : error.code === "FEATURE_REQUIRES_PREMIUM"
              ? "monthly_premium"
              : "any",
        );
        setPaywallReason(error.message);
        setPaywallOpen(true);
      }
    }
  }

  return (
    <div className="space-y-6">
      {subQuery.data ? (
        <QuotaBanner
          plan={subQuery.data.plan}
          remaining={subQuery.data.ai_quota_remaining}
          limit={subQuery.data.ai_quota_limit}
        />
      ) : null}

      {careerCtxQuery.data && careerCtxQuery.data.salary_benchmarks.length > 0 ? (
        <Card className="border-primary/20 bg-primary/5">
          <CardHeader className="pb-2">
            <CardTitle className="flex items-center gap-2 text-sm text-primary">
              <DollarSign className="h-4 w-4" />
              {isVi
                ? "Khung lương tham chiếu có nguồn dẫn theo Nghề nghiệp (Sourced Benchmarks)"
                : "Sourced Market Salary Benchmarks for Your Occupation"}
            </CardTitle>
          </CardHeader>
          <CardContent className="grid gap-3 sm:grid-cols-2 lg:grid-cols-4">
            {careerCtxQuery.data.salary_benchmarks.map((b, idx) => (
              <div
                key={`${b.role_title}-${b.level}-${idx}`}
                className="rounded-lg border border-border bg-surface p-3 text-xs"
              >
                <div className="flex items-center justify-between gap-1">
                  <span className="font-semibold text-foreground">{b.role_title}</span>
                  <Badge variant="outline" className="text-[10px]">
                    {b.level}
                  </Badge>
                </div>
                <p className="mt-1.5 font-mono text-sm font-bold text-primary">
                  {formatMillionsVnd(b.p25_vnd, isVi)} – {formatMillionsVnd(b.p75_vnd, isVi)}
                </p>
                <p className="mt-1 text-[11px] text-text-secondary">
                  Median: {formatMillionsVnd(b.p50_vnd, isVi)} · {b.location}
                </p>
                <p className="mt-1 text-[10px] text-text-muted">
                  {b.source_name ?? "CareerOS Market Index"} · {b.verification_status}
                </p>
              </div>
            ))}
          </CardContent>
        </Card>
      ) : null}

      {subQuery.data && !canSalary ? (
        <TierFeatureGateCard
          requiredTier="monthly_premium"
          title={
            isVi
              ? "Mở khóa Trí tuệ Lương, Skill ROI & Dự báo Thăng tiến"
              : "Unlock Salary Intelligence, Skill ROI & Promotion Forecasts"
          }
          description={
            isVi
              ? "Gói Miễn phí và Gói Săn việc Ngắn hạn (14 ngày) tập trung vào CV, Lộ trình & Phỏng vấn HR/Tech. Nâng cấp Premium Tháng (99k) để mở khóa khung lương Junior → Lead và Skill ROI, hoặc Professional (299k) để mở khóa cấp Manager/Director & Dự báo Thăng tiến."
              : "Free and 14-Day Job-Hunt Pass focus on core CV, Roadmap & HR/Tech Interviews. Upgrade to Monthly Premium (99k) for Junior→Lead Salary Benchmarks & Skill ROI, or Professional (299k) for Manager/Director & Promotion Forecasts."
          }
          highlights={
            isVi
              ? [
                  "Premium Tháng (99k): Dải lương Min / Median / P75 / Max (Junior → Lead), Skill ROI & Xu hướng lương",
                  "Professional (299k): Toàn bộ trên + cấp Manager / Director, Dự báo Thăng tiến & Kịch bản Đàm phán lương",
                ]
              : [
                  "Monthly Premium (99k): Min / Median / P75 / Max benchmarks (Junior → Lead), Skill ROI & Trends",
                  "Professional (299k): Everything above + Manager / Director bands, Promotion Forecast & Negotiation Playbook",
                ]
          }
        />
      ) : null}

      <Card className={subQuery.data && !canSalary ? "opacity-75" : ""}>
        <CardHeader>
          <CardTitle className="text-base">
            {isVi
              ? "Phân tích Khung lương, Skill ROI & Dự báo Thăng tiến"
              : "Salary Benchmark, Skill ROI & Promotion Forecast"}
          </CardTitle>
        </CardHeader>
        <CardContent>
          <form onSubmit={handleAnalyze} className="space-y-4">
            <div className="grid gap-4 md:grid-cols-3">
              <div className="space-y-1.5">
                <Label htmlFor="sal-role">{isVi ? "Vị trí công việc" : "Role Title"}</Label>
                <Input
                  id="sal-role"
                  value={roleTitle}
                  onChange={(e) => setRoleTitle(e.target.value)}
                  placeholder="IT Manager, Data Analyst..."
                />
              </div>
              <div className="space-y-1.5">
                <Label htmlFor="sal-level">{isVi ? "Cấp bậc" : "Seniority"}</Label>
                <select
                  id="sal-level"
                  value={seniority}
                  onChange={(e) => setSeniority(e.target.value as SeniorityLevel)}
                  className="flex h-10 w-full rounded-md border border-border bg-surface px-3 text-sm"
                >
                  <option value="junior">Junior</option>
                  <option value="mid">Mid-Level</option>
                  <option value="senior">Senior</option>
                  <option value="lead">Lead / Principal</option>
                  <option value="manager">
                    Manager{canExecSalary ? "" : " [Professional]"}
                  </option>
                  <option value="director">
                    Director / Head{canExecSalary ? "" : " [Professional]"}
                  </option>
                </select>
              </div>
              <div className="space-y-1.5">
                <Label htmlFor="sal-loc">{isVi ? "Khu vực thị trường" : "Market Location"}</Label>
                <Input
                  id="sal-loc"
                  value={location}
                  onChange={(e) => setLocation(e.target.value)}
                />
              </div>
            </div>
            {canSalary && isExecSeniority && !canExecSalary ? (
              <div className="flex flex-wrap items-center justify-between gap-2 rounded-lg border border-ai-accent/40 bg-ai-soft/50 px-3.5 py-2.5 text-xs">
                <span className="flex items-center gap-1.5 font-medium text-foreground">
                  <Crown className="h-4 w-4 text-ai-accent" />
                  {isVi
                    ? "Khung lương Manager / Director yêu cầu Gói Professional (299.000 VNĐ/30 ngày). Gói Premium Tháng hiện tại hỗ trợ Junior → Lead."
                    : "Manager / Director compensation bands require Professional (299k VND/30d). Your Monthly Premium plan covers Junior → Lead."}
                </span>
                <Badge variant="ai">Professional</Badge>
              </div>
            ) : null}

            <div className="flex flex-wrap items-end justify-between gap-4">
              <OutputLanguageSelector
                id="salary-output-lang"
                value={outputLanguage}
                onChange={setOutputLanguage}
                label={isVi ? "Ngôn ngữ báo cáo" : "Report Language"}
                disabled={analyzeMutation.isPending}
              />
              <Button type="submit" disabled={analyzeMutation.isPending || !roleTitle.trim()}>
                {analyzeMutation.isPending ? (
                  <Loader2 className="mr-2 h-4 w-4 animate-spin" />
                ) : (
                  <Sparkles className="mr-2 h-4 w-4" />
                )}
                {isVi ? "Phân tích Lương & Skill ROI" : "Analyze Salary & Skill ROI"}
              </Button>
            </div>
          </form>
        </CardContent>
      </Card>

      {activeReport ? (
        <div className="space-y-5">
          <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
            {[
              { label: isVi ? "Mức tối thiểu (Min)" : "Min Monthly", value: activeReport.min_monthly },
              {
                label: isVi ? "Trung vị thị trường (Median)" : "Market Median",
                value: activeReport.median_monthly,
                highlight: true,
              },
              { label: "Top 25% (P75)", value: activeReport.p75_monthly },
              { label: isVi ? "Trần thị trường (Max)" : "Max Monthly", value: activeReport.max_monthly },
            ].map((band) => (
              <Card key={band.label} className={band.highlight ? "border-primary/40 bg-primary-soft/40" : ""}>
                <CardContent className="p-4">
                  <p className="text-xs text-text-secondary">{band.label}</p>
                  <p className="mt-1 font-mono text-2xl font-bold text-foreground">
                    {formatMillionsVnd(band.value, isVi)}
                  </p>
                  <p className="font-mono text-[11px] text-text-muted">
                    {band.value.toLocaleString(isVi ? "vi-VN" : "en-US")} VNĐ/tháng
                  </p>
                </CardContent>
              </Card>
            ))}
          </div>

          <Card>
            <CardContent className="p-5">
              <p className="text-sm text-foreground">{activeReport.market_summary}</p>
            </CardContent>
          </Card>

          <div className="grid gap-5 lg:grid-cols-2">
            <Card>
              <CardHeader>
                <CardTitle className="flex items-center gap-2 text-base">
                  <DollarSign className="h-4 w-4 text-success" />
                  {isVi ? "Kỹ năng tăng thu nhập cao nhất (Skill ROI)" : "Highest-ROI Skills"}
                </CardTitle>
              </CardHeader>
              <CardContent className="space-y-3">
                {activeReport.skill_roi.map((item) => (
                  <div key={item.skill_name} className="rounded-lg border border-border p-3 text-xs">
                    <div className="flex flex-wrap items-center justify-between gap-2">
                      <p className="font-semibold text-foreground">{item.skill_name}</p>
                      <div className="flex items-center gap-1.5">
                        <Badge variant="success" className="font-mono">
                          +{item.estimated_uplift_pct}% (+{formatMillionsVnd(item.estimated_uplift_monthly, isVi)})
                        </Badge>
                        <Badge variant="outline" className="font-mono">
                          {item.learning_months} {isVi ? "tháng" : "mo"}
                        </Badge>
                      </div>
                    </div>
                    <p className="mt-1 text-text-secondary">{item.rationale}</p>
                  </div>
                ))}
              </CardContent>
            </Card>

            <div className="space-y-5">
              {activeReport.executive_locked || !activeReport.promotion_forecast ? (
                <TierFeatureGateCard
                  compact
                  requiredTier="professional"
                  title={
                    isVi
                      ? "Dự báo Thăng tiến & Kịch bản Đàm phán lương (Professional)"
                      : "Promotion Forecast & Negotiation Playbook (Professional)"
                  }
                  description={
                    isVi
                      ? "Bạn đang xem báo cáo ở quyền lợi Premium Tháng (Benchmark + Skill ROI + Xu hướng lương). Nâng cấp Gói Professional (299.000 VNĐ/30 ngày) để mở khóa Dự báo Thăng tiến (Promotion Forecast), Xác suất sẵn sàng và Kịch bản đàm phán lương cá nhân hóa."
                      : "You are viewing the Monthly Premium report (Benchmarks + Skill ROI + Trends). Upgrade to Professional (299k VND/30d) to unlock Promotion Forecast, readiness probability, and tailored negotiation playbooks."
                  }
                  onUpgradeClick={() => {
                    setPaywallTier("professional");
                    setPaywallReason(
                      isVi
                        ? "Nâng cấp Gói Professional (299.000 VNĐ/30 ngày) để mở khóa Dự báo Thăng tiến & Kịch bản Đàm phán lương."
                        : "Upgrade to Professional (299k VND/30d) to unlock Promotion Forecasts & Negotiation Playbooks.",
                    );
                    setPaywallOpen(true);
                  }}
                />
              ) : (
                <Card className="border-primary/30">
                  <CardHeader>
                    <CardTitle className="flex items-center gap-2 text-base">
                      <TrendingUp className="h-4 w-4 text-primary" />
                      {isVi ? "Dự báo Thăng tiến (Promotion Forecast)" : "Promotion Forecast"}
                    </CardTitle>
                  </CardHeader>
                  <CardContent className="space-y-3 text-sm">
                    <div className="flex flex-wrap items-center justify-between gap-2">
                      <span className="font-bold text-foreground">
                        → {activeReport.promotion_forecast.next_role}
                      </span>
                      <Badge variant="ai" className="font-mono">
                        +{activeReport.promotion_forecast.expected_salary_jump_pct}%{" "}
                        {isVi ? "thu nhập" : "comp"}
                      </Badge>
                    </div>
                    <div className="grid grid-cols-2 gap-3 text-xs">
                      <div className="rounded-lg bg-surface-muted/50 p-3">
                        <p className="text-text-secondary">{isVi ? "Thời gian dự kiến" : "Timeline"}</p>
                        <p className="mt-1 font-mono text-lg font-bold">
                          {activeReport.promotion_forecast.estimated_months}{" "}
                          {isVi ? "tháng" : "months"}
                        </p>
                      </div>
                      <div className="rounded-lg bg-surface-muted/50 p-3">
                        <p className="text-text-secondary">
                          {isVi ? "Xác suất sẵn sàng" : "Readiness Probability"}
                        </p>
                        <p className="mt-1 font-mono text-lg font-bold text-primary">
                          {activeReport.promotion_forecast.readiness_probability}%
                        </p>
                      </div>
                    </div>
                    <ul className="list-disc space-y-1 pl-4 text-xs text-foreground">
                      {activeReport.promotion_forecast.key_accelerators.map((acc) => (
                        <li key={acc}>{acc}</li>
                      ))}
                    </ul>
                  </CardContent>
                </Card>
              )}

              <Card>
                <CardHeader>
                  <CardTitle className="text-base">
                    {activeReport.executive_locked
                      ? isVi
                        ? "Xu hướng Lương thị trường (Compensation Trends)"
                        : "Market Compensation Trends"
                      : isVi
                        ? "Xu hướng Lương & Kịch bản Đàm phán"
                        : "Compensation Trends & Negotiation"}
                  </CardTitle>
                </CardHeader>
                <CardContent className="space-y-4">
                  <div className="grid grid-cols-2 gap-2 sm:grid-cols-4">
                    {activeReport.compensation_trends.map((pt) => (
                      <div key={pt.year} className="rounded-lg border border-border p-2.5 text-center">
                        <p className="font-mono text-xs text-text-muted">{pt.year}</p>
                        <p className="mt-0.5 font-mono text-sm font-bold text-foreground">
                          {formatMillionsVnd(pt.median_monthly, isVi)}
                        </p>
                        <p className="font-mono text-[11px] text-success">+{pt.yoy_growth_pct}%</p>
                      </div>
                    ))}
                  </div>
                  {activeReport.negotiation_tips.length > 0 ? (
                    <ul className="list-disc space-y-1.5 pl-4 text-xs text-foreground">
                      {activeReport.negotiation_tips.map((tip) => (
                        <li key={tip}>{tip}</li>
                      ))}
                    </ul>
                  ) : null}
                </CardContent>
              </Card>
            </div>
          </div>
        </div>
      ) : null}

      <UpgradePaywallModal
        open={paywallOpen}
        onClose={() => setPaywallOpen(false)}
        reason={paywallReason}
        requiredTier={paywallTier}
      />
    </div>
  );
}
