import { apiRequest } from "@/lib/api-client";
import type { Locale } from "@/lib/i18n";
import {
  jdSuggestionSyncResponseSchema,
  resumeAnalysisSchema,
  resumeDetailResponseSchema,
  resumeGenerateFromProfileSchema,
  resumeJdMatchListSchema,
  resumeJdMatchSchema,
  resumeListResponseSchema,
  resumeUploadResponseSchema,
  type JDSuggestionSyncResponse,
  type JDSyncMode,
  type JDSyncSection,
  type ResumeAnalysis,
  type ResumeDetail,
  type ResumeGenerateFromProfileResponse,
  type ResumeJDMatchResponse,
  type ResumeListItem,
  type ResumeUploadResponse,
} from "./schemas";

export async function uploadResumeFile(file: File): Promise<ResumeUploadResponse> {
  const formData = new FormData();
  formData.append("file", file);
  const res = await apiRequest("/resume/upload", {
    method: "POST",
    body: formData,
    schema: resumeUploadResponseSchema,
  });
  return res.data;
}

export async function analyzeResumeRequest(input: {
  resume_id: string;
  target_role?: string;
  language?: Locale;
}): Promise<ResumeAnalysis> {
  const res = await apiRequest("/resume/analyze", {
    method: "POST",
    body: input,
    schema: resumeAnalysisSchema,
  });
  return res.data;
}

export async function generateResumeFromProfileRequest(input: {
  target_role?: string;
  language: Locale;
  include_avatar: boolean;
}): Promise<ResumeGenerateFromProfileResponse> {
  const res = await apiRequest("/resume/generate-from-profile", {
    method: "POST",
    body: {
      target_role: input.target_role?.trim() ? input.target_role.trim() : undefined,
      language: input.language,
      include_avatar: input.include_avatar,
    },
    schema: resumeGenerateFromProfileSchema,
  });
  return res.data;
}

export async function matchResumeWithJdRequest(input: {
  resume_id: string;
  job_title?: string;
  job_description: string;
  language: Locale;
}): Promise<ResumeJDMatchResponse> {
  const res = await apiRequest("/resume/match-jd", {
    method: "POST",
    body: {
      resume_id: input.resume_id,
      job_title: input.job_title?.trim() ? input.job_title.trim() : undefined,
      job_description: input.job_description.trim(),
      language: input.language,
    },
    schema: resumeJdMatchSchema,
  });
  return res.data;
}

export async function fetchResumesList(): Promise<ResumeListItem[]> {
  const res = await apiRequest("/resume", {
    method: "GET",
    schema: resumeListResponseSchema,
  });
  return res.data;
}

export async function fetchResumeDetail(resumeId: string): Promise<ResumeDetail> {
  const res = await apiRequest(`/resume/${resumeId}`, {
    method: "GET",
    schema: resumeDetailResponseSchema,
  });
  return res.data;
}

export async function fetchResumeJdMatches(resumeId: string): Promise<ResumeJDMatchResponse[]> {
  const res = await apiRequest(`/resume/${resumeId}/jd-matches`, {
    method: "GET",
    schema: resumeJdMatchListSchema,
  });
  return res.data;
}

export async function syncJdSuggestionRequest(input: {
  matchId: string;
  suggestionId: string;
  target_section: JDSyncSection;
  target_item_id?: string | null;
  mode: JDSyncMode;
}): Promise<JDSuggestionSyncResponse> {
  const res = await apiRequest(
    `/resume/jd-matches/${input.matchId}/suggestions/${input.suggestionId}/sync`,
    {
      method: "POST",
      body: {
        target_section: input.target_section,
        target_item_id: input.target_item_id ?? null,
        mode: input.mode,
      },
      schema: jdSuggestionSyncResponseSchema,
    },
  );
  return res.data;
}
