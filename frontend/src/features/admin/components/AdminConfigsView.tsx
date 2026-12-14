"use client";

import { useState, type FormEvent } from "react";
import { toast } from "sonner";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Skeleton } from "@/components/ui/skeleton";
import { Textarea } from "@/components/ui/textarea";
import { getAdminDict, useI18n } from "@/lib/i18n";
import {
  useAdminConfigsQuery,
  useAdminPermissionsQuery,
  useCreateAdminConfigMutation,
} from "../hooks";

export function AdminConfigsView() {
  const { locale } = useI18n();
  const t = getAdminDict(locale).configs;
  const perms = useAdminPermissionsQuery();
  const configsQuery = useAdminConfigsQuery(true);
  const createMut = useCreateAdminConfigMutation();

  const [configKey, setConfigKey] = useState("ai.free_quota");
  const [category, setCategory] = useState("ai_quotas");
  const [jsonText, setJsonText] = useState('{\n  "monthly_limit": 5\n}');
  const [reason, setReason] = useState("");

  const canWrite = perms.data?.permissions.includes("configs:write") ?? false;

  function handleSubmit(e: FormEvent<HTMLFormElement>) {
    e.preventDefault();
    if (reason.trim().length < 5) return;
    let parsed: Record<string, unknown>;
    try {
      const obj: unknown = JSON.parse(jsonText);
      if (!obj || typeof obj !== "object" || Array.isArray(obj)) {
        toast.error(t.invalidJson);
        return;
      }
      parsed = obj as Record<string, unknown>;
    } catch {
      toast.error(t.invalidJson);
      return;
    }
    createMut.mutate({
      config_key: configKey.trim(),
      category,
      value_json: parsed,
      change_reason: reason.trim(),
    });
    setReason("");
  }

  return (
    <div className="space-y-5">
      <div>
        <h1 className="text-2xl font-bold text-foreground">{t.title}</h1>
        <p className="mt-1 text-sm text-text-secondary">{t.subtitle}</p>
      </div>

      {canWrite ? (
        <Card>
          <CardHeader>
            <CardTitle className="text-base">{t.createTitle}</CardTitle>
          </CardHeader>
          <CardContent>
            <form onSubmit={handleSubmit} className="space-y-3">
              <div className="grid gap-3 sm:grid-cols-2">
                <div className="space-y-1">
                  <Label htmlFor="cfg-key">{t.keyLabel}</Label>
                  <Input
                    id="cfg-key"
                    value={configKey}
                    onChange={(e) => setConfigKey(e.target.value)}
                  />
                </div>
                <div className="space-y-1">
                  <Label htmlFor="cfg-cat">{t.categoryLabel}</Label>
                  <select
                    id="cfg-cat"
                    value={category}
                    onChange={(e) => setCategory(e.target.value)}
                    className="flex h-10 w-full rounded-md border border-border bg-surface px-3 text-sm"
                  >
                    <option value="ai_quotas">ai_quotas</option>
                    <option value="model_routing">model_routing</option>
                    <option value="payment">payment</option>
                    <option value="notification">notification</option>
                    <option value="master_data">master_data</option>
                  </select>
                </div>
              </div>
              <div className="space-y-1">
                <Label htmlFor="cfg-json">{t.valueLabel}</Label>
                <Textarea
                  id="cfg-json"
                  rows={4}
                  value={jsonText}
                  onChange={(e) => setJsonText(e.target.value)}
                  className="font-mono text-xs"
                />
              </div>
              <div className="space-y-1">
                <Label htmlFor="cfg-reason">{t.reasonLabel}</Label>
                <Input
                  id="cfg-reason"
                  value={reason}
                  onChange={(e) => setReason(e.target.value)}
                  placeholder="Minimum 5 characters..."
                />
              </div>
              <Button
                type="submit"
                size="sm"
                disabled={createMut.isPending || reason.trim().length < 5}
              >
                {t.submitBtn}
              </Button>
            </form>
          </CardContent>
        </Card>
      ) : null}

      {configsQuery.isLoading ? (
        <Skeleton className="h-40 w-full" />
      ) : (configsQuery.data ?? []).length === 0 ? (
        <Card>
          <CardContent className="p-6 text-sm text-text-secondary">{t.empty}</CardContent>
        </Card>
      ) : (
        <div className="space-y-3">
          {(configsQuery.data ?? []).map((cfg) => (
            <Card key={cfg.id}>
              <CardContent className="space-y-2 p-4">
                <div className="flex flex-wrap items-center gap-2">
                  <span className="font-mono text-sm font-bold text-foreground">
                    {cfg.config_key}
                  </span>
                  <Badge variant="outline" className="font-mono text-[10px]">
                    {cfg.category} · v{cfg.version}
                  </Badge>
                  {cfg.is_active ? <Badge variant="success">{t.activeBadge}</Badge> : null}
                </div>
                <pre className="overflow-x-auto rounded-lg bg-surface-muted/60 p-3 font-mono text-xs text-foreground">
                  {JSON.stringify(cfg.value_json, null, 2)}
                </pre>
                {cfg.change_reason ? (
                  <p className="text-xs text-text-secondary">{cfg.change_reason}</p>
                ) : null}
              </CardContent>
            </Card>
          ))}
        </div>
      )}
    </div>
  );
}
