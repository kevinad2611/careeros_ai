"use client";

import { ArrowRight, FileCheck2, ShieldCheck, Sparkles } from "lucide-react";
import Link from "next/link";
import { useState } from "react";
import { AiProgressStepper } from "@/components/shared/AiProgressStepper";
import { OutputLanguageSelector } from "@/components/shared/OutputLanguageSelector";
import { UserAvatar } from "@/components/shared/UserAvatar";
import { Alert } from "@/components/ui/alert";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Label } from "@/components/ui/label";
import { Skeleton } from "@/components/ui/skeleton";
import { useCareerContextQuery } from "@/features/career-context/hooks";
import { StandardizedRoleSelect } from "@/features/career-context/StandardizedRoleSelect";
import type { ProfileResponse } from "@/features/profile/schemas";
import { getTaxonomyBreadcrumb } from "@/features/profile/taxonomy";
import { ApiClientError } from "@/lib/api-client";
import { getResumeDict, useI18n, type Locale } from "@/lib/i18n";
import { useGenerateResumeFromProfileMutation } from "../hooks/use-resume";
import type { ResumeGenerateFromProfileResponse } from "../schemas";
import { AtsCvPreviewCard } from "./AtsCvPreviewCard";

interface ProfileCvGeneratorPanelProps {
  profile: ProfileResponse | undefined;
  isProfileLoading: boolean;
  isScoring: boolean;
  targetRole: string;
  onTargetRoleChange: (value: string) => void;
  outputLanguage: Locale;
  onOutputLanguageChange: (lang: Locale) => void;
  generated: ResumeGenerateFromProfileResponse | null;
  onGenerated: (res: ResumeGenerateFromProfileResponse) => void;
  onContinueToStep2: (resumeId: string, language: Locale) => void;
  onQuotaExceeded: (reason?: string) => void;
}

export function ProfileCvGeneratorPanel({
  profile,
  isProfileLoading,
  isScoring,
  targetRole,
  onTargetRoleChange,
  outputLanguage,
  onOutputLanguageChange,
  generated,
  onGenerated,
  onContinueToStep2,
  onQuotaExceeded,
}: ProfileCvGeneratorPanelProps) {
  const { locale } = useI18n();
  const { data: careerCtx } = useCareerContextQuery();
  const t = getResumeDict(locale);
  const g = t.generator;
  const w = t.workflow;

  const generateMutation = useGenerateResumeFromProfileMutation();
  const [includeAvatar, setIncludeAvatar] = useState(false);

  const expCount = profile?.experiences.length ?? 0;
  const eduCount = profile?.educations.length ?? 0;
  const skillCount = profile?.skills.length ?? 0;
  const certCount = profile?.certifications.length ?? 0;
  const hasAnyFacts = Boolean(
    expCount > 0 || eduCount > 0 || skillCount > 0 || (profile?.bio && profile.bio.trim()),
  );
  const taxonomyBreadcrumb = getTaxonomyBreadcrumb(
    profile?.industry_group_code,
    profile?.industry_sector_code,
    profile?.specialization_code,
    locale,
  );

  async function handleGenerate() {
    try {
      const res = await generateMutation.mutateAsync({
        target_role: targetRole.trim() || undefined,
        language: outputLanguage,
        include_avatar: includeAvatar,
      });
      onGenerated(res);
    } catch (error) {
      if (error instanceof ApiClientError && error.status === 402) {
        onQuotaExceeded(error.message);
      }
    }
  }

  return (
    <div className="space-y-6">
      <Card>
        <CardHeader className="space-y-1">
          <div className="flex flex-wrap items-center justify-between gap-2">
            <CardTitle className="flex items-center gap-2 text-base">
              <FileCheck2 className="h-5 w-5 text-primary" />
              {w.stepPrefix} 1 · {g.cardTitle}
            </CardTitle>
            <Link href="/profile" className="text-xs font-semibold text-primary hover:underline">
              {g.editProfileLink}
            </Link>
          </div>
          <p className="text-xs text-text-secondary">{g.cardSubtitle}</p>
        </CardHeader>
        <CardContent className="space-y-5">
          {isProfileLoading ? (
            <Skeleton className="h-24 w-full" />
          ) : (
            <div className="space-y-3 rounded-xl border border-border bg-surface-muted/40 p-4">
              <div className="flex flex-wrap items-center justify-between gap-3">
                <div className="flex min-w-0 items-center gap-2.5">
                  {profile ? (
                    <UserAvatar
                      src={profile.avatar_url}
                      name={profile.full_name}
                      size="sm"
                    />
                  ) : null}
                  <div className="min-w-0">
                    <p className="truncate text-sm font-bold text-foreground">
                      {profile?.full_name || "CareerOS User"}
                    </p>
                    <p className="flex items-center gap-1 text-[11px] text-text-secondary">
                      <ShieldCheck className="h-3.5 w-3.5 shrink-0 text-success" />
                      {g.factsTitle}
                    </p>
                  </div>
                </div>
                {taxonomyBreadcrumb ? (
                  <Badge variant="outline" className="max-w-full truncate text-[11px]">
                    {taxonomyBreadcrumb}
                  </Badge>
                ) : null}
              </div>

              <div className="flex flex-wrap gap-2">
                <Badge variant={expCount > 0 ? "success" : "outline"}>{g.expCount(expCount)}</Badge>
                <Badge variant={eduCount > 0 ? "success" : "outline"}>{g.eduCount(eduCount)}</Badge>
                <Badge variant={skillCount > 0 ? "success" : "outline"}>
                  {g.skillCount(skillCount)}
                </Badge>
                <Badge variant={certCount > 0 ? "success" : "outline"}>
                  {g.certCount(certCount)}
                </Badge>
                <Badge variant="ai" className="font-mono uppercase">
                  {outputLanguage === "vi" ? "🇻🇳 VI" : "🇬🇧 EN"}
                </Badge>
              </div>
              <p className="text-[11px] text-text-muted">{g.emptySectionsNote}</p>
            </div>
          )}

          {!isProfileLoading && !hasAnyFacts ? (
            <Alert variant="warning">
              <div className="flex flex-wrap items-center justify-between gap-3">
                <span>{g.insufficientProfile}</span>
                <Button size="sm" asChild>
                  <Link href="/profile">
                    {w.updateProfileBtn}
                    <ArrowRight className="ml-1.5 h-3.5 w-3.5" />
                  </Link>
                </Button>
              </div>
            </Alert>
          ) : null}

          <div className="grid gap-4 lg:grid-cols-12">
            <div className="space-y-1.5 lg:col-span-6">
              <Label htmlFor="gen-cv-target-role">{t.targetRoleLabel}</Label>
              <StandardizedRoleSelect
                id="gen-cv-target-role"
                value={targetRole}
                occupationCode={careerCtx?.occupation_code}
                placeholderVi="-- Chọn vị trí mục tiêu chuẩn --"
                placeholderEn="-- Select standardized target role --"
                onChange={onTargetRoleChange}
                disabled={generateMutation.isPending}
              />
            </div>

            <div className="lg:col-span-6">
              <OutputLanguageSelector
                id="gen-cv-language"
                label={g.outputLangLabel}
                value={outputLanguage}
                onChange={onOutputLanguageChange}
                disabled={generateMutation.isPending}
              />
            </div>
          </div>

          <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
            <label className="flex flex-1 cursor-pointer items-start gap-2.5 rounded-lg border border-border p-3 text-xs">
              <input
                type="checkbox"
                checked={includeAvatar}
                onChange={(e) => setIncludeAvatar(e.target.checked)}
                className="mt-0.5 h-4 w-4 rounded border-border accent-primary"
              />
              <span className="space-y-0.5">
                <span className="block font-medium text-foreground">{g.avatarToggleLabel}</span>
                <span className="block text-text-muted">{g.avatarToggleHint}</span>
              </span>
            </label>

            <Button
              type="button"
              className="w-full shrink-0 sm:w-auto"
              disabled={!hasAnyFacts || generateMutation.isPending}
              onClick={handleGenerate}
            >
              <Sparkles className="mr-2 h-4 w-4 shrink-0" />
              {g.generateCta}
            </Button>
          </div>
        </CardContent>
      </Card>

      {generateMutation.isPending ? (
        <AiProgressStepper title={g.stepperTitle} steps={g.steps} />
      ) : generated ? (
        <AtsCvPreviewCard
          result={generated}
          avatarUrl={profile?.avatar_url}
          isScoring={isScoring}
          onScoreNow={onContinueToStep2}
        />
      ) : null}
    </div>
  );
}
