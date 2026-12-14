"use client";

import { Flag, RotateCcw } from "lucide-react";
import { useState } from "react";
import { toast } from "sonner";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Skeleton } from "@/components/ui/skeleton";
import { getAdminDict, useI18n } from "@/lib/i18n";
import {
  useAdminPermissionsQuery,
  useFeatureFlagsQuery,
  useRollbackFeatureFlagMutation,
  useToggleFeatureFlagMutation,
} from "../hooks";

export function AdminFeatureFlagsView() {
  const { locale, isVi } = useI18n();
  const t = getAdminDict(locale).flags;
  const perms = useAdminPermissionsQuery();
  const flagsQuery = useFeatureFlagsQuery(true);
  const toggleMut = useToggleFeatureFlagMutation();
  const rollbackMut = useRollbackFeatureFlagMutation();

  const [reason, setReason] = useState("");
  const canWrite = perms.data?.permissions.includes("feature_flags:write") ?? false;

  function validateReason(): string | null {
    const trimmed = reason.trim();
    if (trimmed.length < 5) {
      toast.error(t.reasonTooShort);
      return null;
    }
    return trimmed;
  }

  return (
    <div className="space-y-5">
      <div>
        <h1 className="text-2xl font-bold text-foreground">{t.title}</h1>
        <p className="mt-1 text-sm text-text-secondary">{t.subtitle}</p>
      </div>

      {canWrite ? (
        <Card>
          <CardContent className="space-y-1.5 p-4">
            <label htmlFor="flag-audit-reason" className="text-xs font-semibold text-foreground">
              {t.reasonPrompt}
            </label>
            <Input
              id="flag-audit-reason"
              value={reason}
              onChange={(e) => setReason(e.target.value)}
              placeholder="VD: Bật cổng sau khi hoàn tất UAT sandbox..."
            />
          </CardContent>
        </Card>
      ) : null}

      {flagsQuery.isLoading ? (
        <div className="space-y-2">
          <Skeleton className="h-20 w-full" />
          <Skeleton className="h-20 w-full" />
        </div>
      ) : (
        <div className="space-y-3">
          {(flagsQuery.data ?? []).map((flag) => (
            <Card key={flag.id}>
              <CardContent className="flex flex-col gap-3 p-4 sm:flex-row sm:items-center sm:justify-between">
                <div className="min-w-0 space-y-1">
                  <div className="flex flex-wrap items-center gap-2">
                    <Flag className="h-4 w-4 text-primary" />
                    <span className="text-sm font-bold text-foreground">
                      {isVi ? flag.name_vi : flag.name_en}
                    </span>
                    <Badge variant={flag.is_enabled ? "success" : "outline"}>
                      {flag.is_enabled ? t.enabled : t.disabled}
                    </Badge>
                    <Badge variant="outline" className="font-mono text-[10px]">
                      {flag.key} · {t.versionLabel} v{flag.version}
                    </Badge>
                  </div>
                  {flag.description ? (
                    <p className="text-xs text-text-secondary">{flag.description}</p>
                  ) : null}
                </div>

                {canWrite ? (
                  <div className="flex shrink-0 flex-wrap gap-2">
                    <Button
                      size="sm"
                      variant={flag.is_enabled ? "outline" : "default"}
                      disabled={toggleMut.isPending || rollbackMut.isPending}
                      onClick={() => {
                        const r = validateReason();
                        if (!r) return;
                        toggleMut.mutate({
                          key: flag.key,
                          is_enabled: !flag.is_enabled,
                          reason: r,
                        });
                      }}
                    >
                      {flag.is_enabled ? t.toggleDisable : t.toggleEnable}
                    </Button>
                    {flag.can_rollback ? (
                      <Button
                        size="sm"
                        variant="ghost"
                        disabled={toggleMut.isPending || rollbackMut.isPending}
                        onClick={() => {
                          const r = validateReason();
                          if (!r) return;
                          rollbackMut.mutate({ key: flag.key, reason: r });
                        }}
                      >
                        <RotateCcw className="mr-1 h-3.5 w-3.5" />
                        {t.rollbackBtn}
                      </Button>
                    ) : null}
                  </div>
                ) : null}
              </CardContent>
            </Card>
          ))}
        </div>
      )}
    </div>
  );
}
