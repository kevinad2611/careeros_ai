"use client";

import { useCallback, useEffect, useMemo, useRef, useState } from "react";
import { getProfileDict, useI18n } from "@/lib/i18n";
import {
  profileFormSchema,
  validateProfileStep,
  type ProfileFormData,
  type ProfileResponse,
  type ProfileStepId,
} from "../schemas";
import { useUpdateUserProfileMutation, useUserProfileQuery } from "./use-profile";

export const PROFILE_STEP_ORDER: readonly ProfileStepId[] = [
  "personal",
  "experiences",
  "educations",
  "skills",
  "certifications",
] as const;

export const PROFILE_STEP_WEIGHTS: Record<ProfileStepId, number> = {
  personal: 30,
  experiences: 25,
  educations: 15,
  skills: 20,
  certifications: 10,
};

export type StepVisualStatus = "completed" | "active" | "skipped" | "locked" | "pending";

const EMPTY_FORM: ProfileFormData = {
  full_name: "",
  title: null,
  user_class: "engineer",
  current_role: null,
  target_role: null,
  location: null,
  bio: null,
  linkedin_url: null,
  github_url: null,
  industry_group_code: null,
  industry_sector_code: null,
  specialization_code: null,
  permanent_province_code: null,
  permanent_ward_code: null,
  permanent_street: null,
  same_as_permanent_address: false,
  temporary_province_code: null,
  temporary_ward_code: null,
  temporary_street: null,
  preferred_industrial_zone_code: null,
  commute_radius_km: 15,
  open_to_work: false,
  pdpl_recruitment_consent: false,
  experiences: [],
  educations: [],
  skills: [],
  certifications: [],
};

const DRAFT_STORAGE_KEY = "careeros_profile_draft_v1";
const ONBOARDED_STORAGE_KEY = "careeros_profile_onboarded_v1";

interface StoredDraft {
  savedAt: string;
  data: ProfileFormData;
}

function stripResponseMeta(res: ProfileResponse): ProfileFormData {
  const { completeness_score: _s, avatar_url: _a, pdpl_consent_at: _p, ...rest } = res;
  void _s;
  void _a;
  void _p;
  return rest;
}

function computeStepEarnedScore(stepId: ProfileStepId, data: ProfileFormData): number {
  if (stepId === "personal") {
    let pts = 0;
    if (data.full_name.trim()) pts += 10;
    if (data.industry_group_code?.trim()) pts += 5;
    if (data.title?.trim()) pts += 5;
    if (data.current_role?.trim()) pts += 5;
    if (data.target_role?.trim()) pts += 5;
    if (data.bio?.trim()) pts += 5;
    return Math.min(pts, 30);
  }
  if (stepId === "experiences") return data.experiences.length > 0 ? 25 : 0;
  if (stepId === "educations") return data.educations.length > 0 ? 15 : 0;
  if (stepId === "skills") return data.skills.length > 0 ? 20 : 0;
  return data.certifications.length > 0 ? 10 : 0;
}

function getStepSlice(stepId: ProfileStepId, data: ProfileFormData): unknown {
  if (stepId === "personal") {
    return {
      full_name: data.full_name,
      title: data.title ?? null,
      user_class: data.user_class,
      current_role: data.current_role ?? null,
      target_role: data.target_role ?? null,
      location: data.location ?? null,
      bio: data.bio ?? null,
      linkedin_url: data.linkedin_url ?? null,
      github_url: data.github_url ?? null,
      industry_group_code: data.industry_group_code ?? null,
      industry_sector_code: data.industry_sector_code ?? null,
      specialization_code: data.specialization_code ?? null,
      permanent_province_code: data.permanent_province_code ?? null,
      permanent_ward_code: data.permanent_ward_code ?? null,
      permanent_street: data.permanent_street ?? null,
      same_as_permanent_address: Boolean(data.same_as_permanent_address),
      temporary_province_code: data.temporary_province_code ?? null,
      temporary_ward_code: data.temporary_ward_code ?? null,
      temporary_street: data.temporary_street ?? null,
      preferred_industrial_zone_code: data.preferred_industrial_zone_code ?? null,
      commute_radius_km: data.commute_radius_km ?? 15,
      open_to_work: Boolean(data.open_to_work),
      pdpl_recruitment_consent: Boolean(data.pdpl_recruitment_consent),
    };
  }
  if (stepId === "experiences") return data.experiences;
  if (stepId === "educations") return data.educations;
  if (stepId === "skills") return data.skills;
  return data.certifications;
}

function buildStepMergedPayload(
  stepId: ProfileStepId,
  draft: ProfileFormData,
  baseline: ProfileFormData,
): ProfileFormData {
  if (stepId === "personal") {
    return {
      ...baseline,
      full_name: draft.full_name,
      title: draft.title,
      user_class: draft.user_class,
      current_role: draft.current_role,
      target_role: draft.target_role,
      location: draft.location,
      bio: draft.bio,
      linkedin_url: draft.linkedin_url,
      github_url: draft.github_url,
      industry_group_code: draft.industry_group_code,
      industry_sector_code: draft.industry_sector_code,
      specialization_code: draft.specialization_code,
      permanent_province_code: draft.permanent_province_code ?? null,
      permanent_ward_code: draft.permanent_ward_code ?? null,
      permanent_street: draft.permanent_street ?? null,
      same_as_permanent_address: Boolean(draft.same_as_permanent_address),
      temporary_province_code: draft.temporary_province_code ?? null,
      temporary_ward_code: draft.temporary_ward_code ?? null,
      temporary_street: draft.temporary_street ?? null,
      preferred_industrial_zone_code: draft.preferred_industrial_zone_code ?? null,
      commute_radius_km: draft.commute_radius_km ?? 15,
      open_to_work: Boolean(draft.open_to_work),
      pdpl_recruitment_consent: Boolean(draft.pdpl_recruitment_consent),
    };
  }
  if (stepId === "experiences") return { ...baseline, experiences: draft.experiences };
  if (stepId === "educations") return { ...baseline, educations: draft.educations };
  if (stepId === "skills") return { ...baseline, skills: draft.skills };
  return { ...baseline, certifications: draft.certifications };
}

function revertStepSlice(
  stepId: ProfileStepId,
  draft: ProfileFormData,
  baseline: ProfileFormData,
): ProfileFormData {
  return buildStepMergedPayload(stepId, baseline, draft);
}

export function useProfileWizard() {
  const { locale } = useI18n();
  const profileQuery = useUserProfileQuery();
  const updateMutation = useUpdateUserProfileMutation();

  const [activeStep, setActiveStep] = useState<ProfileStepId>("personal");
  const [formData, setFormData] = useState<ProfileFormData>(EMPTY_FORM);
  const [serverSnapshot, setServerSnapshot] = useState<ProfileFormData>(EMPTY_FORM);
  const [isDirty, setIsDirty] = useState(false);
  const [draftRestoredAt, setDraftRestoredAt] = useState<string | null>(null);
  const [validationError, setValidationError] = useState<string | null>(null);
  const [blockedStepMessage, setBlockedStepMessage] = useState<string | null>(null);
  const [pendingStepTarget, setPendingStepTarget] = useState<{
    stepId: ProfileStepId;
    markSkipped?: ProfileStepId;
  } | null>(null);
  const [maxUnlockedIdx, setMaxUnlockedIdx] = useState<number>(0);
  const [skippedSteps, setSkippedSteps] = useState<ProfileStepId[]>([]);
  const [wizardCompleted, setWizardCompleted] = useState(false);
  const [hasStoredOnboarded, setHasStoredOnboarded] = useState(false);
  const [positioningChangedHint, setPositioningChangedHint] = useState(false);

  const hydratedRef = useRef(false);

  // Hydrate cleanly once from server (and restore unsaved local draft if present),
  // without wiping edits during Avatar upload or background refetch.
  useEffect(() => {
    if (!profileQuery.data) return;
    const clean = stripResponseMeta(profileQuery.data);
    setServerSnapshot(clean);

    if (!hydratedRef.current) {
      hydratedRef.current = true;
      if (typeof window !== "undefined") {
        const storedOnboarded = window.localStorage.getItem(ONBOARDED_STORAGE_KEY) === "1";
        if (storedOnboarded) {
          setHasStoredOnboarded(true);
        }
        try {
          const raw = window.localStorage.getItem(DRAFT_STORAGE_KEY);
          if (raw) {
            const parsedDraft = JSON.parse(raw) as StoredDraft;
            if (parsedDraft?.data && typeof parsedDraft.data.full_name === "string") {
              setFormData(parsedDraft.data);
              setIsDirty(true);
              setDraftRestoredAt(parsedDraft.savedAt);
              return;
            }
          }
        } catch {
          window.localStorage.removeItem(DRAFT_STORAGE_KEY);
        }
      }
      setFormData(clean);
      return;
    }

    if (!isDirty) {
      setFormData(clean);
    }
  }, [profileQuery.data, isDirty]);

  // Auto-save unsaved draft to localStorage (debounced 500ms)
  useEffect(() => {
    if (!isDirty || typeof window === "undefined") return;
    const timer = window.setTimeout(() => {
      const payload: StoredDraft = {
        savedAt: new Date().toISOString(),
        data: formData,
      };
      window.localStorage.setItem(DRAFT_STORAGE_KEY, JSON.stringify(payload));
    }, 500);
    return () => window.clearTimeout(timer);
  }, [formData, isDirty]);

  const hasSecondaryData =
    serverSnapshot.experiences.length > 0 ||
    serverSnapshot.educations.length > 0 ||
    serverSnapshot.skills.length > 0 ||
    serverSnapshot.certifications.length > 0;

  const hasValidFoundation = serverSnapshot.full_name.trim().length >= 2;

  // Strict Sequential Locking:
  // - Brand-new users (no secondary data & not yet finished 5-step onboarding) stay in
  //   Guided Onboarding Mode strictly step-by-step (1 -> 2 -> 3 -> 4 -> 5).
  // - Completing Step 1 alone ONLY unlocks Step 2 (maxUnlockedIdx = 1), NEVER jumping to Step 5.
  // - Existing established users (with foundation + secondary data) or users who finished Step 5
  //   unlock Free-Edit Mode across all 5 steps.
  const isFreeEditMode =
    (hasValidFoundation && hasSecondaryData) || wizardCompleted || hasStoredOnboarded;

  const activeStepIndex = PROFILE_STEP_ORDER.indexOf(activeStep);

  const isCurrentStepDirty = useMemo(() => {
    return (
      JSON.stringify(getStepSlice(activeStep, formData)) !==
      JSON.stringify(getStepSlice(activeStep, serverSnapshot))
    );
  }, [activeStep, formData, serverSnapshot]);

  // Keep Stepper scores 1:1 synchronized with serverSnapshot so their sum always matches
  // the top Profile Completeness (%) progress bar.
  const stepStatuses = useMemo(
    () =>
      PROFILE_STEP_ORDER.map((id, idx) => {
        const earned = computeStepEarnedScore(id, serverSnapshot);
        const weight = PROFILE_STEP_WEIGHTS[id];
        const locked = !isFreeEditMode && idx > maxUnlockedIdx;
        const complete = earned >= weight;
        const skipped = !complete && skippedSteps.includes(id);
        const isActive = id === activeStep;

        let status: StepVisualStatus = "pending";
        if (locked) status = "locked";
        else if (isActive) status = "active";
        else if (complete) status = "completed";
        else if (skipped) status = "skipped";

        return {
          id,
          index: idx,
          weight,
          earned,
          complete,
          skipped,
          hasPartial: earned > 0 && earned < weight,
          locked,
          hasUnsavedChanges: isActive && isCurrentStepDirty,
          status,
        };
      }),
    [
      activeStep,
      isCurrentStepDirty,
      isFreeEditMode,
      maxUnlockedIdx,
      serverSnapshot,
      skippedSteps,
    ],
  );

  const updateForm = useCallback((patch: Partial<ProfileFormData>) => {
    setValidationError(null);
    setBlockedStepMessage(null);
    setPendingStepTarget(null);
    setFormData((prev) => ({ ...prev, ...patch }));
    setIsDirty(true);
  }, []);

  const clearLocalDraft = useCallback(() => {
    if (typeof window !== "undefined") {
      window.localStorage.removeItem(DRAFT_STORAGE_KEY);
    }
    setDraftRestoredAt(null);
  }, []);

  const discardDraft = useCallback(() => {
    clearLocalDraft();
    setFormData(serverSnapshot);
    setIsDirty(false);
    setValidationError(null);
    setPendingStepTarget(null);
  }, [clearLocalDraft, serverSnapshot]);

  const markOnboardingComplete = useCallback(() => {
    setWizardCompleted(true);
    setHasStoredOnboarded(true);
    setMaxUnlockedIdx(PROFILE_STEP_ORDER.length - 1);
    if (typeof window !== "undefined") {
      window.localStorage.setItem(ONBOARDED_STORAGE_KEY, "1");
    }
  }, []);

  const selectStep = useCallback(
    (stepId: ProfileStepId) => {
      if (stepId === activeStep) return;
      const targetIdx = PROFILE_STEP_ORDER.indexOf(stepId);
      const t = getProfileDict(locale);

      if (!isFreeEditMode && targetIdx > maxUnlockedIdx) {
        const prereqId = PROFILE_STEP_ORDER[maxUnlockedIdx] ?? "personal";
        setValidationError(null);
        setPendingStepTarget(null);
        setBlockedStepMessage(
          t.wizard.lockedReason(
            targetIdx + 1,
            t.tabs[stepId],
            maxUnlockedIdx + 1,
            t.tabs[prereqId],
          ),
        );
        return;
      }

      setBlockedStepMessage(null);
      if (isCurrentStepDirty) {
        setPendingStepTarget({ stepId });
        return;
      }

      setValidationError(null);
      setPendingStepTarget(null);
      setActiveStep(stepId);
    },
    [activeStep, isCurrentStepDirty, isFreeEditMode, locale, maxUnlockedIdx],
  );

  const persistCurrentStep = useCallback(
    async (advance: boolean, explicitNextStep?: ProfileStepId) => {
      setValidationError(null);
      setBlockedStepMessage(null);
      const requirePositioning = !isFreeEditMode && activeStep === "personal";
      const check = validateProfileStep(activeStep, formData, locale, { requirePositioning });
      if (!check.valid) {
        setValidationError(check.error);
        return false;
      }

      // Safely merge current step edits onto last valid server snapshot so unfinished data
      // on another step never triggers 422 and never wipes existing records.
      const merged = buildStepMergedPayload(activeStep, formData, serverSnapshot);
      const parsed = profileFormSchema.safeParse(merged);
      if (!parsed.success) {
        setValidationError(parsed.error.issues[0]?.message ?? "Invalid profile data.");
        return false;
      }

      const prevGroup = serverSnapshot.industry_group_code;
      const prevTarget = serverSnapshot.target_role;

      try {
        const updated = await updateMutation.mutateAsync(parsed.data);
        const nextClean = stripResponseMeta(updated);
        setServerSnapshot(nextClean);
        setFormData(nextClean);
        setIsDirty(false);
        setPendingStepTarget(null);
        clearLocalDraft();

        // If user saved data for a previously skipped step, clear its skipped marker.
        if (computeStepEarnedScore(activeStep, nextClean) > 0) {
          setSkippedSteps((prev) => prev.filter((id) => id !== activeStep));
        }

        // BR-03: Remind user to review Step 4 Skills whenever Industry Taxonomy or Target Role changes.
        if (
          activeStep === "personal" &&
          (prevGroup !== nextClean.industry_group_code || prevTarget !== nextClean.target_role)
        ) {
          setPositioningChangedHint(true);
        }

        if (explicitNextStep) {
          setActiveStep(explicitNextStep);
        } else if (advance) {
          if (activeStepIndex < PROFILE_STEP_ORDER.length - 1) {
            const nextIdx = activeStepIndex + 1;
            setMaxUnlockedIdx((prev) => Math.max(prev, nextIdx));
            setActiveStep(PROFILE_STEP_ORDER[nextIdx] ?? "personal");
          } else {
            markOnboardingComplete();
          }
        }
        return true;
      } catch {
        // Error toast handled in useUpdateUserProfileMutation; keep local draft intact for retry.
        return false;
      }
    },
    [
      activeStep,
      activeStepIndex,
      clearLocalDraft,
      formData,
      isFreeEditMode,
      locale,
      markOnboardingComplete,
      serverSnapshot,
      updateMutation,
    ],
  );

  const skipCurrentStep = useCallback(() => {
    if (activeStep === "personal" || activeStepIndex >= PROFILE_STEP_ORDER.length - 1) return;
    const nextIdx = activeStepIndex + 1;
    const nextStepId = PROFILE_STEP_ORDER[nextIdx] ?? "personal";
    setBlockedStepMessage(null);

    if (isCurrentStepDirty) {
      setPendingStepTarget({ stepId: nextStepId, markSkipped: activeStep });
      return;
    }

    setValidationError(null);
    if (computeStepEarnedScore(activeStep, serverSnapshot) === 0) {
      setSkippedSteps((prev) => (prev.includes(activeStep) ? prev : [...prev, activeStep]));
    }
    setMaxUnlockedIdx((prev) => Math.max(prev, nextIdx));
    setActiveStep(nextStepId);
  }, [activeStep, activeStepIndex, isCurrentStepDirty, serverSnapshot]);

  const goBack = useCallback(() => {
    if (activeStepIndex <= 0) return;
    const prevStepId = PROFILE_STEP_ORDER[activeStepIndex - 1] ?? "personal";
    setBlockedStepMessage(null);
    if (isCurrentStepDirty) {
      setPendingStepTarget({ stepId: prevStepId });
      return;
    }
    setValidationError(null);
    setActiveStep(prevStepId);
  }, [activeStepIndex, isCurrentStepDirty]);

  const confirmSaveAndNavigate = useCallback(async () => {
    if (!pendingStepTarget) return;
    const targetStep = pendingStepTarget.stepId;
    const targetIdx = PROFILE_STEP_ORDER.indexOf(targetStep);
    const ok = await persistCurrentStep(false, targetStep);
    if (ok && targetIdx >= 0) {
      setMaxUnlockedIdx((prev) => Math.max(prev, targetIdx));
    }
  }, [pendingStepTarget, persistCurrentStep]);

  const confirmDiscardAndNavigate = useCallback(() => {
    if (!pendingStepTarget) return;
    const { stepId: targetStep, markSkipped } = pendingStepTarget;
    const targetIdx = PROFILE_STEP_ORDER.indexOf(targetStep);
    const reverted = revertStepSlice(activeStep, formData, serverSnapshot);
    setFormData(reverted);
    const stillDirty =
      JSON.stringify(reverted) !== JSON.stringify(serverSnapshot);
    setIsDirty(stillDirty);
    if (!stillDirty) {
      clearLocalDraft();
    }
    if (markSkipped && computeStepEarnedScore(markSkipped, serverSnapshot) === 0) {
      setSkippedSteps((prev) => (prev.includes(markSkipped) ? prev : [...prev, markSkipped]));
    }
    if (targetIdx >= 0) {
      setMaxUnlockedIdx((prev) => Math.max(prev, targetIdx));
    }
    setValidationError(null);
    setPendingStepTarget(null);
    setActiveStep(targetStep);
  }, [activeStep, clearLocalDraft, formData, pendingStepTarget, serverSnapshot]);

  const cancelPendingNavigation = useCallback(() => {
    setPendingStepTarget(null);
  }, []);

  return {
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
    dismissBlockedMessage: () => setBlockedStepMessage(null),
    dismissPositioningHint: () => setPositioningChangedHint(false),
    dismissCompletionBanner: () => setWizardCompleted(false),
  };
}
