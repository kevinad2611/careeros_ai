"use client";

import { useState, type FormEvent } from "react";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Skeleton } from "@/components/ui/skeleton";
import { getAdminDict, useI18n } from "@/lib/i18n";
import {
  useAdminPermissionsQuery,
  useAdminRoleAssignmentsQuery,
  useAdminRolesQuery,
  useAdminUsersQuery,
  useAssignAdminRoleMutation,
  useRevokeAdminRoleMutation,
} from "../hooks";

export function AdminUsersRbacView() {
  const { locale, isVi } = useI18n();
  const t = getAdminDict(locale).users;
  const perms = useAdminPermissionsQuery();
  const canReadRoles = perms.data?.permissions.includes("rbac.roles:read") ?? false;
  const canAssign = perms.data?.permissions.includes("rbac.roles:assign") ?? false;

  const [search, setSearch] = useState("");
  const [selectedUserId, setSelectedUserId] = useState("");
  const [selectedRole, setSelectedRole] = useState("platform_operator");
  const [reason, setReason] = useState("");

  const usersQuery = useAdminUsersQuery(search, true);
  const rolesQuery = useAdminRolesQuery(canReadRoles);
  const assignmentsQuery = useAdminRoleAssignmentsQuery(canReadRoles);
  const assignMut = useAssignAdminRoleMutation();
  const revokeMut = useRevokeAdminRoleMutation();

  function handleAssign(e: FormEvent<HTMLFormElement>) {
    e.preventDefault();
    if (!selectedUserId || reason.trim().length < 5) return;
    assignMut.mutate({
      subject_id: selectedUserId,
      role_code: selectedRole,
      reason: reason.trim(),
    });
    setReason("");
  }

  return (
    <div className="space-y-5">
      <div>
        <h1 className="text-2xl font-bold text-foreground">{t.title}</h1>
        <p className="mt-1 text-sm text-text-secondary">{t.subtitle}</p>
      </div>

      {canAssign ? (
        <Card>
          <CardHeader>
            <CardTitle className="text-base">{t.assignTitle}</CardTitle>
          </CardHeader>
          <CardContent>
            <form onSubmit={handleAssign} className="grid gap-3 md:grid-cols-12">
              <div className="space-y-1 md:col-span-4">
                <Label htmlFor="rbac-user-select">{t.selectUser}</Label>
                <select
                  id="rbac-user-select"
                  value={selectedUserId}
                  onChange={(e) => setSelectedUserId(e.target.value)}
                  className="flex h-10 w-full rounded-md border border-border bg-surface px-3 text-sm"
                >
                  <option value="">--</option>
                  {(usersQuery.data?.items ?? []).map((u) => (
                    <option key={u.id} value={u.id}>
                      {u.email} ({u.full_name})
                    </option>
                  ))}
                </select>
              </div>
              <div className="space-y-1 md:col-span-3">
                <Label htmlFor="rbac-role-select">{t.selectRole}</Label>
                <select
                  id="rbac-role-select"
                  value={selectedRole}
                  onChange={(e) => setSelectedRole(e.target.value)}
                  className="flex h-10 w-full rounded-md border border-border bg-surface px-3 text-sm"
                >
                  {(rolesQuery.data ?? []).map((r) => (
                    <option key={r.code} value={r.code}>
                      {isVi ? r.name_vi : r.name_en}
                    </option>
                  ))}
                </select>
              </div>
              <div className="space-y-1 md:col-span-3">
                <Label htmlFor="rbac-reason">{t.reasonLabel}</Label>
                <Input
                  id="rbac-reason"
                  value={reason}
                  onChange={(e) => setReason(e.target.value)}
                  placeholder="Min 5 chars..."
                />
              </div>
              <div className="flex items-end md:col-span-2">
                <Button
                  type="submit"
                  size="sm"
                  className="w-full"
                  disabled={assignMut.isPending || !selectedUserId || reason.trim().length < 5}
                >
                  {t.assignBtn}
                </Button>
              </div>
            </form>
          </CardContent>
        </Card>
      ) : null}

      {canReadRoles ? (
        <Card>
          <CardHeader>
            <CardTitle className="text-base">{t.assignmentsTitle}</CardTitle>
          </CardHeader>
          <CardContent className="space-y-2">
            {(assignmentsQuery.data ?? []).length === 0 ? (
              <p className="text-sm text-text-secondary">{t.noAssignments}</p>
            ) : (
              (assignmentsQuery.data ?? []).map((a) => (
                <div
                  key={a.id}
                  className="flex flex-wrap items-center justify-between gap-2 rounded-lg border border-border p-3 text-xs"
                >
                  <div>
                    <p className="font-semibold text-foreground">
                      {a.subject_name} · <span className="font-mono">{a.subject_email}</span>
                    </p>
                    <div className="mt-1 flex gap-1.5">
                      <Badge variant="ai" className="font-mono text-[10px]">
                        {a.role_code}
                      </Badge>
                      <Badge variant="outline" className="font-mono text-[10px]">
                        {a.scope_type}
                      </Badge>
                    </div>
                  </div>
                  {canAssign ? (
                    <Button
                      size="sm"
                      variant="outline"
                      disabled={revokeMut.isPending}
                      onClick={() =>
                        revokeMut.mutate({
                          assignmentId: a.id,
                          reason: "Revoked via Admin Console",
                        })
                      }
                    >
                      {t.revokeBtn}
                    </Button>
                  ) : null}
                </div>
              ))
            )}
          </CardContent>
        </Card>
      ) : null}

      <Card>
        <CardHeader className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
          <CardTitle className="text-base">{t.usersTitle}</CardTitle>
          <Input
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            placeholder={t.searchPlaceholder}
            className="sm:max-w-xs"
          />
        </CardHeader>
        <CardContent>
          {usersQuery.isLoading ? (
            <Skeleton className="h-32 w-full" />
          ) : (
            <div className="space-y-2">
              {(usersQuery.data?.items ?? []).map((u) => (
                <div
                  key={u.id}
                  className="flex flex-wrap items-center justify-between gap-2 rounded-lg border border-border p-3 text-xs"
                >
                  <div className="min-w-0">
                    <p className="font-semibold text-foreground">{u.full_name}</p>
                    <p className="font-mono text-text-secondary">{u.email}</p>
                  </div>
                  <div className="flex flex-wrap items-center gap-1.5">
                    <Badge variant="outline" className="font-mono text-[10px]">
                      {u.billing_tier}
                    </Badge>
                    {u.roles.map((r) => (
                      <Badge key={r} variant="ai" className="font-mono text-[10px]">
                        {r}
                      </Badge>
                    ))}
                    <Badge variant={u.is_active ? "success" : "error"}>
                      {u.is_active ? t.active : t.inactive}
                    </Badge>
                  </div>
                </div>
              ))}
            </div>
          )}
        </CardContent>
      </Card>
    </div>
  );
}
