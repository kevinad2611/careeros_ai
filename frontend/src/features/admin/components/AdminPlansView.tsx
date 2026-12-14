"use client";

import { CheckCircle2, Layers, Plus } from "lucide-react";
import { useEffect, useState } from "react";
import { toast } from "sonner";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Skeleton } from "@/components/ui/skeleton";
import { getAdminDict, useI18n } from "@/lib/i18n";
import {
  useAdminPermissionsQuery,
  useAdminPlansQuery,
  useCreateAdminPlanDraftMutation,
  usePlanLifecycleMutation,
} from "../hooks";

const DEFAULT_ENTITLEMENT_KEYS = [
  "resume_analysis",
  "career_coach",
  "interview_coach",
  "portfolio_generation",
  "salary_intelligence",
  "learning_recommendation",
  "career_analytics",
  "priority_ai",
  "bilingual_portfolio",
  "custom_domain",
  "linkedin_import",
  "leadership_voice_interview",
] as const;

const WIZARD_DRAFT_KEY = "careeros_admin_plan_draft_v1";

interface PlanWizardDraft {
  plan_code: string;
  name_vi: string;
  name_en: string;
  description_vi: string;
  description_en: string;
  billing_type: "free" | "one_time" | "recurring";
  price_vnd: number;
  duration_days: number;
  ai_quota_limit: string;
  is_featured: boolean;
  enabled_features: string[];
  change_reason: string;
}

const EMPTY_DRAFT: PlanWizardDraft = {
  plan_code: "",
  name_vi: "",
  name_en: "",
  description_vi: "",
  description_en: "",
  billing_type: "one_time",
  price_vnd: 99000,
  duration_days: 30,
  ai_quota_limit: "",
  is_featured: false,
  enabled_features: ["resume_analysis", "career_coach", "interview_coach", "portfolio_generation"],
  change_reason: "",
};

export function AdminPlansView() {
  const { locale, isVi } = useI18n();
  const t = getAdminDict(locale).plans;
  const perms = useAdminPermissionsQuery();
  const plansQuery = useAdminPlansQuery(true);
  const createMut = useCreateAdminPlanDraftMutation();
  const lifecycleMut = usePlanLifecycleMutation();

  const permSet = new Set(perms.data?.permissions ?? []);
  const canWrite = permSet.has("plans:write");
  const canApprove = permSet.has("plans:approve");
  const canPublish = permSet.has("plans:publish");

  const [wizardOpen, setWizardOpen] = useState(false);
  const [step, setStep] = useState(0);
  const [draft, setDraft] = useState<PlanWizardDraft>(EMPTY_DRAFT);
  const [actionReason, setActionReason] = useState("");

  useEffect(() => {
    if (typeof window === "undefined") return;
    try {
      const saved = window.localStorage.getItem(WIZARD_DRAFT_KEY);
      if (saved) {
        const parsed = JSON.parse(saved) as Partial<PlanWizardDraft>;
        setDraft((prev) => ({ ...prev, ...parsed }));
      }
    } catch {
      window.localStorage.removeItem(WIZARD_DRAFT_KEY);
    }
  }, []);

  useEffect(() => {
    if (!wizardOpen || typeof window === "undefined") return;
    window.localStorage.setItem(WIZARD_DRAFT_KEY, JSON.stringify(draft));
  }, [draft, wizardOpen]);

  function toggleFeature(key: string) {
    setDraft((prev) => ({
      ...prev,
      enabled_features: prev.enabled_features.includes(key)
        ? prev.enabled_features.filter((f) => f !== key)
        : [...prev.enabled_features, key],
    }));
  }

  function handleSaveDraft() {
    if (draft.change_reason.trim().length < 5) {
      toast.error(t.reasonTooShort);
      return;
    }
    createMut.mutate(
      {
        plan_code: draft.plan_code.trim().toLowerCase(),
        name_vi: draft.name_vi.trim(),
        name_en: draft.name_en.trim(),
        description_vi: draft.description_vi.trim() || undefined,
        description_en: draft.description_en.trim() || undefined,
        billing_type: draft.billing_type,
        price_vnd: draft.billing_type === "free" ? 0 : draft.price_vnd,
        duration_days: draft.billing_type === "free" ? null : draft.duration_days,
        ai_quota_limit: draft.ai_quota_limit.trim() ? Number(draft.ai_quota_limit) : null,
        is_featured: draft.is_featured,
        change_reason: draft.change_reason.trim(),
        entitlements: DEFAULT_ENTITLEMENT_KEYS.map((fkey) => ({
          feature_key: fkey,
          is_enabled: draft.enabled_features.includes(fkey),
          quota_limit: null,
          quota_period: draft.enabled_features.includes(fkey) ? "monthly" : "none",
        })),
      },
      {
        onSuccess: () => {
          window.localStorage.removeItem(WIZARD_DRAFT_KEY);
          setDraft(EMPTY_DRAFT);
          setStep(0);
          setWizardOpen(false);
        },
      },
    );
  }

  function runLifecycle(
    planVersionId: string,
    action: "submit" | "approve" | "publish" | "archive",
  ) {
    const r = actionReason.trim();
    if (r.length < 5) {
      toast.error(t.reasonTooShort);
      return;
    }
    lifecycleMut.mutate({ planVersionId, action, reason: r });
  }

  return (
    <div className="space-y-5">
      <div className="flex flex-wrap items-start justify-between gap-3">
        <div>
          <h1 className="text-2xl font-bold text-foreground">{t.title}</h1>
          <p className="mt-1 text-sm text-text-secondary">{t.subtitle}</p>
        </div>
        {canWrite ? (
          <Button
            size="sm"
            variant={wizardOpen ? "outline" : "default"}
            onClick={() => setWizardOpen((v) => !v)}
          >
            <Plus className="mr-1.5 h-4 w-4" />
            {wizardOpen ? t.closeWizard : t.newDraftBtn}
          </Button>
        ) : null}
      </div>

      {wizardOpen && canWrite ? (
        <Card className="border-primary/40">
          <CardHeader className="space-y-3">
            <CardTitle className="text-base">{t.newDraftBtn}</CardTitle>
            <div className="flex flex-wrap gap-1.5">
              {t.wizardSteps.map((label, idx) => (
                <button
                  key={label}
                  type="button"
                  onClick={() => setStep(idx)}
                  className={`rounded-lg border px-2.5 py-1 text-xs font-medium ${
                    step === idx
                      ? "border-primary bg-primary text-white"
                      : "border-border bg-surface text-text-secondary"
                  }`}
                >
                  {label}
                </button>
              ))}
            </div>
          </CardHeader>
          <CardContent className="space-y-4">
            {step === 0 ? (
              <div className="grid gap-3 sm:grid-cols-2">
                <div className="space-y-1 sm:col-span-2">
                  <Label htmlFor="pw-code">plan_code *</Label>
                  <Input
                    id="pw-code"
                    value={draft.plan_code}
                    onChange={(e) => setDraft({ ...draft, plan_code: e.target.value })}
                    placeholder="monthly_premium"
                  />
                </div>
                <div className="space-y-1">
                  <Label htmlFor="pw-name-vi">Tên gói (VI) *</Label>
                  <Input
                    id="pw-name-vi"
                    value={draft.name_vi}
                    onChange={(e) => setDraft({ ...draft, name_vi: e.target.value })}
                  />
                </div>
                <div className="space-y-1">
                  <Label htmlFor="pw-name-en">Plan Name (EN) *</Label>
                  <Input
                    id="pw-name-en"
                    value={draft.name_en}
                    onChange={(e) => setDraft({ ...draft, name_en: e.target.value })}
                  />
                </div>
                <div className="space-y-1">
                  <Label htmlFor="pw-desc-vi">Mô tả (VI)</Label>
                  <Input
                    id="pw-desc-vi"
                    value={draft.description_vi}
                    onChange={(e) => setDraft({ ...draft, description_vi: e.target.value })}
                  />
                </div>
                <div className="space-y-1">
                  <Label htmlFor="pw-desc-en">Description (EN)</Label>
                  <Input
                    id="pw-desc-en"
                    value={draft.description_en}
                    onChange={(e) => setDraft({ ...draft, description_en: e.target.value })}
                  />
                </div>
              </div>
            ) : step === 1 ? (
              <div className="grid gap-3 sm:grid-cols-3">
                <div className="space-y-1">
                  <Label htmlFor="pw-billing">billing_type</Label>
                  <select
                    id="pw-billing"
                    value={draft.billing_type}
                    onChange={(e) =>
                      setDraft({
                        ...draft,
                        billing_type: e.target.value as PlanWizardDraft["billing_type"],
                      })
                    }
                    className="flex h-10 w-full rounded-md border border-border bg-surface px-3 text-sm"
                  >
                    <option value="free">free</option>
                    <option value="one_time">one_time</option>
                    <option value="recurring">recurring</option>
                  </select>
                </div>
                <div className="space-y-1">
                  <Label htmlFor="pw-price">price_vnd (VNĐ)</Label>
                  <Input
                    id="pw-price"
                    type="number"
                    min={0}
                    disabled={draft.billing_type === "free"}
                    value={draft.billing_type === "free" ? 0 : draft.price_vnd}
                    onChange={(e) => setDraft({ ...draft, price_vnd: Number(e.target.value) })}
                  />
                </div>
                <div className="space-y-1">
                  <Label htmlFor="pw-days">duration_days</Label>
                  <Input
                    id="pw-days"
                    type="number"
                    min={1}
                    disabled={draft.billing_type === "free"}
                    value={draft.billing_type === "free" ? "" : draft.duration_days}
                    onChange={(e) => setDraft({ ...draft, duration_days: Number(e.target.value) })}
                  />
                </div>
              </div>
            ) : step === 2 ? (
              <div className="space-y-3">
                <div className="max-w-xs space-y-1">
                  <Label htmlFor="pw-quota">ai_quota_limit (blank = fair-use)</Label>
                  <Input
                    id="pw-quota"
                    type="number"
                    min={0}
                    value={draft.ai_quota_limit}
                    onChange={(e) => setDraft({ ...draft, ai_quota_limit: e.target.value })}
                    placeholder="5"
                  />
                </div>
                <div className="grid gap-2 sm:grid-cols-2 lg:grid-cols-3">
                  {DEFAULT_ENTITLEMENT_KEYS.map((fkey) => (
                    <label
                      key={fkey}
                      className="flex cursor-pointer items-center gap-2 rounded-lg border border-border p-2.5 text-xs"
                    >
                      <input
                        type="checkbox"
                        checked={draft.enabled_features.includes(fkey)}
                        onChange={() => toggleFeature(fkey)}
                        className="accent-primary"
                      />
                      <span className="font-mono">{fkey}</span>
                    </label>
                  ))}
                </div>
              </div>
            ) : step === 3 ? (
              <div className="rounded-xl border border-primary/30 bg-primary-soft/20 p-4 text-sm">
                <p className="font-bold text-foreground">
                  {draft.name_vi || draft.plan_code} / {draft.name_en}
                </p>
                <p className="mt-1 font-mono text-xl font-extrabold text-primary">
                  {(draft.billing_type === "free" ? 0 : draft.price_vnd).toLocaleString("vi-VN")}{" "}
                  VNĐ
                  {draft.billing_type !== "free" ? ` / ${draft.duration_days}d` : ""}
                </p>
                <div className="mt-3 flex flex-wrap gap-1.5">
                  {draft.enabled_features.map((f) => (
                    <Badge key={f} variant="success" className="font-mono text-[10px]">
                      ✓ {f}
                    </Badge>
                  ))}
                </div>
              </div>
            ) : (
              <div className="space-y-2">
                <Label htmlFor="pw-reason">{t.reasonPrompt}</Label>
                <Input
                  id="pw-reason"
                  value={draft.change_reason}
                  onChange={(e) => setDraft({ ...draft, change_reason: e.target.value })}
                  placeholder="CR-PLAN-001..."
                />
              </div>
            )}

            <div className="flex items-center justify-between border-t border-border pt-3">
              <Button
                type="button"
                size="sm"
                variant="outline"
                disabled={step === 0}
                onClick={() => setStep((s) => Math.max(0, s - 1))}
              >
                {t.backBtn}
              </Button>
              {step < 4 ? (
                <Button type="button" size="sm" onClick={() => setStep((s) => Math.min(4, s + 1))}>
                  {t.nextBtn}
                </Button>
              ) : (
                <Button
                  type="button"
                  size="sm"
                  disabled={createMut.isPending}
                  onClick={handleSaveDraft}
                >
                  <CheckCircle2 className="mr-1.5 h-4 w-4" />
                  {t.createDraftBtn}
                </Button>
              )}
            </div>
          </CardContent>
        </Card>
      ) : null}

      <Card>
        <CardContent className="space-y-1.5 p-4">
          <Label htmlFor="plan-lifecycle-reason" className="text-xs font-semibold">
            {t.reasonPrompt}
          </Label>
          <Input
            id="plan-lifecycle-reason"
            value={actionReason}
            onChange={(e) => setActionReason(e.target.value)}
            placeholder="Min 5 characters..."
          />
          <p className="text-[11px] text-text-muted">{t.immutableHint}</p>
        </CardContent>
      </Card>

      {plansQuery.isLoading ? (
        <Skeleton className="h-44 w-full" />
      ) : (
        <div className="space-y-3">
          {(plansQuery.data ?? []).map((pv) => (
            <Card key={pv.id}>
              <CardContent className="space-y-3 p-4">
                <div className="flex flex-wrap items-start justify-between gap-3">
                  <div className="space-y-1">
                    <div className="flex flex-wrap items-center gap-2">
                      <Layers className="h-4 w-4 text-primary" />
                      <span className="text-sm font-bold text-foreground">
                        {isVi ? pv.name_vi : pv.name_en}
                      </span>
                      <Badge variant="outline" className="font-mono text-[10px]">
                        {pv.plan_code} · v{pv.version_number}
                      </Badge>
                      <Badge
                        variant={
                          pv.status === "published"
                            ? "success"
                            : pv.status === "pending_approval"
                              ? "warning"
                              : "outline"
                        }
                      >
                        {pv.status}
                      </Badge>
                    </div>
                    <p className="font-mono text-xs text-text-secondary">
                      {pv.price_vnd.toLocaleString("vi-VN")} {pv.currency}
                      {pv.duration_days ? ` / ${pv.duration_days}d` : ""} ·{" "}
                      {pv.ai_quota_limit == null ? "Fair-use AI" : `${pv.ai_quota_limit} AI/mo`}
                    </p>
                  </div>

                  <div className="flex flex-wrap gap-1.5">
                    {pv.status === "draft" && canWrite ? (
                      <Button
                        size="sm"
                        variant="outline"
                        disabled={lifecycleMut.isPending}
                        onClick={() => runLifecycle(pv.id, "submit")}
                      >
                        {t.submitBtn}
                      </Button>
                    ) : null}
                    {pv.status === "pending_approval" && !pv.approved_by && canApprove ? (
                      <Button
                        size="sm"
                        disabled={lifecycleMut.isPending}
                        onClick={() => runLifecycle(pv.id, "approve")}
                      >
                        {t.approveBtn}
                      </Button>
                    ) : null}
                    {pv.status === "pending_approval" && pv.approved_by && canPublish ? (
                      <Button
                        size="sm"
                        disabled={lifecycleMut.isPending}
                        onClick={() => runLifecycle(pv.id, "publish")}
                      >
                        {t.publishBtn}
                      </Button>
                    ) : null}
                    {pv.status !== "archived" && canPublish ? (
                      <Button
                        size="sm"
                        variant="ghost"
                        disabled={lifecycleMut.isPending}
                        onClick={() => runLifecycle(pv.id, "archive")}
                      >
                        {t.archiveBtn}
                      </Button>
                    ) : null}
                  </div>
                </div>

                <div className="flex flex-wrap gap-1.5">
                  {pv.entitlements
                    .filter((e) => e.is_enabled)
                    .map((e) => (
                      <Badge key={e.id} variant="outline" className="font-mono text-[10px]">
                        {e.feature_key}
                      </Badge>
                    ))}
                </div>
              </CardContent>
            </Card>
          ))}
        </div>
      )}
    </div>
  );
}
