"use client";

import {
  AlertTriangle,
  ArrowRight,
  Check,
  CheckCircle2,
  Copy,
  FileCheck2,
  FileSearch,
  History,
  Mail,
  RefreshCw,
  Sparkles,
  Upload,
} from "lucide-react";
import Link from "next/link";
import { useEffect, useMemo, useState, type FormEvent } from "react";
import { toast } from "sonner";
import { AiProgressStepper } from "@/components/shared/AiProgressStepper";
import { OutputLanguageSelector } from "@/components/shared/OutputLanguageSelector";
import { Alert } from "@/components/ui/alert";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import type { ProfileResponse } from "@/features/profile/schemas";
import { ApiClientError } from "@/lib/api-client";
import { getResumeDict, useI18n, type Locale } from "@/lib/i18n";
import {
  useMatchResumeJdMutation,
  useResumeJdMatchesQuery,
  useSyncJdSuggestionMutation,
} from "../hooks/use-resume";
import type {
  JDSuggestionRecord,
  JDSyncMode,
  JDSyncSection,
  ResumeJDMatchResponse,
  ResumeListItem,
} from "../schemas";
import { JdSyncDialog } from "./JdSyncDialog";

interface JobMatchPanelProps {
  resumes: ResumeListItem[];
  profile: ProfileResponse | undefined;
  selectedResumeId: string;
  onSelectResumeId: (id: string) => void;
  jobTitle: string;
  onJobTitleChange: (value: string) => void;
  jobDescription: string;
  onJobDescriptionChange: (value: string) => void;
  language: Locale;
  onLanguageChange: (lang: Locale) => void;
  result: ResumeJDMatchResponse | null;
  onResult: (res: ResumeJDMatchResponse | null) => void;
  onGoToStep1: () => void;
  onGoToStep2: () => void;
  onContinueToStep4: () => void;
  onQuotaExceeded: (reason?: string) => void;
}

export function JobMatchPanel({
  resumes,
  profile,
  selectedResumeId,
  onSelectResumeId,
  jobTitle,
  onJobTitleChange,
  jobDescription,
  onJobDescriptionChange,
  language,
  onLanguageChange,
  result,
  onResult,
  onGoToStep1,
  onGoToStep2,
  onContinueToStep4,
  onQuotaExceeded,
}: JobMatchPanelProps) {
  const { locale } = useI18n();
  const dict = getResumeDict(locale);
  const t = dict.jdMatch;
  const w = dict.workflow;
  const dateLocale = locale === "vi" ? "vi-VN" : "en-US";

  const effectiveResumeId = selectedResumeId || resumes[0]?.resume_id || "";
  const matchMutation = useMatchResumeJdMutation();
  const historyQuery = useResumeJdMatchesQuery(effectiveResumeId || null);
  const syncMutation = useSyncJdSuggestionMutation(effectiveResumeId || null);

  const [formError, setFormError] = useState<string | null>(null);
  const [copiedIdx, setCopiedIdx] = useState<number | null>(null);
  const [syncTarget, setSyncTarget] = useState<JDSuggestionRecord | null>(null);

  const historyMatches = useMemo(() => historyQuery.data ?? [], [historyQuery.data]);

  // Auto-load the latest persisted JD match for the selected CV (survives page reload & CV switch)
  useEffect(() => {
    if (!effectiveResumeId) return;
    if (historyQuery.isLoading) return;
    if (historyMatches.length === 0) {
      if (result && result.resume_id !== effectiveResumeId) {
        onResult(null);
      }
      return;
    }
    const existingInHistory = result
      ? historyMatches.find((m) => m.match_id === result.match_id)
      : null;
    if (existingInHistory) {
      // Keep fresh sync_status from server query when updated
      if (existingInHistory !== result) {
        onResult(existingInHistory);
      }
      return;
    }
    if (!result || result.resume_id !== effectiveResumeId) {
      const latest = historyMatches[0];
      if (latest) {
        onResult(latest);
      }
    }
  }, [effectiveResumeId, historyMatches, historyQuery.isLoading, onResult, result]);

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setFormError(null);
    if (!effectiveResumeId) {
      setFormError(t.noResumeNotice);
      return;
    }
    if (jobDescription.trim().length < 40) {
      setFormError(t.jdTooShort);
      return;
    }

    try {
      const res = await matchMutation.mutateAsync({
        resume_id: effectiveResumeId,
        job_title: jobTitle.trim() || undefined,
        job_description: jobDescription.trim(),
        language,
      });
      onResult(res);
    } catch (error) {
      if (error instanceof ApiClientError && error.status === 402) {
        onQuotaExceeded(error.message);
      }
    }
  }

  function handleSelectHistoryMatch(matchId: string) {
    const found = historyMatches.find((m) => m.match_id === matchId);
    if (!found) return;
    onResult(found);
    if (found.job_title) {
      onJobTitleChange(found.job_title);
    }
    if (found.job_description) {
      onJobDescriptionChange(found.job_description);
    }
  }

  async function handleConfirmSync(payload: {
    target_section: JDSyncSection;
    target_item_id: string | null;
    mode: JDSyncMode;
  }) {
    if (!result || !syncTarget) return;
    try {
      const syncRes = await syncMutation.mutateAsync({
        matchId: result.match_id,
        suggestionId: syncTarget.id,
        target_section: payload.target_section,
        target_item_id: payload.target_item_id,
        mode: payload.mode,
      });
      // Immediately reflect synced state in active view
      onResult({
        ...result,
        rewrite_suggestions: result.rewrite_suggestions.map((s) =>
          s.id === syncRes.suggestion.id ? syncRes.suggestion : s,
        ),
      });
      setSyncTarget(null);
    } catch {
      // Error toast already handled by useSyncJdSuggestionMutation
    }
  }

  async function handleCopyRewrite(idx: number, text: string) {
    await navigator.clipboard.writeText(text);
    setCopiedIdx(idx);
    toast.success(t.copiedToast);
    window.setTimeout(() => setCopiedIdx(null), 2000);
  }

  function formatTargetDestination(item: JDSuggestionRecord): string {
    if (item.target_profile_section === "summary") {
      return t.summaryTargetLabel;
    }
    if (item.target_profile_section === "experience" && item.target_label) {
      return `${t.experienceTargetPrefix} ${item.target_label}`;
    }
    return t.targetUnresolvedLabel;
  }

  const scoreTone = result
    ? result.match_score >= 75
      ? "text-success"
      : result.match_score >= 55
        ? "text-warning"
        : "text-error"
    : "text-foreground";

  return (
    <div className="space-y-6">
      <Card>
        <CardHeader className="space-y-1">
          <div className="flex flex-wrap items-center gap-2">
            <CardTitle className="flex items-center gap-2 text-base">
              <FileSearch className="h-5 w-5 text-primary" />
              {w.stepPrefix} 3 · {t.cardTitle}
            </CardTitle>
            <Badge variant="outline" className="text-[11px]">
              {w.optionalTag}
            </Badge>
          </div>
          <p className="text-xs text-text-secondary">{t.cardSubtitle}</p>
        </CardHeader>
        <CardContent>
          {resumes.length === 0 ? (
            <Alert variant="warning">
              <div className="space-y-3">
                <div>
                  <p className="font-semibold text-foreground">{w.jdNeedsCvTitle}</p>
                  <p className="mt-0.5 text-xs text-text-secondary">{w.jdNeedsCvDesc}</p>
                </div>
                <div className="flex flex-wrap gap-2">
                  <Button type="button" size="sm" onClick={onGoToStep1}>
                    <FileCheck2 className="mr-1.5 h-3.5 w-3.5" />
                    {w.goStep1Btn}
                  </Button>
                  <Button type="button" size="sm" variant="outline" onClick={onGoToStep2}>
                    <Upload className="mr-1.5 h-3.5 w-3.5" />
                    {w.goStep2Btn}
                  </Button>
                </div>
              </div>
            </Alert>
          ) : (
            <form onSubmit={handleSubmit} className="space-y-4">
              {formError ? <Alert variant="error">{formError}</Alert> : null}

              <div className="grid gap-4 lg:grid-cols-12">
                <div className="space-y-1.5 lg:col-span-6">
                  <Label htmlFor="jd-resume-select">{t.selectResumeLabel}</Label>
                  <select
                    id="jd-resume-select"
                    value={effectiveResumeId}
                    onChange={(e) => onSelectResumeId(e.target.value)}
                    className="flex h-10 w-full rounded-md border border-border bg-surface px-3 py-2 text-sm text-foreground focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-primary"
                  >
                    {resumes.map((r) => (
                      <option key={r.resume_id} value={r.resume_id}>
                        {r.file_name}
                        {typeof r.latest_ats_score === "number"
                          ? ` (ATS ${r.latest_ats_score}/100)`
                          : ""}
                      </option>
                    ))}
                  </select>
                </div>

                <div className="space-y-1.5 lg:col-span-6">
                  <Label htmlFor="jd-job-title">{t.jobTitleLabel}</Label>
                  <Input
                    id="jd-job-title"
                    value={jobTitle}
                    onChange={(e) => onJobTitleChange(e.target.value)}
                    placeholder={t.jobTitlePlaceholder}
                  />
                </div>
              </div>

              <div className="space-y-1.5">
                <Label htmlFor="jd-textarea">{t.jdLabel} *</Label>
                <textarea
                  id="jd-textarea"
                  rows={6}
                  value={jobDescription}
                  onChange={(e) => onJobDescriptionChange(e.target.value)}
                  placeholder={t.jdPlaceholder}
                  className="w-full rounded-md border border-border bg-surface px-3 py-2 text-sm text-foreground placeholder:text-text-muted focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-primary"
                />
              </div>

              <div className="grid gap-4 lg:grid-cols-12">
                <div className="lg:col-span-7">
                  <OutputLanguageSelector
                    id="jd-match-language"
                    label={t.languageLabel}
                    value={language}
                    onChange={onLanguageChange}
                    disabled={matchMutation.isPending}
                  />
                </div>
                <div className="flex items-end lg:col-span-5">
                  <Button
                    type="submit"
                    className="w-full"
                    disabled={matchMutation.isPending}
                  >
                    <Sparkles className="mr-2 h-4 w-4" />
                    {t.submitCta}
                  </Button>
                </div>
              </div>
            </form>
          )}
        </CardContent>
      </Card>

      {historyMatches.length > 0 ? (
        <Card className="border-border bg-surface-muted/30">
          <CardContent className="flex flex-col gap-3 p-4 sm:flex-row sm:items-center sm:justify-between">
            <div className="flex items-center gap-2">
              <History className="h-4 w-4 text-primary" />
              <Label htmlFor="jd-history-select" className="text-xs font-semibold text-foreground">
                {t.historyBarLabel}
              </Label>
              <Badge variant="outline" className="font-mono text-[10px]">
                {t.historyCountBadge(historyMatches.length)}
              </Badge>
            </div>
            <select
              id="jd-history-select"
              value={result?.match_id ?? ""}
              onChange={(e) => handleSelectHistoryMatch(e.target.value)}
              className="flex h-9 w-full rounded-md border border-border bg-surface px-3 py-1 text-xs text-foreground focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-primary sm:max-w-md"
            >
              {historyMatches.map((m) => (
                <option key={m.match_id} value={m.match_id}>
                  {(m.job_title || t.historyDefaultJobTitle)} · {m.match_score}% ·{" "}
                  {m.language.toUpperCase()} ·{" "}
                  {new Date(m.created_at).toLocaleDateString(dateLocale)}
                </option>
              ))}
            </select>
          </CardContent>
        </Card>
      ) : null}

      {matchMutation.isPending ? (
        <AiProgressStepper title={t.stepperTitle} steps={t.steps} />
      ) : result ? (
        <div className="space-y-5">
          <Card className="border-primary/30 bg-primary-soft/30">
            <CardContent className="flex flex-col gap-3 p-4 sm:flex-row sm:items-center sm:justify-between">
              <p className="text-xs font-semibold text-foreground">{w.afterJdTitle}</p>
              <Button type="button" size="sm" onClick={onContinueToStep4}>
                <Mail className="mr-1.5 h-4 w-4" />
                <span>{w.continueToStep4FromJdCta}</span>
                <ArrowRight className="ml-1.5 h-4 w-4" />
              </Button>
            </CardContent>
          </Card>

          <Card>
            <CardContent className="flex flex-col gap-4 p-5 sm:flex-row sm:items-center sm:justify-between">
              <div className="space-y-1">
                <p className="text-xs font-semibold uppercase tracking-wide text-text-secondary">
                  {t.scoreTitle} · {result.file_name}
                  {result.job_title ? ` · ${result.job_title}` : ""}
                </p>
                <p className="text-sm leading-relaxed text-foreground">{result.summary}</p>
              </div>
              <div className="shrink-0 text-left sm:text-right">
                <p className={`font-mono text-4xl font-extrabold ${scoreTone}`}>
                  {result.match_score}%
                </p>
                <Badge variant="outline" className="mt-1 font-mono text-[10px]">
                  {result.model_used} · {(result.latency_ms / 1000).toFixed(1)}s
                </Badge>
              </div>
            </CardContent>
          </Card>

          <div className="grid gap-5 md:grid-cols-2">
            <Card className="border-success/30">
              <CardHeader className="pb-2">
                <CardTitle className="flex items-center gap-2 text-sm text-success">
                  <CheckCircle2 className="h-4 w-4" />
                  {t.matchedKeywords} ({result.matched_keywords.length})
                </CardTitle>
              </CardHeader>
              <CardContent className="flex flex-wrap gap-1.5">
                {result.matched_keywords.map((kw) => (
                  <Badge key={kw} variant="success">
                    {kw}
                  </Badge>
                ))}
              </CardContent>
            </Card>

            <Card className="border-error/30">
              <CardHeader className="pb-2">
                <CardTitle className="flex items-center gap-2 text-sm text-error">
                  <AlertTriangle className="h-4 w-4" />
                  {t.missingKeywords} ({result.missing_keywords.length})
                </CardTitle>
              </CardHeader>
              <CardContent className="flex flex-wrap gap-1.5">
                {result.missing_keywords.map((kw) => (
                  <Badge key={kw} variant="error">
                    {kw}
                  </Badge>
                ))}
              </CardContent>
            </Card>
          </div>

          <Card>
            <CardHeader>
              <CardTitle className="text-base">{t.rewritesTitle}</CardTitle>
            </CardHeader>
            <CardContent className="space-y-4">
              {result.rewrite_suggestions.map((item, idx) => {
                const isSynced = item.sync_status === "synced";
                return (
                  <div
                    key={item.id}
                    className="space-y-2.5 rounded-xl border border-border p-4"
                  >
                    <div className="flex flex-wrap items-center justify-between gap-2">
                      <div className="flex flex-wrap items-center gap-1.5">
                        <Badge variant="ai">{item.section}</Badge>
                        <Badge variant="outline" className="text-[11px]">
                          {t.targetBadgePrefix} {formatTargetDestination(item)}
                        </Badge>
                        {isSynced ? (
                          <Badge variant="success" className="gap-1 text-[11px]">
                            <CheckCircle2 className="h-3 w-3" />
                            {t.syncedBadge}
                          </Badge>
                        ) : null}
                      </div>

                      <div className="flex flex-wrap items-center gap-1.5">
                        <Button
                          type="button"
                          size="sm"
                          variant="outline"
                          className="h-7 px-2.5 text-[11px]"
                          onClick={() => void handleCopyRewrite(idx, item.suggested_rewrite)}
                        >
                          {copiedIdx === idx ? (
                            <Check className="mr-1 h-3 w-3 text-success" />
                          ) : (
                            <Copy className="mr-1 h-3 w-3" />
                          )}
                          {t.copyBtn}
                        </Button>
                        <Button
                          type="button"
                          size="sm"
                          variant={isSynced ? "outline" : "default"}
                          className="h-7 px-2.5 text-[11px]"
                          onClick={() => setSyncTarget(item)}
                        >
                          <RefreshCw className="mr-1 h-3 w-3" />
                          {isSynced ? t.resyncBtn : t.syncBtn}
                        </Button>
                      </div>
                    </div>

                    <div className="grid gap-3 md:grid-cols-2">
                      <div className="rounded-lg bg-surface-muted/60 p-3">
                        <p className="mb-1 text-[11px] font-semibold text-text-muted">
                          {t.currentLabel}
                        </p>
                        <p className="text-xs leading-relaxed text-text-secondary">
                          {item.current_excerpt}
                        </p>
                      </div>
                      <div className="rounded-lg border border-success/30 bg-success/5 p-3">
                        <p className="mb-1 text-[11px] font-semibold text-success">
                          {t.suggestedLabel}
                        </p>
                        <p className="text-xs leading-relaxed text-foreground">
                          {item.suggested_rewrite}
                        </p>
                      </div>
                    </div>

                    <div className="flex flex-wrap items-center justify-between gap-2 text-xs text-text-secondary">
                      <p>
                        <span className="font-semibold text-foreground">{t.reasonLabel}</span>{" "}
                        {item.reason}
                      </p>
                      {isSynced ? (
                        <Link
                          href="/profile"
                          className="shrink-0 font-semibold text-primary hover:underline"
                        >
                          {t.viewInProfileLink}
                        </Link>
                      ) : null}
                    </div>
                  </div>
                );
              })}
            </CardContent>
          </Card>
        </div>
      ) : null}

      <JdSyncDialog
        open={Boolean(syncTarget)}
        suggestion={syncTarget}
        profile={profile}
        isSyncing={syncMutation.isPending}
        onClose={() => setSyncTarget(null)}
        onConfirm={(payload) => void handleConfirmSync(payload)}
      />
    </div>
  );
}
