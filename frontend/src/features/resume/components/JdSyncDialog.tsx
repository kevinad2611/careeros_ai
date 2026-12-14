"use client";

import { CheckCircle2, Loader2, RefreshCw, X } from "lucide-react";
import { useEffect, useMemo, useState } from "react";
import { Alert } from "@/components/ui/alert";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Label } from "@/components/ui/label";
import type { ProfileResponse } from "@/features/profile/schemas";
import { getResumeDict, useI18n } from "@/lib/i18n";
import type { JDSuggestionRecord, JDSyncMode, JDSyncSection } from "../schemas";

interface JdSyncDialogProps {
  open: boolean;
  suggestion: JDSuggestionRecord | null;
  profile: ProfileResponse | undefined;
  isSyncing: boolean;
  onClose: () => void;
  onConfirm: (payload: {
    target_section: JDSyncSection;
    target_item_id: string | null;
    mode: JDSyncMode;
  }) => void;
}

function computePreview(
  existing: string | null | undefined,
  currentExcerpt: string,
  suggestedRewrite: string,
  mode: JDSyncMode,
): { nextText: string; replacedInPlace: boolean } {
  const base = (existing ?? "").trimEnd();
  const rewrite = suggestedRewrite.trim();
  if (mode === "append") {
    if (!base) return { nextText: rewrite, replacedInPlace: false };
    if (base.toLowerCase().includes(rewrite.toLowerCase())) {
      return { nextText: base, replacedInPlace: false };
    }
    return { nextText: `${base}\n${rewrite}`, replacedInPlace: false };
  }

  const excerpt = currentExcerpt.trim();
  if (excerpt && base.includes(excerpt)) {
    return { nextText: base.replace(excerpt, rewrite), replacedInPlace: true };
  }
  return { nextText: rewrite, replacedInPlace: false };
}

export function JdSyncDialog({
  open,
  suggestion,
  profile,
  isSyncing,
  onClose,
  onConfirm,
}: JdSyncDialogProps) {
  const { locale } = useI18n();
  const t = getResumeDict(locale).jdMatch;
  const d = t.syncDialog;

  const experiences = useMemo(
    () => (profile?.experiences ?? []).filter((e): e is typeof e & { id: string } => Boolean(e.id)),
    [profile?.experiences],
  );

  const [section, setSection] = useState<JDSyncSection>("experience");
  const [experienceId, setExperienceId] = useState<string>("");
  const [mode, setMode] = useState<JDSyncMode>("replace");

  useEffect(() => {
    if (!open || !suggestion) return;
    const defaultSection: JDSyncSection =
      suggestion.target_profile_section ?? (experiences.length > 0 ? "experience" : "summary");
    setSection(defaultSection);

    const matchedExp =
      suggestion.target_item_id &&
      experiences.some((exp) => exp.id === suggestion.target_item_id)
        ? suggestion.target_item_id
        : (experiences[0]?.id ?? "");
    setExperienceId(matchedExp);
    setMode(suggestion.sync_mode ?? "replace");
  }, [open, suggestion, experiences]);

  useEffect(() => {
    if (!open) return;
    function handleKeyDown(e: KeyboardEvent) {
      if (e.key === "Escape" && !isSyncing) onClose();
    }
    window.addEventListener("keydown", handleKeyDown);
    return () => window.removeEventListener("keydown", handleKeyDown);
  }, [open, isSyncing, onClose]);

  const currentTargetText = useMemo(() => {
    if (section === "summary") {
      return profile?.bio ?? "";
    }
    const exp = experiences.find((item) => item.id === experienceId);
    return exp?.description ?? "";
  }, [section, profile?.bio, experiences, experienceId]);

  const preview = useMemo(() => {
    if (!suggestion) return { nextText: "", replacedInPlace: false };
    return computePreview(
      currentTargetText,
      suggestion.current_excerpt,
      suggestion.suggested_rewrite,
      mode,
    );
  }, [currentTargetText, suggestion, mode]);

  if (!open || !suggestion) return null;

  const canConfirm =
    !isSyncing && (section === "summary" || (section === "experience" && Boolean(experienceId)));

  return (
    <div
      className="fixed inset-0 z-50 flex items-center justify-center bg-black/50 p-4 backdrop-blur-[1px]"
      onClick={() => {
        if (!isSyncing) onClose();
      }}
    >
      <div
        role="dialog"
        aria-modal="true"
        aria-labelledby="jd-sync-dialog-title"
        onClick={(e) => e.stopPropagation()}
        className="max-h-[90vh] w-full max-w-2xl overflow-y-auto rounded-2xl border border-border bg-surface p-5 shadow-xl sm:p-6"
      >
        <div className="flex items-start justify-between gap-3 border-b border-border pb-3">
          <div>
            <div className="flex flex-wrap items-center gap-2">
              <h2 id="jd-sync-dialog-title" className="text-base font-bold text-foreground">
                {d.title}
              </h2>
              <Badge variant="ai">{suggestion.section}</Badge>
            </div>
            <p className="mt-1 text-xs text-text-secondary">{d.subtitle}</p>
          </div>
          <Button
            type="button"
            variant="ghost"
            size="sm"
            disabled={isSyncing}
            onClick={onClose}
            aria-label={d.cancelBtn}
          >
            <X className="h-4 w-4" />
          </Button>
        </div>

        <div className="mt-4 space-y-4">
          <div className="space-y-1.5">
            <Label htmlFor="sync-target-section">{d.sectionLabel}</Label>
            <div className="grid gap-2 sm:grid-cols-2">
              <button
                type="button"
                onClick={() => setSection("experience")}
                className={`rounded-lg border px-3 py-2.5 text-left text-xs font-medium transition-colors ${
                  section === "experience"
                    ? "border-primary bg-primary-soft/60 text-primary"
                    : "border-border bg-surface text-foreground hover:bg-surface-muted/40"
                }`}
              >
                {d.sectionExperience}
              </button>
              <button
                type="button"
                onClick={() => setSection("summary")}
                className={`rounded-lg border px-3 py-2.5 text-left text-xs font-medium transition-colors ${
                  section === "summary"
                    ? "border-primary bg-primary-soft/60 text-primary"
                    : "border-border bg-surface text-foreground hover:bg-surface-muted/40"
                }`}
              >
                {d.sectionSummary}
              </button>
            </div>
          </div>

          {section === "experience" ? (
            experiences.length === 0 ? (
              <Alert variant="warning">{d.noExperienceHint}</Alert>
            ) : (
              <div className="space-y-1.5">
                <Label htmlFor="sync-experience-select">{d.experienceLabel}</Label>
                <select
                  id="sync-experience-select"
                  value={experienceId}
                  onChange={(e) => setExperienceId(e.target.value)}
                  className="flex h-10 w-full rounded-md border border-border bg-surface px-3 py-2 text-sm text-foreground focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-primary"
                >
                  {experiences.map((exp) => (
                    <option key={exp.id} value={exp.id}>
                      {exp.position} @ {exp.company} ({exp.start_date}
                      {exp.is_current ? " – Present" : exp.end_date ? ` – ${exp.end_date}` : ""})
                    </option>
                  ))}
                </select>
              </div>
            )
          ) : null}

          <div className="space-y-2">
            <Label>{d.modeLabel}</Label>
            <div className="grid gap-2 sm:grid-cols-2">
              <label
                className={`flex cursor-pointer items-start gap-2.5 rounded-lg border p-3 text-xs ${
                  mode === "replace"
                    ? "border-primary bg-primary-soft/40"
                    : "border-border bg-surface"
                }`}
              >
                <input
                  type="radio"
                  name="jd-sync-mode"
                  value="replace"
                  checked={mode === "replace"}
                  onChange={() => setMode("replace")}
                  className="mt-0.5 accent-primary"
                />
                <span>
                  <span className="block font-semibold text-foreground">{d.modeReplace}</span>
                  <span className="mt-0.5 block text-[11px] text-text-secondary">
                    {preview.replacedInPlace ? d.modeReplaceInPlaceHint : d.modeReplaceWholeHint}
                  </span>
                </span>
              </label>

              <label
                className={`flex cursor-pointer items-start gap-2.5 rounded-lg border p-3 text-xs ${
                  mode === "append"
                    ? "border-primary bg-primary-soft/40"
                    : "border-border bg-surface"
                }`}
              >
                <input
                  type="radio"
                  name="jd-sync-mode"
                  value="append"
                  checked={mode === "append"}
                  onChange={() => setMode("append")}
                  className="mt-0.5 accent-primary"
                />
                <span>
                  <span className="block font-semibold text-foreground">{d.modeAppend}</span>
                  <span className="mt-0.5 block text-[11px] text-text-secondary">
                    {d.modeAppendHint}
                  </span>
                </span>
              </label>
            </div>
          </div>

          <div className="grid gap-3 md:grid-cols-2">
            <div className="space-y-1 rounded-lg border border-border bg-surface-muted/50 p-3">
              <p className="text-[11px] font-semibold text-text-muted">{d.previewBefore}</p>
              <p className="max-h-40 overflow-y-auto whitespace-pre-wrap text-xs leading-relaxed text-text-secondary">
                {currentTargetText.trim() || d.previewEmpty}
              </p>
            </div>
            <div className="space-y-1 rounded-lg border border-success/40 bg-success/5 p-3">
              <p className="flex items-center gap-1 text-[11px] font-semibold text-success">
                <CheckCircle2 className="h-3 w-3" />
                {d.previewAfter}
              </p>
              <p className="max-h-40 overflow-y-auto whitespace-pre-wrap text-xs leading-relaxed text-foreground">
                {preview.nextText}
              </p>
            </div>
          </div>
        </div>

        <div className="mt-5 flex flex-wrap items-center justify-end gap-2 border-t border-border pt-4">
          <Button type="button" variant="outline" size="sm" disabled={isSyncing} onClick={onClose}>
            {d.cancelBtn}
          </Button>
          <Button
            type="button"
            size="sm"
            disabled={!canConfirm}
            onClick={() =>
              onConfirm({
                target_section: section,
                target_item_id: section === "experience" ? experienceId : null,
                mode,
              })
            }
          >
            {isSyncing ? (
              <Loader2 className="mr-1.5 h-4 w-4 animate-spin" />
            ) : (
              <RefreshCw className="mr-1.5 h-4 w-4" />
            )}
            {isSyncing ? d.syncingBtn : d.confirmBtn}
          </Button>
        </div>
      </div>
    </div>
  );
}
