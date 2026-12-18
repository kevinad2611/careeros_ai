"use client";

import {
  ArrowRight,
  FileCheck2,
  FileSearch,
  FileText,
  Mail,
  Sparkles,
  Upload,
} from "lucide-react";
import Link from "next/link";
import { useSearchParams } from "next/navigation";
import { useEffect, useMemo, useRef, useState } from "react";
import { AiProgressStepper } from "@/components/shared/AiProgressStepper";
import { EmptyState } from "@/components/shared/EmptyState";
import { OutputLanguageSelector } from "@/components/shared/OutputLanguageSelector";
import { QuotaBanner } from "@/components/shared/QuotaBanner";
import { UpgradePaywallModal } from "@/components/shared/UpgradePaywallModal";
import { UserAvatar } from "@/components/shared/UserAvatar";
import { Alert } from "@/components/ui/alert";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Skeleton } from "@/components/ui/skeleton";
import { useUserProfileQuery } from "@/features/profile/hooks/use-profile";
import { getTaxonomyBreadcrumb } from "@/features/profile/taxonomy";
import { useSubscriptionStatusQuery } from "@/features/subscription/hooks/use-subscription";
import { ApiClientError } from "@/lib/api-client";
import { getCommonDict, getResumeDict, useI18n, type Locale } from "@/lib/i18n";
import { cn } from "@/lib/utils";
import {
  useAnalyzeResumeMutation,
  useResumeDetailQuery,
  useResumesQuery,
  useUploadResumeMutation,
} from "../hooks/use-resume";
import type {
  ResumeAnalysis,
  ResumeGenerateFromProfileResponse,
  ResumeJDMatchResponse,
} from "../schemas";
import { AnalysisResultsGrid } from "./AnalysisResultsGrid";
import { CoverLetterPanel } from "./CoverLetterPanel";
import { JobMatchPanel } from "./JobMatchPanel";
import { ProfileCvGeneratorPanel } from "./ProfileCvGeneratorPanel";
import {
  ResumeStepperHeader,
  type ResumeWorkflowStep,
} from "./ResumeStepperHeader";
import { ResumeUploadDropzone } from "./ResumeUploadDropzone";

function resolveInitialStep(tabParam: string | null): ResumeWorkflowStep {
  if (tabParam === "cover-letter") return "cover-letter";
  if (tabParam === "jd-match") return "jd-match";
  if (tabParam === "analyze") return "analyze";
  // Default to Step 1 (Generate ATS CV from Profile) for beginner-first guidance
  return "generate";
}

export function ResumeAnalyzerWorkspace() {
  const searchParams = useSearchParams();
  const { locale } = useI18n();
  const t = getResumeDict(locale);
  const w = t.workflow;
  const outLang = getCommonDict(locale).outputLanguage;
  const dateLocale = locale === "vi" ? "vi-VN" : "en-US";

  const profileQuery = useUserProfileQuery();
  const resumesQuery = useResumesQuery();
  const subQuery = useSubscriptionStatusQuery();
  const uploadMutation = useUploadResumeMutation();
  const analyzeMutation = useAnalyzeResumeMutation();

  const [activeStep, setActiveStep] = useState<ResumeWorkflowStep>(() =>
    resolveInitialStep(searchParams.get("tab")),
  );

  // Shared Context Carry-Over across all 4 steps (preserved on step switch & VI/EN toggle)
  const [selectedResumeId, setSelectedResumeId] = useState<string | null>(null);
  const [targetRole, setTargetRole] = useState("");
  const [outputLanguage, setOutputLanguage] = useState<Locale>(locale);
  const hasManualOutputLangRef = useRef(false);
  const hasSeededRoleRef = useRef(false);

  const [jdText, setJdText] = useState("");
  const [companyName, setCompanyName] = useState("");
  const [generatedCv, setGeneratedCv] = useState<ResumeGenerateFromProfileResponse | null>(null);
  const [activeAnalysis, setActiveAnalysis] = useState<ResumeAnalysis | null>(null);
  const [jdMatchResult, setJdMatchResult] = useState<ResumeJDMatchResponse | null>(null);

  const [paywallOpen, setPaywallOpen] = useState(false);
  const [paywallReason, setPaywallReason] = useState<string | undefined>(undefined);

  // Keep outputLanguage synced with UI locale ONLY if user has not manually chosen one
  useEffect(() => {
    if (!hasManualOutputLangRef.current) {
      setOutputLanguage(locale);
    }
  }, [locale]);

  // Seed targetRole once from Profile without overwriting user edits
  useEffect(() => {
    if (!hasSeededRoleRef.current && profileQuery.data?.target_role) {
      hasSeededRoleRef.current = true;
      setTargetRole(profileQuery.data.target_role);
    }
  }, [profileQuery.data?.target_role]);

  // Auto-select latest resume if none is selected yet
  const resumes = useMemo(() => resumesQuery.data ?? [], [resumesQuery.data]);
  useEffect(() => {
    if (!selectedResumeId && resumes.length > 0 && resumes[0]) {
      setSelectedResumeId(resumes[0].resume_id);
    }
  }, [resumes, selectedResumeId]);

  const detailQuery = useResumeDetailQuery(selectedResumeId);
  const displayedAnalysis = activeAnalysis ?? detailQuery.data?.latest_analysis ?? null;
  const selectedResumeItem =
    resumes.find((r) => r.resume_id === selectedResumeId) ?? null;

  const taxonomyBreadcrumb = getTaxonomyBreadcrumb(
    profileQuery.data?.industry_group_code,
    profileQuery.data?.industry_sector_code,
    profileQuery.data?.specialization_code,
    locale,
  );

  function handleOutputLanguageChange(lang: Locale) {
    hasManualOutputLangRef.current = true;
    setOutputLanguage(lang);
  }

  function handleQuotaExceeded(reason?: string) {
    setPaywallReason(reason);
    setPaywallOpen(true);
  }

  async function handleFileSelected(file: File) {
    try {
      const uploaded = await uploadMutation.mutateAsync(file);
      setSelectedResumeId(uploaded.resume_id);
      setActiveAnalysis(null);
    } catch {
      // Handled by useUploadResumeMutation onError toast.
    }
  }

  async function handleAnalyze(resumeId: string, langOverride?: Locale) {
    try {
      const result = await analyzeMutation.mutateAsync({
        resume_id: resumeId,
        target_role: targetRole.trim() || undefined,
        language: langOverride ?? outputLanguage,
      });
      setActiveAnalysis(result);
    } catch (error) {
      if (error instanceof ApiClientError && error.status === 402) {
        handleQuotaExceeded(error.message);
      }
    }
  }

  function handleCvGenerated(res: ResumeGenerateFromProfileResponse) {
    setGeneratedCv(res);
    setSelectedResumeId(res.resume_id);
    setActiveAnalysis(null);
  }

  function handleContinueToStep2FromGenerated(resumeId: string, lang: Locale) {
    setSelectedResumeId(resumeId);
    handleOutputLanguageChange(lang);
    setActiveAnalysis(null);
    setActiveStep("analyze");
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

      <ResumeStepperHeader
        activeStep={activeStep}
        hasAnyResume={resumes.length > 0}
        hasGeneratedInSession={Boolean(generatedCv)}
        hasAnalyzed={Boolean(displayedAnalysis)}
        hasJdMatched={Boolean(jdMatchResult)}
        selectedResumeName={selectedResumeItem?.file_name ?? generatedCv?.file_name ?? null}
        onSelectStep={setActiveStep}
      />

      {activeStep === "generate" ? (
        <ProfileCvGeneratorPanel
          profile={profileQuery.data}
          isProfileLoading={profileQuery.isLoading}
          isScoring={analyzeMutation.isPending}
          targetRole={targetRole}
          onTargetRoleChange={setTargetRole}
          outputLanguage={outputLanguage}
          onOutputLanguageChange={handleOutputLanguageChange}
          generated={generatedCv}
          onGenerated={handleCvGenerated}
          onContinueToStep2={handleContinueToStep2FromGenerated}
          onQuotaExceeded={handleQuotaExceeded}
        />
      ) : activeStep === "jd-match" ? (
        <JobMatchPanel
          resumes={resumes}
          profile={profileQuery.data}
          selectedResumeId={selectedResumeId ?? ""}
          onSelectResumeId={(id) => setSelectedResumeId(id || null)}
          jobTitle={targetRole}
          onJobTitleChange={setTargetRole}
          jobDescription={jdText}
          onJobDescriptionChange={setJdText}
          language={outputLanguage}
          onLanguageChange={handleOutputLanguageChange}
          result={jdMatchResult}
          onResult={setJdMatchResult}
          onGoToStep1={() => setActiveStep("generate")}
          onGoToStep2={() => setActiveStep("analyze")}
          onContinueToStep4={() => setActiveStep("cover-letter")}
          onQuotaExceeded={handleQuotaExceeded}
        />
      ) : activeStep === "cover-letter" ? (
        <CoverLetterPanel
          resumes={resumes}
          selectedResumeId={selectedResumeId ?? ""}
          onSelectResumeId={(id) => setSelectedResumeId(id || null)}
          companyName={companyName}
          onCompanyNameChange={setCompanyName}
          jobTitle={targetRole}
          onJobTitleChange={setTargetRole}
          jobDescription={jdText}
          onJobDescriptionChange={setJdText}
          outputLanguage={outputLanguage}
          onOutputLanguageChange={handleOutputLanguageChange}
          carriedJdFromStep3={Boolean(jdMatchResult && jdText.trim().length >= 30)}
          onQuotaExceeded={handleQuotaExceeded}
        />
      ) : (
        <>
          <Card>
            <CardHeader className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
              <CardTitle className="flex items-center gap-2 text-base">
                <Upload className="h-5 w-5 text-primary" />
                {w.stepPrefix} 2 · {t.uploadCardTitle}
              </CardTitle>
              {profileQuery.data ? (
                <div className="flex flex-wrap items-center gap-2">
                  {taxonomyBreadcrumb ? (
                    <Badge variant="outline" className="max-w-[320px] truncate text-[11px]">
                      {taxonomyBreadcrumb}
                    </Badge>
                  ) : null}
                  <Link
                    href="/profile"
                    className="flex items-center gap-2.5 rounded-full border border-border bg-surface-muted/60 py-1 pl-1 pr-3 text-xs transition-colors hover:bg-surface-muted"
                  >
                    <UserAvatar
                      src={profileQuery.data.avatar_url}
                      name={profileQuery.data.full_name}
                      size="xs"
                    />
                    <span className="font-medium text-foreground">
                      {profileQuery.data.full_name}
                    </span>
                  </Link>
                </div>
              ) : null}
            </CardHeader>
            <CardContent className="space-y-4">
              <ResumeUploadDropzone
                isUploading={uploadMutation.isPending}
                onFileSelected={handleFileSelected}
              />

              {resumes.length > 0 ? (
                <div className="space-y-1.5">
                  <Label htmlFor="step2-select-existing-cv">{w.selectExistingCvLabel}</Label>
                  <select
                    id="step2-select-existing-cv"
                    value={selectedResumeId ?? ""}
                    onChange={(e) => {
                      setSelectedResumeId(e.target.value || null);
                      setActiveAnalysis(null);
                    }}
                    className="flex h-10 w-full rounded-md border border-border bg-surface px-3 py-2 text-sm text-foreground focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-primary"
                  >
                    <option value="">{w.selectExistingCvPlaceholder}</option>
                    {resumes.map((r) => (
                      <option key={r.resume_id} value={r.resume_id}>
                        {r.file_name}
                        {typeof r.latest_ats_score === "number"
                          ? ` (ATS ${r.latest_ats_score}/100)`
                          : ""}
                      </option>
                    ))}
                  </select>
                </div>
              ) : null}

              {!selectedResumeId ? (
                <Alert variant="warning">
                  <div className="flex flex-wrap items-center justify-between gap-3">
                    <span>{w.noCvSelectedHint}</span>
                    <Button
                      type="button"
                      size="sm"
                      variant="outline"
                      onClick={() => setActiveStep("generate")}
                    >
                      <FileCheck2 className="mr-1.5 h-3.5 w-3.5" />
                      {w.goStep1Btn}
                    </Button>
                  </div>
                </Alert>
              ) : null}

              <div className="grid gap-4 lg:grid-cols-12">
                <div className="space-y-1.5 lg:col-span-5">
                  <Label htmlFor="resume-target-role">{t.targetRoleLabel}</Label>
                  <Input
                    id="resume-target-role"
                    value={targetRole}
                    onChange={(e) => setTargetRole(e.target.value)}
                    placeholder={t.targetRolePlaceholder}
                  />
                </div>
                <div className="lg:col-span-4">
                  <OutputLanguageSelector
                    id="resume-output-language"
                    label={outLang.resumeLabel}
                    value={outputLanguage}
                    onChange={handleOutputLanguageChange}
                    disabled={analyzeMutation.isPending}
                  />
                </div>
                <div className="flex items-end lg:col-span-3">
                  <Button
                    type="button"
                    className="w-full whitespace-normal text-center"
                    disabled={!selectedResumeId || analyzeMutation.isPending}
                    onClick={() => selectedResumeId && void handleAnalyze(selectedResumeId)}
                  >
                    <Sparkles className="mr-2 h-4 w-4 shrink-0" />
                    {t.analyzeCta}
                  </Button>
                </div>
              </div>
              <p className="text-xs text-text-muted">{outLang.resumeHelper}</p>
            </CardContent>
          </Card>

          {analyzeMutation.isPending ? (
            <AiProgressStepper title={t.stepperTitle} steps={t.steps} />
          ) : displayedAnalysis ? (
            <div className="space-y-5">
              <AnalysisResultsGrid analysis={displayedAnalysis} />

              <Card className="border-primary/30 bg-primary-soft/30">
                <CardContent className="flex flex-col gap-3 p-4 sm:flex-row sm:items-center sm:justify-between">
                  <p className="text-xs font-semibold text-foreground">{w.afterAtsTitle}</p>
                  <div className="flex flex-wrap gap-2">
                    <Button
                      type="button"
                      size="sm"
                      onClick={() => setActiveStep("jd-match")}
                    >
                      <FileSearch className="mr-1.5 h-3.5 w-3.5" />
                      <span>{w.continueToStep3Cta}</span>
                      <ArrowRight className="ml-1.5 h-3.5 w-3.5" />
                    </Button>
                    <Button
                      type="button"
                      size="sm"
                      variant="outline"
                      onClick={() => setActiveStep("cover-letter")}
                    >
                      <Mail className="mr-1.5 h-3.5 w-3.5" />
                      <span>{w.continueToStep4Cta}</span>
                      <ArrowRight className="ml-1.5 h-3.5 w-3.5" />
                    </Button>
                  </div>
                </CardContent>
              </Card>
            </div>
          ) : null}
        </>
      )}

      {/* Resume History — tightly connected to Steps 2, 3, and 4 */}
      <Card>
        <CardHeader>
          <CardTitle className="text-base">{t.historyTitle}</CardTitle>
        </CardHeader>
        <CardContent>
          {resumesQuery.isLoading ? (
            <div className="space-y-2">
              <Skeleton className="h-14 w-full" />
              <Skeleton className="h-14 w-full" />
            </div>
          ) : resumes.length === 0 ? (
            <EmptyState
              icon={FileText}
              title={t.emptyTitle}
              description={t.emptyDesc}
              ctaLabel={t.emptyCta}
              ctaHref="/profile"
            />
          ) : (
            <div className="space-y-2.5">
              {resumes.map((item) => {
                const isSelected = item.resume_id === selectedResumeId;
                return (
                  <div
                    key={item.resume_id}
                    className={cn(
                      "flex flex-col gap-3 rounded-lg border p-4 transition-colors sm:flex-row sm:items-center sm:justify-between",
                      isSelected
                        ? "border-primary bg-primary-soft/30"
                        : "border-border bg-surface",
                    )}
                  >
                    <div className="min-w-0">
                      <div className="flex flex-wrap items-center gap-2">
                        <p className="truncate text-sm font-semibold text-foreground">
                          {item.file_name}
                        </p>
                        {isSelected ? (
                          <Badge variant="ai" className="text-[10px]">
                            {w.historySelectedBadge}
                          </Badge>
                        ) : null}
                        {typeof item.latest_ats_score === "number" ? (
                          <Badge variant="success" className="font-mono text-[11px]">
                            ATS {item.latest_ats_score}/100
                          </Badge>
                        ) : null}
                      </div>
                      <p className="mt-0.5 font-mono text-xs text-text-secondary">
                        {(item.file_size_bytes / 1024).toFixed(1)} KB ·{" "}
                        {new Date(item.created_at).toLocaleString(dateLocale, {
                          day: "2-digit",
                          month: "2-digit",
                          year: "numeric",
                          hour: "2-digit",
                          minute: "2-digit",
                        })}
                      </p>
                    </div>

                    <div className="flex flex-wrap items-center gap-1.5">
                      <Button
                        size="sm"
                        variant="outline"
                        onClick={() => {
                          setSelectedResumeId(item.resume_id);
                          setActiveAnalysis(null);
                          setActiveStep("analyze");
                        }}
                      >
                        {t.viewAgain}
                      </Button>
                      <Button
                        size="sm"
                        disabled={analyzeMutation.isPending}
                        onClick={() => {
                          setSelectedResumeId(item.resume_id);
                          setActiveStep("analyze");
                          void handleAnalyze(item.resume_id);
                        }}
                      >
                        {t.analyzeBtn}
                      </Button>
                      <Button
                        size="sm"
                        variant="outline"
                        onClick={() => {
                          setSelectedResumeId(item.resume_id);
                          setActiveStep("jd-match");
                        }}
                      >
                        <FileSearch className="mr-1 h-3.5 w-3.5" />
                        {w.historyJdBtn}
                      </Button>
                      <Button
                        size="sm"
                        variant="outline"
                        onClick={() => {
                          setSelectedResumeId(item.resume_id);
                          setActiveStep("cover-letter");
                        }}
                      >
                        <Mail className="mr-1 h-3.5 w-3.5" />
                        {w.historyCoverBtn}
                      </Button>
                    </div>
                  </div>
                );
              })}
            </div>
          )}
        </CardContent>
      </Card>

      <UpgradePaywallModal
        open={paywallOpen}
        onClose={() => setPaywallOpen(false)}
        reason={paywallReason}
      />
    </div>
  );
}
