"use client";

import {
  CheckCircle2,
  CircleDot,
  FileCheck2,
  FileSearch,
  Lock,
  Mail,
  Upload,
} from "lucide-react";
import { Badge } from "@/components/ui/badge";
import { getResumeDict, useI18n } from "@/lib/i18n";
import { cn } from "@/lib/utils";

export type ResumeWorkflowStep = "generate" | "analyze" | "jd-match" | "cover-letter";

interface ResumeStepperHeaderProps {
  activeStep: ResumeWorkflowStep;
  hasAnyResume: boolean;
  hasGeneratedInSession: boolean;
  hasAnalyzed: boolean;
  hasJdMatched: boolean;
  selectedResumeName: string | null;
  onSelectStep: (step: ResumeWorkflowStep) => void;
}

export function ResumeStepperHeader({
  activeStep,
  hasAnyResume,
  hasGeneratedInSession,
  hasAnalyzed,
  hasJdMatched,
  selectedResumeName,
  onSelectStep,
}: ResumeStepperHeaderProps) {
  const { locale } = useI18n();
  const w = getResumeDict(locale).workflow;

  const steps: {
    id: ResumeWorkflowStep;
    number: number;
    title: string;
    desc: string;
    icon: typeof FileCheck2;
    done: boolean;
    optional: boolean;
    needsCv: boolean;
  }[] = [
    {
      id: "generate",
      number: 1,
      title: w.stepTitles.generate,
      desc: w.stepShortDesc.generate,
      icon: FileCheck2,
      done: hasGeneratedInSession || hasAnyResume,
      optional: false,
      needsCv: false,
    },
    {
      id: "analyze",
      number: 2,
      title: w.stepTitles.analyze,
      desc: w.stepShortDesc.analyze,
      icon: Upload,
      done: hasAnalyzed,
      optional: false,
      needsCv: false,
    },
    {
      id: "jd-match",
      number: 3,
      title: w.stepTitles.jdMatch,
      desc: w.stepShortDesc.jdMatch,
      icon: FileSearch,
      done: hasJdMatched,
      optional: true,
      needsCv: !hasAnyResume,
    },
    {
      id: "cover-letter",
      number: 4,
      title: w.stepTitles.coverLetter,
      desc: w.stepShortDesc.coverLetter,
      icon: Mail,
      done: false,
      optional: true,
      needsCv: false,
    },
  ];

  return (
    <div className="space-y-3">
      {/* Two clear entry shortcuts for beginners vs returning users */}
      <div className="grid gap-2.5 sm:grid-cols-2">
        <button
          type="button"
          onClick={() => onSelectStep("generate")}
          className={cn(
            "flex items-start gap-3 rounded-xl border p-3.5 text-left transition-all",
            activeStep === "generate"
              ? "border-primary bg-primary-soft/70 ring-1 ring-primary/30"
              : "border-border bg-surface hover:border-primary/40 hover:bg-surface-muted/40",
          )}
        >
          <span className="mt-0.5 flex h-8 w-8 shrink-0 items-center justify-center rounded-lg bg-primary text-white">
            <FileCheck2 className="h-4 w-4" />
          </span>
          <div className="min-w-0 space-y-0.5">
            <div className="flex flex-wrap items-center gap-1.5">
              <p className="text-xs font-bold text-foreground">{w.entryNewTitle}</p>
              {!hasAnyResume ? (
                <Badge variant="ai" className="text-[10px]">
                  {w.recommendedTag}
                </Badge>
              ) : null}
            </div>
            <p className="text-[11px] leading-relaxed text-text-secondary">{w.entryNewDesc}</p>
          </div>
        </button>

        <button
          type="button"
          onClick={() => onSelectStep("analyze")}
          className={cn(
            "flex items-start gap-3 rounded-xl border p-3.5 text-left transition-all",
            activeStep === "analyze"
              ? "border-primary bg-primary-soft/70 ring-1 ring-primary/30"
              : "border-border bg-surface hover:border-primary/40 hover:bg-surface-muted/40",
          )}
        >
          <span className="mt-0.5 flex h-8 w-8 shrink-0 items-center justify-center rounded-lg bg-surface-muted text-primary">
            <Upload className="h-4 w-4" />
          </span>
          <div className="min-w-0 space-y-0.5">
            <p className="text-xs font-bold text-foreground">{w.entryExistingTitle}</p>
            <p className="text-[11px] leading-relaxed text-text-secondary">{w.entryExistingDesc}</p>
          </div>
        </button>
      </div>

      {/* 4-Step Progress Stepper */}
      <div
        role="tablist"
        aria-label={w.quickEntryTitle}
        className="grid gap-2.5 sm:grid-cols-2 lg:grid-cols-4"
      >
        {steps.map((step) => {
          const isActive = activeStep === step.id;
          const Icon = step.icon;

          return (
            <button
              key={step.id}
              type="button"
              role="tab"
              aria-selected={isActive}
              onClick={() => onSelectStep(step.id)}
              className={cn(
                "flex min-w-0 flex-col gap-1.5 rounded-xl border px-3.5 py-3 text-left transition-all",
                isActive
                  ? "border-primary bg-primary-soft/80 ring-2 ring-primary/25"
                  : step.needsCv
                    ? "border-border bg-surface-muted/40 opacity-80 hover:border-warning/60"
                    : "border-border bg-surface hover:border-primary/40 hover:bg-surface-muted/40",
              )}
            >
              <div className="flex items-center justify-between gap-2">
                <span className="inline-flex items-center gap-1.5 font-mono text-[11px] font-semibold">
                  {step.done && !isActive ? (
                    <CheckCircle2 className="h-3.5 w-3.5 text-success" />
                  ) : step.needsCv && !isActive ? (
                    <Lock className="h-3.5 w-3.5 text-warning" />
                  ) : isActive ? (
                    <CircleDot className="h-3.5 w-3.5 text-primary" />
                  ) : (
                    <Icon className="h-3.5 w-3.5 text-text-secondary" />
                  )}
                  <span className={isActive ? "text-primary" : "text-text-secondary"}>
                    {w.stepPrefix} {step.number}
                  </span>
                </span>

                {isActive ? (
                  <Badge variant="ai" className="text-[10px]">
                    {w.statusActive}
                  </Badge>
                ) : step.needsCv ? (
                  <Badge variant="warning" className="text-[10px]">
                    {w.statusNeedsCv}
                  </Badge>
                ) : step.done ? (
                  <Badge variant="success" className="text-[10px]">
                    {w.statusDone}
                  </Badge>
                ) : step.optional ? (
                  <Badge variant="outline" className="text-[10px]">
                    {w.optionalTag}
                  </Badge>
                ) : null}
              </div>

              <p
                className={cn(
                  "truncate text-xs font-bold",
                  isActive ? "text-primary" : "text-foreground",
                )}
              >
                {step.title}
              </p>
              <p className="truncate text-[11px] text-text-secondary">{step.desc}</p>
            </button>
          );
        })}
      </div>

      {selectedResumeName ? (
        <div className="flex flex-wrap items-center gap-2 rounded-lg border border-border bg-surface-muted/40 px-3.5 py-2 text-xs">
          <span className="font-medium text-text-secondary">{w.activeCvLabel}</span>
          <Badge variant="outline" className="max-w-full truncate font-mono text-[11px]">
            {selectedResumeName}
          </Badge>
        </div>
      ) : null}
    </div>
  );
}
