"use client";

import { Award, BookOpen, CheckCircle2, Circle, ExternalLink, Loader2, Sparkles } from "lucide-react";
import { useEffect, useState, type FormEvent } from "react";
import { OutputLanguageSelector } from "@/components/shared/OutputLanguageSelector";
import { QuotaBanner } from "@/components/shared/QuotaBanner";
import { TierFeatureGateCard } from "@/components/shared/TierFeatureGateCard";
import { UpgradePaywallModal } from "@/components/shared/UpgradePaywallModal";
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
import {
  useGenerateLearningMutation,
  useLearningPlansQuery,
  useUpdateLearningItemMutation,
} from "../hooks";

export function LearningEngineWorkspace() {
  const { locale, isVi } = useI18n();
  const profileQuery = useUserProfileQuery();
  const careerCtxQuery = useCareerContextQuery();
  const subQuery = useSubscriptionStatusQuery();
  const plansQuery = useLearningPlansQuery();
  const generateMutation = useGenerateLearningMutation();
  const updateItemMutation = useUpdateLearningItemMutation();

  const [targetRole, setTargetRole] = useState("");
  const [providerFilter, setProviderFilter] = useState<string>("all");
  const [outputLanguage, setOutputLanguage] = useState<Locale>(locale);
  const [paywallOpen, setPaywallOpen] = useState(false);
  const [paywallReason, setPaywallReason] = useState<string | undefined>(undefined);
  const canLearning = subQuery.data?.entitlements?.learning_recommendations ?? false;

  useEffect(() => {
    setOutputLanguage(locale);
  }, [locale]);

  useEffect(() => {
    if (!targetRole && profileQuery.data?.target_role) {
      setTargetRole(profileQuery.data.target_role);
    }
  }, [profileQuery.data, targetRole]);

  const activePlan = generateMutation.data ?? plansQuery.data?.[0] ?? null;
  const providers = activePlan
    ? Array.from(new Set(activePlan.items.map((i) => i.provider)))
    : [];
  const filteredItems = activePlan
    ? activePlan.items.filter((i) => providerFilter === "all" || i.provider === providerFilter)
    : [];

  async function handleGenerate(e: FormEvent<HTMLFormElement>) {
    e.preventDefault();
    if (!targetRole.trim()) return;
    if (!canLearning) {
      setPaywallReason(
        isVi
          ? "Động cơ Gợi ý Khóa học & Chứng chỉ yêu cầu Gói Premium Tháng (99.000 VNĐ/30 ngày) hoặc Professional (299.000 VNĐ/30 ngày)."
          : "The Learning & Certification Engine requires Monthly Premium (99k) or Professional (299k).",
      );
      setPaywallOpen(true);
      return;
    }
    try {
      await generateMutation.mutateAsync({
        target_role: targetRole.trim(),
        language: outputLanguage,
      });
      setProviderFilter("all");
    } catch (error) {
      if (error instanceof ApiClientError && error.status === 402) {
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

      {careerCtxQuery.data ? (
        <Card className="border-primary/20 bg-primary/5">
          <CardContent className="grid gap-4 p-4 md:grid-cols-3 text-xs">
            <div>
              <p className="font-semibold text-primary">
                {isVi ? "Đối tác đào tạo phù hợp ngành" : "Industry-Aligned Learning Partners"}
              </p>
              <div className="mt-1.5 flex flex-wrap gap-1.5">
                {careerCtxQuery.data.learning_partners.map((partner) => (
                  <Badge key={partner} variant="outline" className="bg-surface text-[11px]">
                    {partner}
                  </Badge>
                ))}
              </div>
            </div>
            <div>
              <p className="font-semibold text-foreground">
                {isVi ? "Kỹ năng cần bù đắp (từ Lộ trình)" : "Priority Skill Gaps (from Roadmap)"}
              </p>
              <div className="mt-1.5 flex flex-wrap gap-1.5">
                {careerCtxQuery.data.skill_gaps.length > 0 ? (
                  careerCtxQuery.data.skill_gaps.slice(0, 6).map((gap) => (
                    <Badge key={gap.skill_name} variant="warning" className="text-[11px]">
                      {gap.skill_name}
                    </Badge>
                  ))
                ) : (
                  <span className="text-text-secondary">
                    {isVi
                      ? "Chưa có phân tích Skill Gap — hãy tạo Lộ trình ở mục Cố vấn Sự nghiệp."
                      : "No skill gaps yet — generate a Career Roadmap first."}
                  </span>
                )}
              </div>
            </div>
            <div>
              <p className="font-semibold text-foreground">
                {isVi ? "Chứng chỉ bạn đã có (tránh gợi ý trùng)" : "Your Existing Certifications"}
              </p>
              <div className="mt-1.5 flex flex-wrap gap-1.5">
                {careerCtxQuery.data.existing_certifications.length > 0 ? (
                  careerCtxQuery.data.existing_certifications.slice(0, 5).map((cert) => (
                    <Badge key={cert} variant="success" className="text-[11px]">
                      {cert}
                    </Badge>
                  ))
                ) : (
                  <span className="text-text-secondary">
                    {isVi ? "Chưa khai báo chứng chỉ trong Hồ sơ." : "No certifications listed yet."}
                  </span>
                )}
              </div>
            </div>
          </CardContent>
        </Card>
      ) : null}

      {subQuery.data && !canLearning ? (
        <TierFeatureGateCard
          requiredTier="monthly_premium"
          title={
            isVi
              ? "Mở khóa Động cơ Gợi ý Khóa học & Chứng chỉ theo Nghề nghiệp"
              : "Unlock Occupation-Aligned Learning & Certification Recommendations"
          }
          description={
            isVi
              ? `Tính năng gợi ý khóa học, chứng chỉ và dự án thực hành từ ${(careerCtxQuery.data?.learning_partners ?? ["Coursera", "LinkedIn Learning", "Udemy"]).join(", ")} dành riêng cho Gói Premium Tháng (99k) và Professional (299k).`
              : `Curated courses, official certifications, and capstone projects from ${(careerCtxQuery.data?.learning_partners ?? ["Coursera", "LinkedIn Learning", "Udemy"]).join(", ")} are unlocked on Monthly Premium (99k) and Professional (299k).`
          }
        />
      ) : null}

      <Card className={subQuery.data && !canLearning ? "opacity-75" : ""}>
        <CardHeader>
          <CardTitle className="text-base">
            {isVi
              ? "Khởi tạo Gợi ý Khóa học & Chứng chỉ chuẩn ngành"
              : "Generate Curated Learning & Certification Plan"}
          </CardTitle>
        </CardHeader>
        <CardContent>
          <form onSubmit={handleGenerate} className="space-y-4">
            <div className="grid gap-4 md:grid-cols-2">
              <div className="space-y-1.5">
                <Label htmlFor="learn-role">{isVi ? "Vị trí mục tiêu" : "Target Role"}</Label>
                <Input
                  id="learn-role"
                  value={targetRole}
                  onChange={(e) => setTargetRole(e.target.value)}
                  placeholder="IT Manager, Cloud Security Engineer..."
                />
              </div>
              <div className="flex items-end">
                <OutputLanguageSelector
                  id="learning-output-lang"
                  value={outputLanguage}
                  onChange={setOutputLanguage}
                  label={isVi ? "Ngôn ngữ lộ trình học" : "Learning Plan Language"}
                  disabled={generateMutation.isPending}
                />
              </div>
            </div>
            <Button type="submit" disabled={generateMutation.isPending || !targetRole.trim()}>
              {generateMutation.isPending ? (
                <Loader2 className="mr-2 h-4 w-4 animate-spin" />
              ) : (
                <Sparkles className="mr-2 h-4 w-4" />
              )}
              {isVi ? "Gợi ý Khóa học & Chứng chỉ (AI)" : "Generate Recommendations (AI)"}
            </Button>
          </form>
        </CardContent>
      </Card>

      {activePlan ? (
        <div className="space-y-4">
          <Card>
            <CardContent className="space-y-3 p-5">
              <div className="flex flex-wrap items-center justify-between gap-2">
                <div>
                  <h2 className="text-base font-bold text-foreground">{activePlan.target_role}</h2>
                  <p className="mt-1 text-xs text-text-secondary">{activePlan.summary}</p>
                </div>
                <Badge variant="ai" className="font-mono">
                  {activePlan.completed_count}/{activePlan.total_count}{" "}
                  {isVi ? "hoàn thành" : "completed"}
                </Badge>
              </div>
              <div className="flex flex-wrap gap-1.5">
                <Button
                  size="sm"
                  variant={providerFilter === "all" ? "default" : "outline"}
                  onClick={() => setProviderFilter("all")}
                >
                  {isVi ? "Tất cả đối tác" : "All Providers"}
                </Button>
                {providers.map((p) => (
                  <Button
                    key={p}
                    size="sm"
                    variant={providerFilter === p ? "default" : "outline"}
                    onClick={() => setProviderFilter(p)}
                  >
                    {p}
                  </Button>
                ))}
              </div>
            </CardContent>
          </Card>

          <div className="grid gap-4 md:grid-cols-2">
            {filteredItems.map((item) => {
              const done = item.status === "completed";
              return (
                <Card key={item.item_id} className={done ? "border-success/40 bg-success/5" : ""}>
                  <CardContent className="space-y-3 p-4">
                    <div className="flex items-start justify-between gap-2">
                      <div className="flex items-center gap-2">
                        {item.item_type === "certification" ? (
                          <Award className="h-4 w-4 text-ai-accent" />
                        ) : (
                          <BookOpen className="h-4 w-4 text-primary" />
                        )}
                        <Badge variant="outline">{item.provider}</Badge>
                        <Badge variant="default" className="font-mono text-[11px]">
                          ~{item.estimated_hours}h
                        </Badge>
                      </div>
                      <button
                        type="button"
                        onClick={() =>
                          updateItemMutation.mutate({
                            itemId: item.item_id,
                            status: done ? "todo" : "completed",
                          })
                        }
                        className="text-text-secondary hover:text-success"
                        aria-label="Toggle completion"
                      >
                        {done ? (
                          <CheckCircle2 className="h-5 w-5 text-success" />
                        ) : (
                          <Circle className="h-5 w-5" />
                        )}
                      </button>
                    </div>
                    <div>
                      <p className="text-sm font-semibold text-foreground">{item.title}</p>
                      <p className="mt-1 text-xs text-text-secondary">{item.rationale}</p>
                    </div>
                    <div className="flex items-center justify-between pt-1 text-xs">
                      <Badge variant="outline">{item.target_skill}</Badge>
                      <Button size="sm" variant="outline" asChild>
                        <a
                          href={item.url}
                          target="_blank"
                          rel="noopener noreferrer"
                          onClick={() =>
                            updateItemMutation.mutate({ itemId: item.item_id, record_click: true })
                          }
                        >
                          {isVi ? "Mở khóa học" : "Open Course"}
                          <ExternalLink className="ml-1.5 h-3.5 w-3.5" />
                        </a>
                      </Button>
                    </div>
                  </CardContent>
                </Card>
              );
            })}
          </div>
        </div>
      ) : null}

      <UpgradePaywallModal
        open={paywallOpen}
        onClose={() => setPaywallOpen(false)}
        reason={paywallReason}
        requiredTier="monthly_premium"
      />
    </div>
  );
}
