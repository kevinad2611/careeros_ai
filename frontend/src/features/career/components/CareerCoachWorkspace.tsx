"use client";

import { ArrowRight, Compass, Sparkles } from "lucide-react";
import { useSearchParams } from "next/navigation";
import { useEffect, useState, type FormEvent } from "react";
import { AiProgressStepper } from "@/components/shared/AiProgressStepper";
import { EmptyState } from "@/components/shared/EmptyState";
import { OutputLanguageSelector } from "@/components/shared/OutputLanguageSelector";
import { QuotaBanner } from "@/components/shared/QuotaBanner";
import { UpgradePaywallModal } from "@/components/shared/UpgradePaywallModal";
import { Alert } from "@/components/ui/alert";
import { Button } from "@/components/ui/button";
import { Card, CardContent } from "@/components/ui/card";
import { Label } from "@/components/ui/label";
import { Skeleton } from "@/components/ui/skeleton";
import { useCareerContextQuery } from "@/features/career-context/hooks";
import { StandardizedRoleSelect } from "@/features/career-context/StandardizedRoleSelect";
import { CareerTaxonomySelector } from "@/features/profile/components/CareerTaxonomySelector";
import { useUserProfileQuery } from "@/features/profile/hooks/use-profile";
import { getTaxonomyBreadcrumb } from "@/features/profile/taxonomy";
import { useSubscriptionStatusQuery } from "@/features/subscription/hooks/use-subscription";
import { ApiClientError } from "@/lib/api-client";
import { getCareerDict, getCommonDict, useI18n, type Locale } from "@/lib/i18n";
import { cn } from "@/lib/utils";
import {
  useAnalyzeSkillGapMutation,
  useGenerateRoadmapMutation,
  useLatestCareerQuery,
  useToggleMilestoneMutation,
} from "../hooks/use-career";
import { getPresetRoles, getPresetsForGroup } from "../presets";
import { careerInputFormSchema } from "../schemas";
import { CertificationsTab } from "./CertificationsTab";
import { DeliverableDraftModal } from "./DeliverableDraftModal";
import { RoadmapTimelineTab } from "./RoadmapTimelineTab";
import { SkillGapTab } from "./SkillGapTab";

type CareerTab = "roadmap" | "skill-gap" | "certifications";

export function CareerCoachWorkspace() {
  const searchParams = useSearchParams();
  const { locale, isVi } = useI18n();
  const t = getCareerDict(locale);
  const outLang = getCommonDict(locale).outputLanguage;

  const profileQuery = useUserProfileQuery();
  const careerCtxQuery = useCareerContextQuery();
  const subQuery = useSubscriptionStatusQuery();
  const careerQuery = useLatestCareerQuery();
  const roadmapMutation = useGenerateRoadmapMutation();
  const skillGapMutation = useAnalyzeSkillGapMutation();
  const toggleMutation = useToggleMilestoneMutation();

  const [currentRole, setCurrentRole] = useState("");
  const [targetRole, setTargetRole] = useState("");
  const [groupCode, setGroupCode] = useState<string | null>(null);
  const [sectorCode, setSectorCode] = useState<string | null>(null);
  const [specCode, setSpecCode] = useState<string | null>(null);
  const [taxonomyHydrated, setTaxonomyHydrated] = useState(false);
  const [outputLanguage, setOutputLanguage] = useState<Locale>(locale);
  const [activeTab, setActiveTab] = useState<CareerTab>("roadmap");
  const [formError, setFormError] = useState<string | null>(null);
  const [paywallOpen, setPaywallOpen] = useState(false);
  const [paywallReason, setPaywallReason] = useState<string | undefined>(undefined);
  const [draftMilestoneIndex, setDraftMilestoneIndex] = useState<number | null>(null);
  const [draftParamHandled, setDraftParamHandled] = useState(false);

  useEffect(() => {
    setOutputLanguage(locale);
  }, [locale]);

  useEffect(() => {
    const profile = profileQuery.data;
    if (!profile) return;
    if (!currentRole && !targetRole) {
      setCurrentRole(profile.current_role ?? "");
      setTargetRole(profile.target_role ?? "");
    }
    if (!taxonomyHydrated) {
      setGroupCode(profile.industry_group_code ?? null);
      setSectorCode(profile.industry_sector_code ?? null);
      setSpecCode(profile.specialization_code ?? null);
      setTaxonomyHydrated(true);
    }
  }, [profileQuery.data, currentRole, targetRole, taxonomyHydrated]);

  const isGenerating = roadmapMutation.isPending || skillGapMutation.isPending;
  const roadmap = careerQuery.data?.latest_roadmap ?? null;
  const skillGap = careerQuery.data?.latest_skill_gap ?? null;
  const mergedCerts =
    roadmap?.certification_suggestions ?? skillGap?.certification_suggestions ?? [];
  const visiblePresets = getPresetsForGroup(groupCode);
  const activeTaxonomyBreadcrumb = getTaxonomyBreadcrumb(groupCode, sectorCode, specCode, locale);

  useEffect(() => {
    if (draftParamHandled || !roadmap) return;
    const rawIdx = searchParams.get("draftMilestone");
    if (rawIdx !== null) {
      const parsedIdx = Number.parseInt(rawIdx, 10);
      if (!Number.isNaN(parsedIdx) && parsedIdx >= 0 && parsedIdx < roadmap.roadmap.length) {
        setActiveTab("roadmap");
        setDraftMilestoneIndex(parsedIdx);
        setDraftParamHandled(true);
      }
    }
  }, [draftParamHandled, roadmap, searchParams]);

  async function handleGenerate(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setFormError(null);
    const parsed = careerInputFormSchema.safeParse({
      current_role: currentRole,
      target_role: targetRole,
    });
    if (!parsed.success) {
      setFormError(t.validationError);
      return;
    }

    const taxonomyPayload = {
      industry_group_code: groupCode,
      industry_sector_code: sectorCode,
      specialization_code: specCode,
    };

    try {
      const createdRoadmap = await roadmapMutation.mutateAsync({
        ...parsed.data,
        language: outputLanguage,
        ...taxonomyPayload,
      });
      await skillGapMutation.mutateAsync({
        ...parsed.data,
        roadmap_id: createdRoadmap.roadmap_id,
        language: outputLanguage,
        ...taxonomyPayload,
      });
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

      <Card>
        <CardContent className="space-y-4 p-5">
          {formError ? <Alert variant="error">{formError}</Alert> : null}

          <form onSubmit={handleGenerate} className="space-y-4">
            <CareerTaxonomySelector
              groupCode={groupCode}
              sectorCode={sectorCode}
              specCode={specCode}
              onChange={(patch) => {
                setGroupCode(patch.industry_group_code);
                setSectorCode(patch.industry_sector_code);
                setSpecCode(patch.specialization_code);
              }}
            />

            <div className="grid gap-3 lg:grid-cols-12">
              <div className="space-y-1.5 lg:col-span-5">
                <Label htmlFor="career-current-role">{t.currentRoleLabel}</Label>
                <StandardizedRoleSelect
                  id="career-current-role"
                  value={currentRole}
                  occupationCode={careerCtxQuery.data?.occupation_code}
                  placeholderVi="-- Chọn vị trí hiện tại chuẩn --"
                  placeholderEn="-- Select standardized current role --"
                  onChange={setCurrentRole}
                  disabled={isGenerating}
                />
              </div>

              <div className="hidden items-end justify-center pb-2.5 text-text-muted lg:col-span-1 lg:flex">
                <ArrowRight className="h-5 w-5" />
              </div>

              <div className="space-y-1.5 lg:col-span-6">
                <Label htmlFor="career-target-role">{t.targetRoleLabel}</Label>
                <StandardizedRoleSelect
                  id="career-target-role"
                  value={targetRole}
                  occupationCode={careerCtxQuery.data?.occupation_code}
                  placeholderVi="-- Chọn vị trí mục tiêu chuẩn --"
                  placeholderEn="-- Select standardized target role --"
                  onChange={setTargetRole}
                  disabled={isGenerating}
                />
              </div>
            </div>

            <div className="grid gap-4 lg:grid-cols-12">
              <div className="lg:col-span-6">
                <OutputLanguageSelector
                  id="career-output-language"
                  label={outLang.careerLabel}
                  helperText={outLang.careerHelper}
                  value={outputLanguage}
                  onChange={setOutputLanguage}
                  disabled={isGenerating}
                />
              </div>
              <div className="flex items-end lg:col-span-6">
                <Button type="submit" className="w-full" disabled={isGenerating}>
                  <Sparkles className="mr-2 h-4 w-4" />
                  {isVi
                  ? `${t.generateRoadmapCta} & Thiếu hụt kỹ năng`
                  : `${t.generateRoadmapCta} & Skill Gap`}
                </Button>
              </div>
            </div>
          </form>

          {careerCtxQuery.data && careerCtxQuery.data.career_path_suggestions.length > 0 ? (
            <div className="flex flex-wrap items-center gap-2">
              <span className="text-xs font-medium text-primary">
                {isVi ? "Lộ trình từ Nghề L4 của bạn:" : "Your L4 Occupation paths:"}
              </span>
              {careerCtxQuery.data.career_path_suggestions.map((path, idx) => (
                <button
                  key={`${path.from_label}-${path.to_label}-${idx}`}
                  type="button"
                  onClick={() => {
                    setCurrentRole(path.from_label);
                    setTargetRole(path.to_label);
                  }}
                  className="rounded-full border border-primary/40 bg-primary/5 px-3 py-1 text-xs font-medium text-primary hover:bg-primary/10"
                >
                  {path.from_label} → {path.to_label} ({path.min_months}T)
                </button>
              ))}
            </div>
          ) : null}

          {careerCtxQuery.data && careerCtxQuery.data.regulatory_rules.length > 0 ? (
            <div className="rounded-lg border border-amber-300 bg-amber-50/70 p-3 text-xs text-amber-900 dark:bg-amber-950/30 dark:text-amber-200">
              <p className="font-semibold">
                {isVi
                  ? "Điều kiện hành nghề / Chứng chỉ pháp lý theo Nghề L4:"
                  : "Regulatory & Licensing Requirements for your Occupation:"}
              </p>
              <ul className="mt-1 list-disc space-y-0.5 pl-4">
                {careerCtxQuery.data.regulatory_rules.map((r) => (
                  <li key={r.rule_code}>
                    <strong>{isVi ? r.title_vi : r.title_en}</strong> — {r.authority} (
                    {r.verification_status})
                  </li>
                ))}
              </ul>
            </div>
          ) : null}

          <div className="flex flex-wrap items-center gap-2">
            <span className="text-xs text-text-muted">
              {isVi ? "Gợi ý theo nhóm ngành:" : "Industry presets:"}
            </span>
            {visiblePresets.map((preset) => {
              const roles = getPresetRoles(preset, locale);
              return (
                <button
                  key={preset.id}
                  type="button"
                  onClick={() => {
                    setCurrentRole(roles.current);
                    setTargetRole(roles.target);
                    setGroupCode(preset.groupCode);
                    setSectorCode(preset.sectorCode);
                    setSpecCode(preset.specCode);
                  }}
                  className="rounded-full border border-border bg-surface-muted/60 px-3 py-1 text-xs text-text-secondary hover:border-primary hover:text-primary"
                >
                  {roles.current} → {roles.target}
                </button>
              );
            })}
          </div>
        </CardContent>
      </Card>

      {isGenerating ? (
        <AiProgressStepper title={t.roadmapStepperTitle} steps={t.roadmapSteps} />
      ) : careerQuery.isLoading ? (
        <Skeleton className="h-72 w-full" />
      ) : !roadmap && !skillGap ? (
        <EmptyState
          icon={Compass}
          title={t.roadmapTab.emptyTitle}
          description={t.roadmapTab.emptyDesc}
          ctaLabel={t.roadmapTab.emptyCta}
          ctaHref="/profile"
        />
      ) : (
        <div className="space-y-5">
          <div className="flex flex-wrap gap-2 border-b border-border pb-2">
            {(
              [
                { id: "roadmap", label: t.tabs.roadmap },
                { id: "skill-gap", label: t.tabs.skillGap },
                { id: "certifications", label: t.tabs.certifications },
              ] as const
            ).map((tab) => (
              <button
                key={tab.id}
                type="button"
                onClick={() => setActiveTab(tab.id)}
                className={cn(
                  "min-h-[38px] rounded-lg px-3 py-1.5 text-xs font-medium transition-colors sm:min-h-[40px] sm:px-4 sm:py-2 sm:text-sm",
                  activeTab === tab.id
                    ? "bg-primary text-white"
                    : "text-text-secondary hover:bg-surface-muted hover:text-foreground",
                )}
              >
                {tab.label}
              </button>
            ))}
          </div>

          {activeTab === "roadmap" && roadmap ? (
            <RoadmapTimelineTab
              roadmap={roadmap}
              taxonomyBreadcrumb={activeTaxonomyBreadcrumb}
              isToggling={toggleMutation.isPending}
              onToggleMilestone={(index, completed) =>
                toggleMutation.mutate({ roadmap_id: roadmap.roadmap_id, index, completed })
              }
              onDraftDeliverable={(index) => setDraftMilestoneIndex(index)}
            />
          ) : null}

          {activeTab === "skill-gap" && skillGap ? (
            <SkillGapTab skillGap={skillGap} taxonomyBreadcrumb={activeTaxonomyBreadcrumb} />
          ) : null}
          {activeTab === "certifications" ? (
            <CertificationsTab certifications={mergedCerts} />
          ) : null}
        </div>
      )}

      {roadmap && draftMilestoneIndex !== null ? (
        <DeliverableDraftModal
          open={draftMilestoneIndex !== null}
          roadmapId={roadmap.roadmap_id}
          milestoneIndex={draftMilestoneIndex}
          milestone={roadmap.roadmap[draftMilestoneIndex] ?? null}
          onClose={() => setDraftMilestoneIndex(null)}
          onQuotaExceeded={() => {
            setDraftMilestoneIndex(null);
            setPaywallOpen(true);
          }}
        />
      ) : null}

      <UpgradePaywallModal
        open={paywallOpen}
        onClose={() => setPaywallOpen(false)}
        reason={paywallReason}
      />
    </div>
  );
}
