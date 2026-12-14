"use client";

import { ArrowRight, CheckCircle2, FileDown, FileText, ShieldCheck } from "lucide-react";
import { Alert } from "@/components/ui/alert";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { UserAvatar } from "@/components/shared/UserAvatar";
import { getResumeDict, useI18n } from "@/lib/i18n";
import type { ResumeGenerateFromProfileResponse } from "../schemas";

interface AtsCvPreviewCardProps {
  result: ResumeGenerateFromProfileResponse;
  avatarUrl?: string | null;
  isScoring?: boolean;
  onScoreNow: (resumeId: string, language: "vi" | "en") => void;
}

export function AtsCvPreviewCard({
  result,
  avatarUrl,
  isScoring = false,
  onScoreNow,
}: AtsCvPreviewCardProps) {
  const { locale } = useI18n();
  const resumeDict = getResumeDict(locale);
  const g = resumeDict.generator;
  const w = resumeDict.workflow;
  const doc = result.cv_document;
  const docHeadings = getResumeDict(doc.language).generator.headings;

  const contactParts = [doc.email, doc.location, doc.linkedin_url, doc.github_url].filter(
    (v): v is string => Boolean(v && v.trim()),
  );

  return (
    <div className="space-y-5">
      <Card>
        <CardContent className="flex flex-wrap items-center justify-between gap-3 p-4">
          <div className="flex flex-wrap items-center gap-2">
            <Badge variant="success" className="gap-1.5">
              <ShieldCheck className="h-3.5 w-3.5" />
              {g.groundingBadge(result.grounding_report.verified_facts_count)}
            </Badge>
            <Badge variant="ai" className="font-mono uppercase">
              {result.language === "vi" ? "🇻🇳 VI" : "🇬🇧 EN"}
            </Badge>
            <Badge variant="outline" className="font-mono text-[11px]">
              {result.model_used} · {(result.latency_ms / 1000).toFixed(1)}s
            </Badge>
          </div>

          <div className="flex flex-wrap items-center gap-2">
            <Button size="sm" variant="outline" asChild>
              <a href={result.pdf_url} target="_blank" rel="noreferrer">
                <FileDown className="mr-1.5 h-4 w-4" />
                {g.downloadPdf}
              </a>
            </Button>
            <Button size="sm" variant="outline" asChild>
              <a href={result.docx_url} target="_blank" rel="noreferrer">
                <FileText className="mr-1.5 h-4 w-4" />
                {g.downloadDocx}
              </a>
            </Button>
            <Button
              size="sm"
              disabled={isScoring}
              onClick={() => onScoreNow(result.resume_id, result.language)}
            >
              <span>{w.continueToStep2Cta}</span>
              <ArrowRight className="ml-1.5 h-4 w-4" />
            </Button>
          </div>
        </CardContent>
      </Card>

      {result.grounding_report.filtered_unverified_skills.length > 0 ? (
        <Alert variant="warning">
          {g.filteredSkillsNote(result.grounding_report.filtered_unverified_skills)}
        </Alert>
      ) : null}

      {result.grounding_report.unverified_numbers_detected.length > 0 ? (
        <Alert variant="warning">
          {g.sanitizedNumbersNote(result.grounding_report.unverified_numbers_detected)}
        </Alert>
      ) : null}

      <Card>
        <CardHeader className="pb-2">
          <CardTitle className="text-sm">{g.checklistTitle}</CardTitle>
        </CardHeader>
        <CardContent className="grid gap-2 sm:grid-cols-2">
          {result.ats_checklist.map((item) => (
            <div
              key={item.key}
              className="flex items-start gap-2 rounded-lg border border-border bg-surface-muted/40 p-2.5 text-xs"
            >
              <CheckCircle2 className="mt-0.5 h-4 w-4 shrink-0 text-success" />
              <span className="text-text-secondary">{item.detail}</span>
            </div>
          ))}
        </CardContent>
      </Card>

      <Card className="overflow-hidden border-2 border-border">
        <CardHeader className="border-b border-border bg-surface-muted/50 py-3">
          <CardTitle className="text-xs font-semibold uppercase tracking-wide text-text-secondary">
            {g.previewTitle} · {result.file_name}
          </CardTitle>
        </CardHeader>
        <CardContent className="bg-white p-6 text-slate-900 sm:p-10">
          <div className="mx-auto max-w-[740px] space-y-5 font-sans">
            <div className="flex items-start justify-between gap-4">
              <div className="space-y-1">
                <h2 className="text-2xl font-bold tracking-tight text-slate-950">
                  {doc.full_name}
                </h2>
                <p className="text-sm font-semibold text-blue-700">{doc.headline}</p>
                <p className="break-all text-xs text-slate-600">{contactParts.join(" | ")}</p>
                {doc.taxonomy_path ? (
                  <p className="text-[11px] text-slate-500">{doc.taxonomy_path}</p>
                ) : null}
              </div>
              {result.include_avatar && avatarUrl ? (
                <UserAvatar src={avatarUrl} name={doc.full_name} size="lg" />
              ) : null}
            </div>

            <section className="space-y-1.5">
              <h3 className="border-b border-slate-300 pb-1 text-xs font-bold tracking-wider text-slate-900">
                {docHeadings.summary}
              </h3>
              <p className="text-xs leading-relaxed text-slate-700">{doc.professional_summary}</p>
            </section>

            {doc.skill_groups.length > 0 ? (
              <section className="space-y-1.5">
                <h3 className="border-b border-slate-300 pb-1 text-xs font-bold tracking-wider text-slate-900">
                  {docHeadings.skills}
                </h3>
                <div className="space-y-1 text-xs text-slate-700">
                  {doc.skill_groups.map((grp) => (
                    <p key={grp.category}>
                      <span className="font-semibold text-slate-900">{grp.category}: </span>
                      {grp.skills.join(", ")}
                    </p>
                  ))}
                </div>
              </section>
            ) : null}

            {doc.experiences.length > 0 ? (
              <section className="space-y-2.5">
                <h3 className="border-b border-slate-300 pb-1 text-xs font-bold tracking-wider text-slate-900">
                  {docHeadings.experience}
                </h3>
                <div className="space-y-3">
                  {doc.experiences.map((exp, idx) => (
                    <div key={`${exp.company}-${exp.start_date}-${idx}`} className="space-y-1">
                      <div className="flex flex-wrap items-baseline justify-between gap-2 text-xs">
                        <p className="font-bold text-slate-900">
                          {exp.position} | <span className="font-semibold">{exp.company}</span>
                        </p>
                        <span className="font-mono text-[11px] text-slate-600">
                          {exp.start_date} – {exp.is_current ? docHeadings.present : (exp.end_date ?? "")}
                        </span>
                      </div>
                      {exp.bullets.length > 0 ? (
                        <ul className="list-disc space-y-1 pl-4 text-xs leading-relaxed text-slate-700">
                          {exp.bullets.map((bullet, bIdx) => (
                            <li key={bIdx}>{bullet}</li>
                          ))}
                        </ul>
                      ) : null}
                    </div>
                  ))}
                </div>
              </section>
            ) : null}

            {doc.educations.length > 0 ? (
              <section className="space-y-1.5">
                <h3 className="border-b border-slate-300 pb-1 text-xs font-bold tracking-wider text-slate-900">
                  {docHeadings.education}
                </h3>
                <div className="space-y-1 text-xs text-slate-700">
                  {doc.educations.map((edu, idx) => (
                    <p key={`${edu.institution}-${idx}`}>
                      <span className="font-semibold text-slate-900">
                        {edu.degree}
                        {edu.field_of_study ? ` - ${edu.field_of_study}` : ""}
                      </span>{" "}
                      | {edu.institution}
                      {edu.start_year || edu.end_year
                        ? ` (${edu.start_year ?? ""}${edu.start_year && edu.end_year ? " - " : ""}${edu.end_year ?? ""})`
                        : ""}
                    </p>
                  ))}
                </div>
              </section>
            ) : null}

            {doc.certifications.length > 0 ? (
              <section className="space-y-1.5">
                <h3 className="border-b border-slate-300 pb-1 text-xs font-bold tracking-wider text-slate-900">
                  {docHeadings.certifications}
                </h3>
                <ul className="list-disc space-y-1 pl-4 text-xs text-slate-700">
                  {doc.certifications.map((cert, idx) => (
                    <li key={`${cert.name}-${idx}`}>
                      <span className="font-semibold text-slate-900">{cert.name}</span> |{" "}
                      {cert.issuer}
                      {cert.issue_date ? ` (${cert.issue_date})` : ""}
                    </li>
                  ))}
                </ul>
              </section>
            ) : null}
          </div>
        </CardContent>
      </Card>
    </div>
  );
}
