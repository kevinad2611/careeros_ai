"use client";

import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { toast } from "sonner";
import { ApiClientError } from "@/lib/api-client";
import { getAdminDict, useI18n } from "@/lib/i18n";
import {
  assignAdminRoleRequest,
  createAdminConfigRequest,
  createAdminPlanDraftRequest,
  fetchAdminAiOpsSummary,
  fetchAdminAuditLogs,
  fetchAdminConfigs,
  fetchAdminDashboardSummary,
  fetchAdminPermissions,
  fetchAdminPlans,
  fetchAdminRevenueSummary,
  fetchAdminRoleAssignments,
  fetchAdminRoles,
  fetchAdminUsers,
  fetchFeatureFlags,
  planLifecycleActionRequest,
  revokeAdminRoleRequest,
  rollbackFeatureFlagRequest,
  toggleFeatureFlagRequest,
} from "./api";

export function useAdminPermissionsQuery() {
  return useQuery({
    queryKey: ["admin-permissions"],
    queryFn: fetchAdminPermissions,
    retry: false,
  });
}

export function useAdminDashboardQuery(enabled: boolean) {
  return useQuery({
    queryKey: ["admin-dashboard"],
    queryFn: fetchAdminDashboardSummary,
    enabled,
  });
}

export function useAdminAiOpsQuery(enabled: boolean, billingMonth?: string) {
  return useQuery({
    queryKey: ["admin-ai-ops", billingMonth ?? "current"],
    queryFn: () => fetchAdminAiOpsSummary(billingMonth),
    enabled,
  });
}

export function useAdminRevenueQuery(enabled: boolean, billingMonth?: string) {
  return useQuery({
    queryKey: ["admin-revenue", billingMonth ?? "current"],
    queryFn: () => fetchAdminRevenueSummary(billingMonth),
    enabled,
  });
}

export function useFeatureFlagsQuery(enabled: boolean) {
  return useQuery({
    queryKey: ["admin-feature-flags"],
    queryFn: fetchFeatureFlags,
    enabled,
  });
}

export function useToggleFeatureFlagMutation() {
  const qc = useQueryClient();
  const { locale } = useI18n();
  const t = getAdminDict(locale).flags;
  return useMutation({
    mutationFn: toggleFeatureFlagRequest,
    onSuccess: () => {
      void qc.invalidateQueries({ queryKey: ["admin-feature-flags"] });
      void qc.invalidateQueries({ queryKey: ["admin-audit-logs"] });
      toast.success(t.toggleSuccess);
    },
    onError: (err) => {
      toast.error(err instanceof ApiClientError ? err.message : t.actionError);
    },
  });
}

export function useRollbackFeatureFlagMutation() {
  const qc = useQueryClient();
  const { locale } = useI18n();
  const t = getAdminDict(locale).flags;
  return useMutation({
    mutationFn: rollbackFeatureFlagRequest,
    onSuccess: () => {
      void qc.invalidateQueries({ queryKey: ["admin-feature-flags"] });
      void qc.invalidateQueries({ queryKey: ["admin-audit-logs"] });
      toast.success(t.rollbackSuccess);
    },
    onError: (err) => {
      toast.error(err instanceof ApiClientError ? err.message : t.actionError);
    },
  });
}

export function useAdminConfigsQuery(enabled: boolean) {
  return useQuery({
    queryKey: ["admin-configs"],
    queryFn: fetchAdminConfigs,
    enabled,
  });
}

export function useCreateAdminConfigMutation() {
  const qc = useQueryClient();
  const { locale } = useI18n();
  const t = getAdminDict(locale).configs;
  return useMutation({
    mutationFn: createAdminConfigRequest,
    onSuccess: () => {
      void qc.invalidateQueries({ queryKey: ["admin-configs"] });
      void qc.invalidateQueries({ queryKey: ["admin-audit-logs"] });
      toast.success(t.createSuccess);
    },
    onError: (err) => {
      toast.error(err instanceof ApiClientError ? err.message : err.message);
    },
  });
}

export function useAdminRolesQuery(enabled: boolean) {
  return useQuery({
    queryKey: ["admin-roles"],
    queryFn: fetchAdminRoles,
    enabled,
  });
}

export function useAdminRoleAssignmentsQuery(enabled: boolean) {
  return useQuery({
    queryKey: ["admin-role-assignments"],
    queryFn: fetchAdminRoleAssignments,
    enabled,
  });
}

export function useAdminUsersQuery(search: string, enabled: boolean) {
  return useQuery({
    queryKey: ["admin-users", search],
    queryFn: () => fetchAdminUsers({ search }),
    enabled,
  });
}

export function useAssignAdminRoleMutation() {
  const qc = useQueryClient();
  const { locale } = useI18n();
  const t = getAdminDict(locale).users;
  return useMutation({
    mutationFn: assignAdminRoleRequest,
    onSuccess: () => {
      void qc.invalidateQueries({ queryKey: ["admin-role-assignments"] });
      void qc.invalidateQueries({ queryKey: ["admin-users"] });
      void qc.invalidateQueries({ queryKey: ["admin-audit-logs"] });
      toast.success(t.assignSuccess);
    },
    onError: (err) => {
      toast.error(err instanceof ApiClientError ? err.message : err.message);
    },
  });
}

export function useRevokeAdminRoleMutation() {
  const qc = useQueryClient();
  const { locale } = useI18n();
  const t = getAdminDict(locale).users;
  return useMutation({
    mutationFn: revokeAdminRoleRequest,
    onSuccess: () => {
      void qc.invalidateQueries({ queryKey: ["admin-role-assignments"] });
      void qc.invalidateQueries({ queryKey: ["admin-users"] });
      void qc.invalidateQueries({ queryKey: ["admin-audit-logs"] });
      toast.success(t.revokeSuccess);
    },
    onError: (err) => {
      toast.error(err instanceof ApiClientError ? err.message : err.message);
    },
  });
}

export function useAdminAuditLogsQuery(actionFilter: string, enabled: boolean) {
  return useQuery({
    queryKey: ["admin-audit-logs", actionFilter],
    queryFn: () => fetchAdminAuditLogs({ action: actionFilter }),
    enabled,
  });
}

export function useAdminPlansQuery(enabled: boolean) {
  return useQuery({
    queryKey: ["admin-plans"],
    queryFn: fetchAdminPlans,
    enabled,
  });
}

export function useCreateAdminPlanDraftMutation() {
  const qc = useQueryClient();
  const { locale } = useI18n();
  const t = getAdminDict(locale).plans;
  return useMutation({
    mutationFn: createAdminPlanDraftRequest,
    onSuccess: () => {
      void qc.invalidateQueries({ queryKey: ["admin-plans"] });
      void qc.invalidateQueries({ queryKey: ["admin-audit-logs"] });
      toast.success(t.createdSuccess);
    },
    onError: (err) => {
      toast.error(err instanceof ApiClientError ? err.message : err.message);
    },
  });
}

export function usePlanLifecycleMutation() {
  const qc = useQueryClient();
  const { locale } = useI18n();
  const t = getAdminDict(locale).plans;
  return useMutation({
    mutationFn: planLifecycleActionRequest,
    onSuccess: () => {
      void qc.invalidateQueries({ queryKey: ["admin-plans"] });
      void qc.invalidateQueries({ queryKey: ["admin-audit-logs"] });
      toast.success(t.actionSuccess);
    },
    onError: (err) => {
      toast.error(err instanceof ApiClientError ? err.message : err.message);
    },
  });
}
