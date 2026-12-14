"use client";

import { useState } from "react";
import { Badge } from "@/components/ui/badge";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Skeleton } from "@/components/ui/skeleton";
import { getAdminDict, useI18n } from "@/lib/i18n";
import { useAdminAuditLogsQuery } from "../hooks";

export function AdminAuditLogsView() {
  const { locale } = useI18n();
  const t = getAdminDict(locale).audit;
  const dateLocale = locale === "vi" ? "vi-VN" : "en-US";
  const [actionFilter, setActionFilter] = useState("");
  const query = useAdminAuditLogsQuery(actionFilter, true);

  return (
    <div className="space-y-5">
      <div>
        <h1 className="text-2xl font-bold text-foreground">{t.title}</h1>
        <p className="mt-1 text-sm text-text-secondary">{t.subtitle}</p>
      </div>

      <Card>
        <CardHeader className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
          <CardTitle className="text-base">{t.title}</CardTitle>
          <Input
            value={actionFilter}
            onChange={(e) => setActionFilter(e.target.value)}
            placeholder={t.filterAction}
            className="sm:max-w-xs"
          />
        </CardHeader>
        <CardContent>
          {query.isLoading ? (
            <Skeleton className="h-40 w-full" />
          ) : (query.data?.items ?? []).length === 0 ? (
            <p className="text-sm text-text-secondary">{t.empty}</p>
          ) : (
            <div className="space-y-2.5">
              {(query.data?.items ?? []).map((ev) => (
                <div key={ev.id} className="space-y-1.5 rounded-lg border border-border p-3 text-xs">
                  <div className="flex flex-wrap items-center justify-between gap-2">
                    <div className="flex flex-wrap items-center gap-1.5">
                      <Badge
                        variant={ev.action.includes("denied") || ev.action.includes("blocked") ? "error" : "ai"}
                        className="font-mono text-[10px]"
                      >
                        {ev.action}
                      </Badge>
                      <Badge variant="outline" className="font-mono text-[10px]">
                        {ev.resource_type}
                        {ev.resource_id ? `: ${ev.resource_id}` : ""}
                      </Badge>
                    </div>
                    <span className="font-mono text-[11px] text-text-muted">
                      {new Date(ev.created_at).toLocaleString(dateLocale)}
                    </span>
                  </div>
                  <p className="text-text-secondary">
                    <span className="font-semibold text-foreground">{t.actor}:</span>{" "}
                    {ev.actor_email ?? "system"} ({ev.actor_roles.join(", ") || "none"})
                  </p>
                  {ev.reason ? (
                    <p className="text-text-secondary">
                      <span className="font-semibold text-foreground">{t.reason}:</span> {ev.reason}
                    </p>
                  ) : null}
                </div>
              ))}
            </div>
          )}
        </CardContent>
      </Card>
    </div>
  );
}
