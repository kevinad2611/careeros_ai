"use client";

import { CheckCircle2, Sparkles } from "lucide-react";
import { Badge } from "@/components/ui/badge";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { getMarketingDict, useI18n } from "@/lib/i18n";

export function HeroPreviewCard() {
  const { locale } = useI18n();
  const t = getMarketingDict(locale).preview;

  return (
    <Card className="min-w-0 overflow-hidden border-border shadow-md">
      <CardHeader className="flex flex-row flex-wrap items-start justify-between gap-2 border-b border-border pb-4">
        <div className="min-w-0 flex-1">
          <p className="text-xs font-medium text-text-secondary">{t.caption}</p>
          <CardTitle className="mt-1 break-words text-base">
            IT Support → Cloud Security Engineer
          </CardTitle>
        </div>
        <Badge variant="success" className="shrink-0 font-mono text-xs sm:text-sm">
          ATS 86/100
        </Badge>
      </CardHeader>

      <CardContent className="space-y-5 pt-5">
        <div className="space-y-2.5">
          {t.metrics.map((metric) => (
            <div key={metric.label} className="space-y-1">
              <div className="flex justify-between text-xs">
                <span className="text-text-secondary">{metric.label}</span>
                <span className="font-mono font-semibold text-foreground">
                  {metric.value}%
                </span>
              </div>
              <div className="h-2 w-full rounded-full bg-surface-muted">
                <div
                  className="h-full rounded-full bg-primary"
                  style={{ width: `${metric.value}%` }}
                />
              </div>
            </div>
          ))}
        </div>

        <div className="rounded-lg border border-border bg-surface-muted/60 p-4">
          <div className="mb-2.5 flex items-center gap-1.5 text-xs font-semibold text-ai-accent">
            <Sparkles className="h-3.5 w-3.5" />
            {t.roadmapTitle}
          </div>
          <ul className="space-y-2 text-xs text-foreground">
            {t.roadmap.map((step) => (
              <li key={step} className="flex items-center gap-2">
                <CheckCircle2 className="h-3.5 w-3.5 shrink-0 text-success" />
                <span>{step}</span>
              </li>
            ))}
          </ul>
        </div>
      </CardContent>
    </Card>
  );
}
