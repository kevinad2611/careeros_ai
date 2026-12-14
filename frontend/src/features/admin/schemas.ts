import { z } from "zod";

export const adminMePermissionsSchema = z.object({
  user_id: z.string(),
  email: z.string(),
  full_name: z.string(),
  roles: z.array(z.string()),
  permissions: z.array(z.string()),
});

export const operationalAlertSchema = z.object({
  severity: z.string(),
  code: z.string(),
  message_vi: z.string(),
  message_en: z.string(),
});

export const adminDashboardSummarySchema = z.object({
  total_users: z.number().int(),
  active_users_30d: z.number().int(),
  net_revenue_vnd: z.number().int(),
  pending_payments_count: z.number().int(),
  subscriptions_by_tier: z.record(z.string(), z.number().int()),
  ai_cost_month_usd: z.number(),
  ai_requests_month: z.number().int(),
  system_errors_24h: z.number().int(),
  operational_alerts: z.array(operationalAlertSchema),
});

export const roleSummarySchema = z.object({
  id: z.string(),
  code: z.string(),
  name_vi: z.string(),
  name_en: z.string(),
  description: z.string().nullable().optional(),
  is_system: z.boolean(),
  permissions: z.array(z.string()),
});

export const roleAssignmentSchema = z.object({
  id: z.string(),
  subject_id: z.string(),
  subject_email: z.string(),
  subject_name: z.string(),
  role_code: z.string(),
  scope_type: z.string(),
  scope_id: z.string().nullable().optional(),
  is_active: z.boolean(),
  created_at: z.string(),
});

export const adminUserListItemSchema = z.object({
  id: z.string(),
  email: z.string(),
  full_name: z.string(),
  user_class: z.string(),
  is_active: z.boolean(),
  email_verified: z.boolean(),
  billing_tier: z.string(),
  roles: z.array(z.string()),
  created_at: z.string(),
});

export const adminUserListSchema = z.object({
  items: z.array(adminUserListItemSchema),
  total: z.number().int(),
  page: z.number().int(),
  page_size: z.number().int(),
});

export const featureFlagSchema = z.object({
  id: z.string(),
  key: z.string(),
  name_vi: z.string(),
  name_en: z.string(),
  description: z.string().nullable().optional(),
  is_enabled: z.boolean(),
  scope_type: z.string(),
  version: z.number().int(),
  can_rollback: z.boolean(),
  updated_at: z.string(),
});

export const configVersionSchema = z.object({
  id: z.string(),
  config_key: z.string(),
  category: z.string(),
  version: z.number().int(),
  value_json: z.record(z.string(), z.unknown()),
  is_active: z.boolean(),
  change_reason: z.string().nullable().optional(),
  created_at: z.string(),
});

export const adminAuditEventSchema = z.object({
  id: z.string(),
  actor_id: z.string().nullable().optional(),
  actor_email: z.string().nullable().optional(),
  actor_roles: z.array(z.string()),
  action: z.string(),
  resource_type: z.string(),
  resource_id: z.string().nullable().optional(),
  scope_type: z.string(),
  before_redacted: z.record(z.string(), z.unknown()).nullable().optional(),
  after_redacted: z.record(z.string(), z.unknown()).nullable().optional(),
  reason: z.string().nullable().optional(),
  created_at: z.string(),
});

export const adminAuditListSchema = z.object({
  items: z.array(adminAuditEventSchema),
  total: z.number().int(),
  page: z.number().int(),
  page_size: z.number().int(),
});

export const planEntitlementItemSchema = z.object({
  id: z.string(),
  feature_key: z.string(),
  is_enabled: z.boolean(),
  quota_limit: z.number().int().nullable().optional(),
  quota_period: z.string().nullable().optional(),
});

export const planVersionSchema = z.object({
  id: z.string(),
  plan_code: z.string(),
  version_number: z.number().int(),
  status: z.string(),
  name_vi: z.string(),
  name_en: z.string(),
  description_vi: z.string().nullable().optional(),
  description_en: z.string().nullable().optional(),
  billing_type: z.string(),
  price_vnd: z.number().int(),
  currency: z.string(),
  duration_days: z.number().int().nullable().optional(),
  ai_quota_limit: z.number().int().nullable().optional(),
  is_featured: z.boolean(),
  approved_by: z.string().nullable().optional(),
  change_reason: z.string().nullable().optional(),
  entitlements: z.array(planEntitlementItemSchema),
  created_at: z.string(),
  updated_at: z.string(),
});

export type AdminMePermissions = z.infer<typeof adminMePermissionsSchema>;
export type PlanVersionItem = z.infer<typeof planVersionSchema>;
export type AdminDashboardSummary = z.infer<typeof adminDashboardSummarySchema>;
export type RoleSummary = z.infer<typeof roleSummarySchema>;
export type RoleAssignmentItem = z.infer<typeof roleAssignmentSchema>;
export type AdminUserList = z.infer<typeof adminUserListSchema>;
export type FeatureFlagItem = z.infer<typeof featureFlagSchema>;
export type ConfigVersionItem = z.infer<typeof configVersionSchema>;
export type AdminAuditList = z.infer<typeof adminAuditListSchema>;
