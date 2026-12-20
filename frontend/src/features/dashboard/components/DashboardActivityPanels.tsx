"use client";

import { CheckCircle2, Circle, Compass, FilePenLine, FileText, Loader2 } from "lucide-react";
import Link from "next/link";
import { useState } from "react";
import { EmptyState } from "@/components/shared/EmptyState";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Skeleton } from "@/components/ui/skeleton";
import { useToggleMilestoneMutation } from "@/features/career/hooks/use-career";
import { localizeRoadmapMilestone } from "@/features/career/roadmap-i18n";
import type { CareerState } from "@/features/career/schemas";
import type { ResumeListItem } from "@/features/resume/schemas";
import { getDashboardDict, useI18n } from "@/lib/i18n";

interface DashboardActivityPanelsProps {
  resumes: ResumeListItem[] | undefined;
  career: CareerState | undefined;
  isResumesLoading: boolean;
  isCareerLoading: boolean;
}

function getAtsBadgeVariant(score: number): "success" | "warning" | "error" {
  if (score >= 75) return "success";
  if (score >= 50) return "warning";
  return "error";
}

export function DashboardActivityPanels({
  resumes,
  career,
  isResumesLoading,
  isCareerLoading,
}: DashboardActivityPanelsProps) {
  const { locale, isVi } = useI18n();
  const p = getDashboardDict(locale).panels;
  const dateLocale = isVi ? "vi-VN" : "en-US";
  const toggleMutation = useToggleMilestoneMutation();
  const [togglingIndex, setTogglingIndex] = useState<number | null>(null);

  const recentResumes = resumes?.slice(0, 4) ?? [];
  const roadmap = career?.latest_roadmap ?? null;
  const indexedMilestones = roadmap
    ? roadmap.roadmap.map((step, originalIndex) => ({ step, originalIndex }))
    : [];
  const completedCount = indexedMilestones.filter((item) => item.step.completed).length;
  const totalCount = indexedMilestones.length;
  const upcomingActions = [
    ...indexedMilestones.filter((item) => !item.step.completed),
    ...indexedMilestones.filter((item) => item.step.completed),
  ].slice(0, 4);

  function handleToggleMilestone(originalIndex: number, nextCompleted: boolean) {
    if (!roadmap || toggleMutation.isPending) return;
    setTogglingIndex(originalIndex);
    toggleMutation.mutate(
      {
        roadmap_id: roadmap.roadmap_id,
        index: originalIndex,
        completed: nextCompleted,
      },
      {
        onSettled: () => setTogglingIndex(null),
      },
    );
  }

  return (
    <section className="grid gap-6 lg:grid-cols-2">
      {/* PRIMARY COLUMN: ACTIVE ROADMAP ACTIONS (INTERACTIVE EXECUTION LIST) */}
      {isCareerLoading ? (
        <Card>
          <CardHeader>
            <Skeleton className="h-5 w-52" />
          </CardHeader>
          <CardContent className="space-y-3">
            <Skeleton className="h-14 w-full" />
            <Skeleton className="h-14 w-full" />
          </CardContent>
        </Card>
      ) : roadmap && upcomingActions.length > 0 ? (
        <Card className="min-w-0 overflow-hidden">
          <CardHeader className="flex flex-wrap items-start justify-between gap-2">
            <div className="min-w-0 flex-1 space-y-1">
              <div className="flex flex-wrap items-center gap-2">
                <Compass className="h-4 w-4 shrink-0 text-ai-accent" />
                <CardTitle className="text-base leading-snug">{p.roadmapActionsTitle}</CardTitle>
                <Badge variant="outline" className="font-mono text-[11px]">
                  {completedCount}/{totalCount}
                </Badge>
              </div>
              <p className="text-xs leading-snug text-text-secondary">
                {roadmap.current_role} → {roadmap.target_role}
              </p>
            </div>
            <Button size="sm" variant="ghost" className="shrink-0" asChild>
              <Link href="/career">{p.openRoadmap}</Link>
            </Button>
          </CardHeader>
          <CardContent className="space-y-2.5">
            {upcomingActions.map(({ step, originalIndex }) => {
              const localized = localizeRoadmapMilestone(step, locale);
              const isSavingThis = togglingIndex === originalIndex && toggleMutation.isPending;
              return (
                <div
                  key={`${step.quarter}-${step.month}-${originalIndex}`}
                  className="flex min-w-0 flex-col gap-2.5 rounded-lg border border-border p-3 transition-colors hover:bg-surface-muted/50"
                >
                  <div className="flex min-w-0 items-start gap-2.5">
                    <button
                      type="button"
                      disabled={toggleMutation.isPending}
                      onClick={() => handleToggleMilestone(originalIndex, !step.completed)}
                      aria-label={
                        step.completed
                          ? isVi
                            ? `Bỏ đánh dấu hoàn thành: ${localized.title}`
                            : `Mark incomplete: ${localized.title}`
                          : isVi
                            ? `Đánh dấu hoàn thành: ${localized.title}`
                            : `Mark complete: ${localized.title}`
                      }
                      aria-pressed={step.completed}
                      className="mt-0.5 flex h-5 w-5 shrink-0 items-center justify-center rounded-full text-text-muted transition-colors hover:text-primary focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-primary disabled:opacity-50"
                      title={
                        step.completed
                          ? isVi
                            ? "Bấm để bỏ đánh dấu"
                            : "Click to uncheck"
                          : isVi
                            ? "Bấm để đánh dấu hoàn thành mốc này"
                            : "Click to mark milestone complete"
                      }
                    >
                      {isSavingThis ? (
                        <Loader2 className="h-4 w-4 animate-spin text-primary" />
                      ) : step.completed ? (
                        <CheckCircle2 className="h-4 w-4 text-success" />
                      ) : (
                        <Circle className="h-4 w-4" />
                      )}
                    </button>
                    <Link href="/career" className="min-w-0 flex-1 space-y-1">
                      <div className="flex flex-wrap items-center justify-between gap-2">
                        <Badge
                          variant="outline"
                          className="shrink-0 whitespace-nowrap font-mono text-[10px]"
                        >
                          {step.quarter} · {p.monthPrefix}
                          {step.month}
                        </Badge>
                      </div>
                      <p
                        className={`line-clamp-2 text-sm font-medium leading-snug ${
                          step.completed ? "text-text-secondary line-through" : "text-foreground"
                        }`}
                        title={localized.title}
                      >
                        {localized.title}
                      </p>
                      <p
                        className="line-clamp-2 text-xs leading-relaxed text-text-secondary"
                        title={localized.deliverable}
                      >
                        {p.deliverablePrefix} {localized.deliverable}
                      </p>
                    </Link>
                  </div>

                  <div className="flex justify-end">
                    <Button
                      size="sm"
                      variant="outline"
                      className="h-7 shrink-0 whitespace-nowrap px-2.5 text-[11px]"
                      asChild
                    >
                      <Link href={`/career?draftMilestone=${originalIndex}`}>
                        <FilePenLine className="mr-1 h-3 w-3 text-primary" />
                        {p.draftDeliverable}
                      </Link>
                    </Button>
                  </div>
                </div>
              );
            })}
          </CardContent>
        </Card>
      ) : (
        <EmptyState
          icon={Compass}
          title={p.emptyRoadmapTitle}
          description={p.emptyRoadmapDesc}
          ctaLabel={p.emptyRoadmapCta}
          ctaHref="/career"
        />
      )}

      {/* SECONDARY COLUMN: RECENT CV ANALYSIS HISTORY */}
      {isResumesLoading ? (
        <Card>
          <CardHeader>
            <Skeleton className="h-5 w-48" />
          </CardHeader>
          <CardContent className="space-y-3">
            <Skeleton className="h-14 w-full" />
            <Skeleton className="h-14 w-full" />
          </CardContent>
        </Card>
      ) : recentResumes.length > 0 ? (
        <Card className="min-w-0 overflow-hidden">
          <CardHeader className="flex flex-wrap items-center justify-between gap-2">
            <div className="flex min-w-0 items-center gap-2">
              <FileText className="h-4 w-4 shrink-0 text-primary" />
              <CardTitle className="text-base leading-snug">{p.resumeHistoryTitle}</CardTitle>
            </div>
            <Button size="sm" variant="ghost" className="shrink-0" asChild>
              <Link href="/resume">{p.viewAll}</Link>
            </Button>
          </CardHeader>
          <CardContent className="space-y-2.5">
            {recentResumes.map((item) => (
              <Link
                key={item.resume_id}
                href="/resume"
                className="flex min-w-0 items-center justify-between gap-3 rounded-lg border border-border p-3 transition-colors hover:bg-surface-muted"
              >
                <div className="min-w-0 flex-1">
                  <p className="truncate text-sm font-medium text-foreground" title={item.file_name}>
                    {item.file_name}
                  </p>
                  <p className="font-mono text-xs text-text-secondary">
                    {(item.file_size_bytes / 1024).toFixed(1)} KB ·{" "}
                    {new Date(item.created_at).toLocaleDateString(dateLocale)}
                  </p>
                </div>
                {typeof item.latest_ats_score === "number" ? (
                  <Badge variant={getAtsBadgeVariant(item.latest_ats_score)} className="shrink-0">
                    ATS {item.latest_ats_score}/100
                  </Badge>
                ) : (
                  <Badge variant="outline" className="shrink-0">
                    {p.notScored}
                  </Badge>
                )}
              </Link>
            ))}
          </CardContent>
        </Card>
      ) : (
        <EmptyState
          icon={FileText}
          title={p.emptyResumeTitle}
          description={p.emptyResumeDesc}
          ctaLabel={p.emptyResumeCta}
          ctaHref="/resume"
        />
      )}
    </section>
  );
}
