import { z } from "zod";
import { apiRequest } from "@/lib/api-client";
import {
  adminAuditListSchema,
  adminDashboardSummarySchema,
  adminMePermissionsSchema,
  adminUserListSchema,
  aiOpsSummarySchema,
  configVersionSchema,
  featureFlagSchema,
  planVersionSchema,
  revenueAnalyticsSchema,
  roleAssignmentSchema,
  roleSummarySchema,
  type AdminAuditList,
  type AdminDashboardSummary,
  type AdminMePermissions,
  type AdminUserList,
  type AIOpsSummary,
  type ConfigVersionItem,
  type FeatureFlagItem,
  type PlanVersionItem,
  type RevenueAnalytics,
  type RoleAssignmentItem,
  type RoleSummary,
} from "./schemas";

export async function fetchAdminPermissions(): Promise<AdminMePermissions> {
  const res = await apiRequest("/admin/me/permissions", {
    method: "GET",
    schema: adminMePermissionsSchema,
  });
  return res.data;
}

export async function fetchAdminDashboardSummary(): Promise<AdminDashboardSummary> {
  const res = await apiRequest("/admin/dashboard/summary", {
    method: "GET",
    schema: adminDashboardSummarySchema,
  });
  return res.data;
}

export async function fetchAdminAiOpsSummary(billingMonth?: string): Promise<AIOpsSummary> {
  const qs = billingMonth ? `?billing_month=${encodeURIComponent(billingMonth)}` : "";
  const res = await apiRequest(`/admin/ai-ops/summary${qs}`, {
    method: "GET",
    schema: aiOpsSummarySchema,
  });
  return res.data;
}

export async function fetchAdminRevenueSummary(billingMonth?: string): Promise<RevenueAnalytics> {
  const qs = billingMonth ? `?billing_month=${encodeURIComponent(billingMonth)}` : "";
  const res = await apiRequest(`/admin/revenue/summary${qs}`, {
    method: "GET",
    schema: revenueAnalyticsSchema,
  });
  return res.data;
}

export async function fetchAdminRoles(): Promise<RoleSummary[]> {
  const res = await apiRequest("/admin/roles", {
    method: "GET",
    schema: z.array(roleSummarySchema),
  });
  return res.data;
}

export async function fetchAdminRoleAssignments(): Promise<RoleAssignmentItem[]> {
  const res = await apiRequest("/admin/role-assignments", {
    method: "GET",
    schema: z.array(roleAssignmentSchema),
  });
  return res.data;
}

export async function fetchAdminUsers(params: {
  search?: string;
  page?: number;
}): Promise<AdminUserList> {
  const qs = new URLSearchParams();
  if (params.search?.trim()) qs.set("search", params.search.trim());
  qs.set("page", String(params.page ?? 1));
  const res = await apiRequest(`/admin/users?${qs.toString()}`, {
    method: "GET",
    schema: adminUserListSchema,
  });
  return res.data;
}

export async function assignAdminRoleRequest(payload: {
  subject_id: string;
  role_code: string;
  reason: string;
}): Promise<RoleAssignmentItem> {
  const res = await apiRequest("/admin/role-assignments", {
    method: "POST",
    body: payload,
    schema: roleAssignmentSchema,
  });
  return res.data;
}

export async function revokeAdminRoleRequest(payload: {
  assignmentId: string;
  reason: string;
}): Promise<void> {
  await apiRequest(`/admin/role-assignments/${payload.assignmentId}/revoke`, {
    method: "POST",
    body: { reason: payload.reason },
  });
}

export async function fetchFeatureFlags(): Promise<FeatureFlagItem[]> {
  const res = await apiRequest("/admin/feature-flags", {
    method: "GET",
    schema: z.array(featureFlagSchema),
  });
  return res.data;
}

export async function toggleFeatureFlagRequest(payload: {
  key: string;
  is_enabled: boolean;
  reason: string;
}): Promise<FeatureFlagItem> {
  const res = await apiRequest(`/admin/feature-flags/${encodeURIComponent(payload.key)}`, {
    method: "PATCH",
    body: { is_enabled: payload.is_enabled, reason: payload.reason },
    schema: featureFlagSchema,
  });
  return res.data;
}

export async function rollbackFeatureFlagRequest(payload: {
  key: string;
  reason: string;
}): Promise<FeatureFlagItem> {
  const res = await apiRequest(
    `/admin/feature-flags/${encodeURIComponent(payload.key)}/rollback`,
    {
      method: "POST",
      body: { reason: payload.reason },
      schema: featureFlagSchema,
    },
  );
  return res.data;
}

export async function fetchAdminConfigs(): Promise<ConfigVersionItem[]> {
  const res = await apiRequest("/admin/configs?active_only=true", {
    method: "GET",
    schema: z.array(configVersionSchema),
  });
  return res.data;
}

export async function createAdminConfigRequest(payload: {
  config_key: string;
  category: string;
  value_json: Record<string, unknown>;
  change_reason: string;
}): Promise<ConfigVersionItem> {
  const res = await apiRequest("/admin/configs", {
    method: "POST",
    body: payload,
    schema: configVersionSchema,
  });
  return res.data;
}

export async function fetchAdminAuditLogs(params: {
  action?: string;
  page?: number;
}): Promise<AdminAuditList> {
  const qs = new URLSearchParams();
  if (params.action?.trim()) qs.set("action", params.action.trim());
  qs.set("page", String(params.page ?? 1));
  const res = await apiRequest(`/admin/audit-logs?${qs.toString()}`, {
    method: "GET",
    schema: adminAuditListSchema,
  });
  return res.data;
}

export async function fetchAdminPlans(): Promise<PlanVersionItem[]> {
  const res = await apiRequest("/admin/plans", {
    method: "GET",
    schema: z.array(planVersionSchema),
  });
  return res.data;
}

export async function createAdminPlanDraftRequest(payload: {
  plan_code: string;
  name_vi: string;
  name_en: string;
  description_vi?: string;
  description_en?: string;
  billing_type: "free" | "one_time" | "recurring";
  price_vnd: number;
  duration_days: number | null;
  ai_quota_limit: number | null;
  is_featured: boolean;
  change_reason: string;
  entitlements: {
    feature_key: string;
    is_enabled: boolean;
    quota_limit: number | null;
    quota_period: string | null;
  }[];
}): Promise<PlanVersionItem> {
  const res = await apiRequest("/admin/plans", {
    method: "POST",
    body: payload,
    schema: planVersionSchema,
  });
  return res.data;
}

export async function planLifecycleActionRequest(payload: {
  planVersionId: string;
  action: "submit" | "approve" | "publish" | "archive";
  reason: string;
}): Promise<PlanVersionItem> {
  const res = await apiRequest(`/admin/plans/${payload.planVersionId}/${payload.action}`, {
    method: "POST",
    body: { reason: payload.reason },
    schema: planVersionSchema,
  });
  return res.data;
}
