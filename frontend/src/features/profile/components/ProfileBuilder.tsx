"use client";

import {
  AlertTriangle,
  ArrowRight,
  CheckCircle2,
  Compass,
  FileText,
  Globe,
  Lock,
  RotateCcw,
  Save,
} from "lucide-react";
import Link from "next/link";
import { Alert } from "@/components/ui/alert";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent } from "@/components/ui/card";
import { Skeleton } from "@/components/ui/skeleton";
import { getProfileDict, useI18n } from "@/lib/i18n";
import { PROFILE_STEP_ORDER, useProfileWizard } from "../hooks/use-profile-wizard";
import { AvatarUploadCard } from "./AvatarUploadCard";
import { CertificationsTab } from "./CertificationsTab";
import { EducationsTab } from "./EducationsTab";
import { ExperiencesTab } from "./ExperiencesTab";
import { PersonalInfoTab } from "./PersonalInfoTab";
import { ProfileStepFooter } from "./ProfileStepFooter";
import { ProfileStepperNav } from "./ProfileStepperNav";
import { SkillsTab } from "./SkillsTab";

export function ProfileBuilder() {
  const { locale, isVi } = useI18n();
  const t = getProfileDict(locale);
  const w = t.wizard;

  const {
    profileQuery,
    updateMutation,
    activeStep,
    activeStepIndex,
    formData,
    isDirty,
    isCurrentStepDirty,
    draftRestoredAt,
    validationError,
    blockedStepMessage,
    pendingStepTarget,
    isFreeEditMode,
    wizardCompleted,
    positioningChangedHint,
    stepStatuses,
    updateForm,
    discardDraft,
    selectStep,
    persistCurrentStep,
    skipCurrentStep,
    goBack,
    confirmSaveAndNavigate,
    confirmDiscardAndNavigate,
    cancelPendingNavigation,
    dismissPositioningHint,
  } = useProfileWizard();

  if (profileQuery.isLoading) {
    return (
      <div className="space-y-4">
        <Skeleton className="h-24 w-full" />
        <Skeleton className="h-16 w-full" />
        <Skeleton className="h-80 w-full" />
      </div>
    );
  }

  if (profileQuery.isError) {
    return (
      <Alert variant="error">
        {isVi
          ? "Không thể tải hồ sơ cá nhân. Vui lòng kiểm tra kết nối và tải lại trang."
          : "Unable to load career profile. Please check your connection and reload."}
      </Alert>
    );
  }

  const completeness = profileQuery.data?.completeness_score ?? 0;
  const firstMissingStep = stepStatuses.find((s) => !s.complete && !s.locked) ?? null;
  const isRequiredStep = activeStep === "personal";

  return (
    <div className="space-y-5 pb-6">
      <AvatarUploadCard
        fullName={profileQuery.data?.full_name ?? formData.full_name}
        avatarUrl={profileQuery.data?.avatar_url}
      />

      <Card>
        <CardContent className="space-y-3 p-5">
          <div className="flex flex-wrap items-center justify-between gap-2">
            <div className="flex flex-wrap items-center gap-2">
              <span className="text-sm font-semibold text-foreground">{t.completenessLabel}</span>
              <Badge variant={isFreeEditMode ? "outline" : "ai"} className="text-[11px]">
                {isFreeEditMode ? w.freeEditBadge : w.guidedBadge}
              </Badge>
              {isDirty ? (
                <Badge variant="warning" className="text-[11px]">
                  {w.unsavedBadge}
                </Badge>
              ) : null}
            </div>
            <span className="font-mono text-base font-bold text-primary">{completeness}%</span>
          </div>

          <div
            role="progressbar"
            aria-label={`${t.completenessLabel}: ${completeness}%`}
            aria-valuenow={completeness}
            aria-valuemin={0}
            aria-valuemax={100}
            className="h-2 w-full overflow-hidden rounded-full bg-surface-muted"
          >
            <div
              className={`h-full rounded-full transition-all duration-300 ${
                completeness >= 100 ? "bg-success" : "bg-primary"
              }`}
              style={{ width: `${completeness}%` }}
            />
          </div>

          {!isFreeEditMode ? (
            <p className="text-xs text-text-secondary">{w.guidedHint}</p>
          ) : firstMissingStep && completeness < 100 ? (
            <div className="flex flex-wrap items-center justify-between gap-2 pt-0.5 text-xs">
              <span className="text-text-secondary">
                {w.missingHint(
                  t.tabs[firstMissingStep.id],
                  firstMissingStep.weight - firstMissingStep.earned,
                )}
              </span>
              {firstMissingStep.id !== activeStep ? (
                <button
                  type="button"
                  onClick={() => selectStep(firstMissingStep.id)}
                  className="inline-flex items-center gap-1 font-semibold text-primary hover:underline"
                >
                  {w.stepPrefix} {firstMissingStep.index + 1}: {t.tabs[firstMissingStep.id]}
                  <ArrowRight className="h-3 w-3" />
                </button>
              ) : null}
            </div>
          ) : null}
        </CardContent>
      </Card>

      {draftRestoredAt ? (
        <Alert variant="warning">
          <div className="flex flex-wrap items-center justify-between gap-2">
            <span>{w.draftRestoredTitle}</span>
            <Button type="button" size="sm" variant="outline" onClick={discardDraft}>
              <RotateCcw className="mr-1.5 h-3.5 w-3.5" />
              {w.draftDiscardBtn}
            </Button>
          </div>
        </Alert>
      ) : null}

      {wizardCompleted ? (
        <Card className="border-success/40 bg-success/5">
          <CardContent className="flex flex-col gap-3 p-5 sm:flex-row sm:items-center sm:justify-between">
            <div className="flex items-start gap-2.5">
              <CheckCircle2 className="mt-0.5 h-5 w-5 shrink-0 text-success" />
              <div>
                <p className="text-sm font-bold text-foreground">{w.completedTitle}</p>
                <p className="mt-0.5 text-xs text-text-secondary">{w.completedDesc}</p>
              </div>
            </div>
            <div className="flex flex-wrap gap-2">
              <Button size="sm" asChild>
                <Link href="/resume?tab=generate">
                  <FileText className="mr-1.5 h-3.5 w-3.5" />
                  {w.ctaResume}
                </Link>
              </Button>
              <Button size="sm" variant="outline" asChild>
                <Link href="/career">
                  <Compass className="mr-1.5 h-3.5 w-3.5" />
                  {w.ctaCareer}
                </Link>
              </Button>
              <Button size="sm" variant="outline" asChild>
                <Link href="/portfolio">
                  <Globe className="mr-1.5 h-3.5 w-3.5" />
                  {w.ctaPortfolio}
                </Link>
              </Button>
            </div>
          </CardContent>
        </Card>
      ) : null}

      <ProfileStepperNav
        steps={stepStatuses}
        activeStep={activeStep}
        onSelectStep={selectStep}
      />

      {blockedStepMessage ? (
        <Alert variant="warning">
          <div className="flex items-start gap-2">
            <Lock className="mt-0.5 h-4 w-4 shrink-0" />
            <span>{blockedStepMessage}</span>
          </div>
        </Alert>
      ) : null}

      {pendingStepTarget ? (
        <Alert variant="warning">
          <div className="space-y-2.5">
            <div className="flex items-start gap-2">
              <AlertTriangle className="mt-0.5 h-4 w-4 shrink-0" />
              <span className="font-medium">
                {w.unsavedGuardTitle(t.tabs[pendingStepTarget.stepId])}
              </span>
            </div>
            <div className="flex flex-wrap gap-2">
              <Button
                type="button"
                size="sm"
                disabled={updateMutation.isPending}
                onClick={() => void confirmSaveAndNavigate()}
              >
                <Save className="mr-1.5 h-3.5 w-3.5" />
                {w.unsavedSaveAndGo}
              </Button>
              <Button
                type="button"
                size="sm"
                variant="outline"
                disabled={updateMutation.isPending}
                onClick={confirmDiscardAndNavigate}
              >
                {w.unsavedDiscardAndGo}
              </Button>
              <Button
                type="button"
                size="sm"
                variant="ghost"
                disabled={updateMutation.isPending}
                onClick={cancelPendingNavigation}
              >
                {w.unsavedStay}
              </Button>
            </div>
          </div>
        </Alert>
      ) : null}

      {validationError ? <Alert variant="error">{validationError}</Alert> : null}

      <Card>
        <CardContent className="space-y-6 p-5 sm:p-6">
          <div className="space-y-1 border-b border-border pb-4">
            <div className="flex flex-wrap items-center gap-2">
              <span className="font-mono text-xs font-semibold uppercase tracking-wide text-primary">
                {w.stepOf(activeStepIndex + 1, PROFILE_STEP_ORDER.length)}
              </span>
              <span className="text-text-muted">·</span>
              <h2 className="text-base font-bold text-foreground">{t.tabs[activeStep]}</h2>
              <Badge variant={isRequiredStep ? "ai" : "outline"} className="text-[11px]">
                {isRequiredStep ? w.requiredTag : w.optionalTag}
              </Badge>
            </div>
            <p className="text-xs text-text-secondary">{w.stepGuides[activeStep]}</p>
          </div>

          {activeStep === "personal" ? (
            <PersonalInfoTab
              data={formData}
              onChange={updateForm}
              requirePositioning={!isFreeEditMode}
              openToWorkLocked={Boolean(profileQuery.data?.open_to_work_locked)}
              openToWorkLockCompany={profileQuery.data?.open_to_work_lock_company ?? null}
              openToWorkLockStartDate={profileQuery.data?.open_to_work_lock_start_date ?? null}
              onJumpToExperiences={() => selectStep("experiences")}
            />
          ) : null}
          {activeStep === "experiences" ? (
            <ExperiencesTab
              items={formData.experiences}
              onChange={(experiences) => updateForm({ experiences })}
            />
          ) : null}
          {activeStep === "educations" ? (
            <EducationsTab
              items={formData.educations}
              onChange={(educations) => updateForm({ educations })}
            />
          ) : null}
          {activeStep === "skills" ? (
            <SkillsTab
              items={formData.skills}
              onChange={(skills) => updateForm({ skills })}
              industryGroupCode={formData.industry_group_code}
              showPositioningHint={positioningChangedHint}
              onDismissHint={dismissPositioningHint}
            />
          ) : null}
          {activeStep === "certifications" ? (
            <CertificationsTab
              items={formData.certifications}
              onChange={(certifications) => updateForm({ certifications })}
            />
          ) : null}

          <ProfileStepFooter
            stepIndex={activeStepIndex}
            totalSteps={PROFILE_STEP_ORDER.length}
            isSaving={updateMutation.isPending}
            isDirty={isCurrentStepDirty}
            isFreeEditMode={isFreeEditMode}
            onBack={goBack}
            onSkip={skipCurrentStep}
            onSaveOnly={() => void persistCurrentStep(false)}
            onSaveAndContinue={() => void persistCurrentStep(true)}
          />
        </CardContent>
      </Card>
    </div>
  );
}
