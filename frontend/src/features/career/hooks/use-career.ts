"use client";

import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { toast } from "sonner";
import { CAREER_CONTEXT_KEY } from "@/features/career-context/hooks";
import { SUBSCRIPTION_STATUS_QUERY_KEY } from "@/features/subscription/hooks/use-subscription";
import { ApiClientError } from "@/lib/api-client";
import { getCareerDict, useI18n } from "@/lib/i18n";
import {
  analyzeSkillGapRequest,
  draftMilestoneDeliverableRequest,
  fetchLatestCareerState,
  generateCareerRoadmap,
  toggleRoadmapMilestoneRequest,
} from "../api";

export const CAREER_STATE_QUERY_KEY = ["career-state"] as const;

export function useLatestCareerQuery() {
  return useQuery({
    queryKey: CAREER_STATE_QUERY_KEY,
    queryFn: fetchLatestCareerState,
  });
}

export function useGenerateRoadmapMutation() {
  const queryClient = useQueryClient();
  const { locale } = useI18n();
  const t = getCareerDict(locale).toasts;

  return useMutation({
    mutationFn: generateCareerRoadmap,
    onSuccess: () => {
      void queryClient.invalidateQueries({ queryKey: CAREER_STATE_QUERY_KEY });
      void queryClient.invalidateQueries({ queryKey: CAREER_CONTEXT_KEY });
      void queryClient.invalidateQueries({ queryKey: SUBSCRIPTION_STATUS_QUERY_KEY });
      toast.success(t.roadmapSuccess);
    },
    onError: (error) => {
      if (error instanceof ApiClientError && error.status === 402) return;
      const msg = error instanceof ApiClientError ? error.message : t.roadmapError;
      toast.error(msg, { duration: 6000 });
    },
  });
}

export function useAnalyzeSkillGapMutation() {
  const queryClient = useQueryClient();
  const { locale } = useI18n();
  const t = getCareerDict(locale).toasts;

  return useMutation({
    mutationFn: analyzeSkillGapRequest,
    onSuccess: () => {
      void queryClient.invalidateQueries({ queryKey: CAREER_STATE_QUERY_KEY });
      void queryClient.invalidateQueries({ queryKey: CAREER_CONTEXT_KEY });
      void queryClient.invalidateQueries({ queryKey: SUBSCRIPTION_STATUS_QUERY_KEY });
      toast.success(t.skillGapSuccess);
    },
    onError: (error) => {
      if (error instanceof ApiClientError && error.status === 402) return;
      const msg = error instanceof ApiClientError ? error.message : t.skillGapError;
      toast.error(msg, { duration: 6000 });
    },
  });
}

export function useToggleMilestoneMutation() {
  const queryClient = useQueryClient();
  const { locale } = useI18n();
  const t = getCareerDict(locale).toasts;

  return useMutation({
    mutationFn: toggleRoadmapMilestoneRequest,
    onSuccess: () => {
      void queryClient.invalidateQueries({ queryKey: CAREER_STATE_QUERY_KEY });
      void queryClient.invalidateQueries({ queryKey: CAREER_CONTEXT_KEY });
    },
    onError: (error) => {
      const msg = error instanceof ApiClientError ? error.message : t.milestoneError;
      toast.error(msg);
    },
  });
}

export function useDraftDeliverableMutation() {
  const queryClient = useQueryClient();
  const { locale } = useI18n();
  const t = getCareerDict(locale).toasts;

  return useMutation({
    mutationFn: draftMilestoneDeliverableRequest,
    onSuccess: () => {
      void queryClient.invalidateQueries({ queryKey: SUBSCRIPTION_STATUS_QUERY_KEY });
      toast.success(t.draftSuccess);
    },
    onError: (error) => {
      if (error instanceof ApiClientError && error.status === 402) return;
      const msg = error instanceof ApiClientError ? error.message : t.draftError;
      toast.error(msg, { duration: 6000 });
    },
  });
}
