"use client";

import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { z } from "zod";
import { apiRequest } from "@/lib/api-client";

export const careerPathSuggestionSchema = z.object({
  from_label: z.string(),
  to_label: z.string(),
  edge_type: z.string(),
  min_months: z.number(),
});

export const regulatoryRuleSummarySchema = z.object({
  rule_code: z.string(),
  title_vi: z.string(),
  title_en: z.string(),
  authority: z.string(),
  is_mandatory: z.boolean(),
  verification_status: z.string(),
});

export const salaryBenchmarkSummarySchema = z.object({
  role_title: z.string(),
  level: z.string(),
  location: z.string(),
  p25_vnd: z.number(),
  p50_vnd: z.number(),
  p75_vnd: z.number(),
  source_name: z.string().nullable().optional(),
  verification_status: z.string(),
});

export const skillGapSummarySchema = z.object({
  skill_name: z.string(),
  priority: z.string(),
  current_level: z.string().nullable().optional(),
  target_level: z.string().nullable().optional(),
});

export const userCareerContextSchema = z.object({
  full_name: z.string(),
  industry_group_code: z.string().nullable().optional(),
  industry_sector_code: z.string().nullable().optional(),
  specialization_code: z.string().nullable().optional(),
  current_role: z.string().nullable().optional(),
  target_role: z.string().nullable().optional(),
  career_goal_intent: z.string().nullable().optional(),
  raw_location: z.string().nullable().optional(),
  normalized_market_region: z.string(),

  occupation_id: z.string().nullable().optional(),
  occupation_code: z.string().nullable().optional(),
  occupation_name_vi: z.string().nullable().optional(),
  occupation_name_en: z.string().nullable().optional(),
  occupation_is_regulated: z.boolean(),
  occupation_explicitly_set: z.boolean(),
  job_level_id: z.string().nullable().optional(),
  job_level_code: z.string(),
  job_level_name_vi: z.string(),
  job_level_name_en: z.string(),
  inferred_interview_level: z.string(),
  inferred_salary_level: z.string(),

  is_tech_industry: z.boolean(),
  show_github_field: z.boolean(),
  interview_technical_label_vi: z.string(),
  interview_technical_label_en: z.string(),
  learning_partners: z.array(z.string()),
  rubric_config: z.record(z.unknown()),

  career_path_suggestions: z.array(careerPathSuggestionSchema),
  regulatory_rules: z.array(regulatoryRuleSummarySchema),
  salary_benchmarks: z.array(salaryBenchmarkSummarySchema),
  skill_gaps: z.array(skillGapSummarySchema),
  existing_skills: z.array(z.string()),
  existing_certifications: z.array(z.string()),

  roadmap_current_role: z.string().nullable().optional(),
  roadmap_target_role: z.string().nullable().optional(),
  roadmap_out_of_sync: z.boolean(),
  portfolio_hero_title: z.string().nullable().optional(),
  portfolio_out_of_sync: z.boolean(),
});

export type UserCareerContext = z.infer<typeof userCareerContextSchema>;

export const occupationOptionSchema = z.object({
  id: z.string().nullable().optional(),
  code: z.string(),
  name_vi: z.string(),
  name_en: z.string(),
  is_regulated: z.boolean(),
  status: z.string(),
});

export const occupationListSchema = z.object({
  items: z.array(occupationOptionSchema),
  total: z.number(),
  page: z.number(),
  page_size: z.number(),
});

export const jobLevelOptionSchema = z.object({
  id: z.string().nullable().optional(),
  code: z.string(),
  name_vi: z.string(),
  name_en: z.string(),
  rank_order: z.number(),
  skill_stage: z.string(),
});

export const CAREER_CONTEXT_KEY = ["career-domain", "me", "context"] as const;

export function useCareerContextQuery() {
  return useQuery({
    queryKey: CAREER_CONTEXT_KEY,
    queryFn: async () => {
      const res = await apiRequest("/career-domain/me/context", {
        schema: userCareerContextSchema,
      });
      return res.data;
    },
    staleTime: 60_000,
  });
}

export function usePublicOccupationsQuery() {
  return useQuery({
    queryKey: ["career-domain", "occupations"],
    queryFn: async () => {
      const res = await apiRequest("/career-domain/occupations?page=1&page_size=100", {
        schema: occupationListSchema,
      });
      return res.data.items;
    },
    staleTime: 5 * 60_000,
  });
}

export const jobRoleOptionSchema = z.object({
  id: z.string().nullable().optional(),
  code: z.string(),
  name_vi: z.string(),
  name_en: z.string(),
  career_track: z.string(),
  description_vi: z.string().nullable().optional(),
  description_en: z.string().nullable().optional(),
  linked_occupation_codes: z.array(z.string()).default([]),
});

export type JobRoleOption = z.infer<typeof jobRoleOptionSchema>;

export function useJobRolesQuery(occupationCode?: string | null) {
  return useQuery({
    queryKey: ["career-domain", "job-roles", occupationCode ?? "all"],
    queryFn: async () => {
      const qs = occupationCode ? `?occupation_code=${encodeURIComponent(occupationCode)}` : "";
      const res = await apiRequest(`/career-domain/job-roles${qs}`, {
        schema: z.array(jobRoleOptionSchema),
      });
      return res.data;
    },
    staleTime: 5 * 60_000,
  });
}

export function useJobLevelsQuery() {
  return useQuery({
    queryKey: ["career-domain", "job-levels"],
    queryFn: async () => {
      const res = await apiRequest("/career-domain/job-levels", {
        schema: z.array(jobLevelOptionSchema),
      });
      return res.data;
    },
    staleTime: 5 * 60_000,
  });
}

export function useUpsertCareerPositionMutation() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: async (payload: {
      career_goal_intent?: string | null;
      occupation_id?: string | null;
      job_level_id?: string | null;
      custom_title?: string | null;
    }) => {
      const res = await apiRequest("/career-domain/me/position", {
        method: "PUT",
        body: payload,
      });
      return res.data;
    },
    onSuccess: async () => {
      await Promise.all([
        qc.invalidateQueries({ queryKey: CAREER_CONTEXT_KEY }),
        qc.invalidateQueries({ queryKey: ["profile"] }),
      ]);
    },
  });
}
