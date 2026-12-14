"use client";

import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { toast } from "sonner";
import { PROFILE_QUERY_KEY } from "@/features/profile/hooks/use-profile";
import { SUBSCRIPTION_STATUS_QUERY_KEY } from "@/features/subscription/hooks/use-subscription";
import { ApiClientError } from "@/lib/api-client";
import { getResumeDict, useI18n } from "@/lib/i18n";
import {
  analyzeResumeRequest,
  fetchResumeDetail,
  fetchResumeJdMatches,
  fetchResumesList,
  generateResumeFromProfileRequest,
  matchResumeWithJdRequest,
  syncJdSuggestionRequest,
  uploadResumeFile,
} from "../api";

export const RESUMES_QUERY_KEY = ["resumes"] as const;
export const resumeJdMatchesQueryKey = (resumeId: string | null) =>
  ["resume-jd-matches", resumeId] as const;

export function useResumesQuery() {
  return useQuery({
    queryKey: RESUMES_QUERY_KEY,
    queryFn: fetchResumesList,
  });
}

export function useResumeDetailQuery(resumeId: string | null) {
  return useQuery({
    queryKey: ["resume-detail", resumeId],
    queryFn: () => fetchResumeDetail(resumeId as string),
    enabled: Boolean(resumeId),
  });
}

export function useUploadResumeMutation() {
  const queryClient = useQueryClient();
  const { locale } = useI18n();
  const t = getResumeDict(locale).toasts;

  return useMutation({
    mutationFn: uploadResumeFile,
    onSuccess: (data) => {
      void queryClient.invalidateQueries({ queryKey: RESUMES_QUERY_KEY });
      toast.success(t.uploadSuccess(data.file_name));
    },
    onError: (error) => {
      const msg = error instanceof ApiClientError ? error.message : t.uploadError;
      toast.error(msg, { duration: 6000 });
    },
  });
}

export function useAnalyzeResumeMutation() {
  const queryClient = useQueryClient();
  const { locale } = useI18n();
  const t = getResumeDict(locale).toasts;

  return useMutation({
    mutationFn: analyzeResumeRequest,
    onSuccess: (data) => {
      void queryClient.invalidateQueries({ queryKey: RESUMES_QUERY_KEY });
      void queryClient.invalidateQueries({ queryKey: ["resume-detail", data.resume_id] });
      void queryClient.invalidateQueries({ queryKey: SUBSCRIPTION_STATUS_QUERY_KEY });
      toast.success(t.analyzeSuccess(data.ats_score));
    },
    onError: (error) => {
      if (error instanceof ApiClientError && error.status === 402) {
        return;
      }
      const msg = error instanceof ApiClientError ? error.message : t.analyzeError;
      toast.error(msg, { duration: 6000 });
    },
  });
}

export function useGenerateResumeFromProfileMutation() {
  const queryClient = useQueryClient();
  const { locale } = useI18n();
  const t = getResumeDict(locale).toasts;

  return useMutation({
    mutationFn: generateResumeFromProfileRequest,
    onSuccess: (data) => {
      void queryClient.invalidateQueries({ queryKey: RESUMES_QUERY_KEY });
      void queryClient.invalidateQueries({ queryKey: SUBSCRIPTION_STATUS_QUERY_KEY });
      toast.success(t.generateCvSuccess(data.file_name));
    },
    onError: (error) => {
      if (error instanceof ApiClientError && error.status === 402) {
        return;
      }
      const msg = error instanceof ApiClientError ? error.message : t.generateCvError;
      toast.error(msg, { duration: 6000 });
    },
  });
}

export function useMatchResumeJdMutation() {
  const queryClient = useQueryClient();
  const { locale } = useI18n();
  const t = getResumeDict(locale).toasts;

  return useMutation({
    mutationFn: matchResumeWithJdRequest,
    onSuccess: (data) => {
      void queryClient.invalidateQueries({ queryKey: SUBSCRIPTION_STATUS_QUERY_KEY });
      void queryClient.invalidateQueries({ queryKey: resumeJdMatchesQueryKey(data.resume_id) });
      toast.success(t.jdMatchSuccess(data.match_score));
    },
    onError: (error) => {
      if (error instanceof ApiClientError && error.status === 402) {
        return;
      }
      const msg = error instanceof ApiClientError ? error.message : t.jdMatchError;
      toast.error(msg, { duration: 6000 });
    },
  });
}

export function useResumeJdMatchesQuery(resumeId: string | null) {
  return useQuery({
    queryKey: resumeJdMatchesQueryKey(resumeId),
    queryFn: () => fetchResumeJdMatches(resumeId as string),
    enabled: Boolean(resumeId),
  });
}

export function useSyncJdSuggestionMutation(resumeId: string | null) {
  const queryClient = useQueryClient();
  const { locale } = useI18n();
  const t = getResumeDict(locale).jdMatch;

  return useMutation({
    mutationFn: syncJdSuggestionRequest,
    onSuccess: (data) => {
      void queryClient.invalidateQueries({ queryKey: PROFILE_QUERY_KEY });
      void queryClient.invalidateQueries({ queryKey: ["analytics-overview"] });
      void queryClient.invalidateQueries({ queryKey: resumeJdMatchesQueryKey(resumeId) });
      const targetDisplay =
        data.target_section === "summary" ? t.summaryTargetLabel : data.target_label;
      toast.success(t.syncSuccessToast(targetDisplay));
    },
    onError: (error) => {
      const msg = error instanceof ApiClientError ? error.message : t.syncErrorToast;
      toast.error(msg, { duration: 6000 });
    },
  });
}
