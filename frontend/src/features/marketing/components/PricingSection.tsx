"use client";

import { CheckCircle2, Crown, Sparkles, Zap } from "lucide-react";
import Link from "next/link";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { getMarketingDict, useI18n } from "@/lib/i18n";

export function PricingSection() {
  const { locale } = useI18n();
  const t = getMarketingDict(locale).pricing;

  return (
    <section id="pricing" className="border-t border-border py-16">
      <div className="mb-10 text-center">
        <h2 className="text-2xl font-bold tracking-tight text-foreground lg:text-3xl">
          {t.heading}
        </h2>
        <p className="mt-2 text-sm text-text-secondary">{t.subheading}</p>
      </div>

      <div className="mx-auto grid max-w-7xl gap-5 md:grid-cols-2 xl:grid-cols-4">
        <Card className="flex flex-col justify-between">
          <div>
            <CardHeader>
              <div className="min-h-[1.75rem]">
                <Badge variant="outline" className="text-[11px]">
                  {locale === "vi" ? "Khởi đầu" : "Starter"}
                </Badge>
              </div>
              <CardTitle className="mt-1.5 min-h-[2.75rem] text-lg leading-snug">
                {t.freeTitle}
              </CardTitle>
              <div className="mt-2 flex items-baseline gap-1">
                <span className="font-mono text-3xl font-bold">0</span>
                <span className="text-sm text-text-secondary">{t.freePerMonth}</span>
              </div>
            </CardHeader>
            <CardContent className="space-y-4">
              <ul className="space-y-2.5 text-sm text-text-secondary">
                {t.freeFeatures.map((item) => (
                  <li key={item} className="flex items-start gap-2">
                    <CheckCircle2 className="mt-0.5 h-4 w-4 shrink-0 text-success" />
                    <span>{item}</span>
                  </li>
                ))}
              </ul>
            </CardContent>
          </div>
          <CardContent className="pt-0">
            <Button variant="outline" className="w-full" asChild>
              <Link href="/register">{t.freeCta}</Link>
            </Button>
          </CardContent>
        </Card>

        <Card className="flex flex-col justify-between border-warning/40">
          <div>
            <CardHeader>
              <div className="min-h-[1.75rem]">
                <Badge variant="warning" className="text-[11px]">
                  {t.jobHuntBadge}
                </Badge>
              </div>
              <CardTitle className="mt-1.5 flex min-h-[2.75rem] items-start gap-1.5 text-lg leading-snug">
                <Zap className="mt-1 h-4 w-4 shrink-0 text-warning" />
                <span>{t.jobHuntTitle}</span>
              </CardTitle>
              <div className="mt-2 flex items-baseline gap-1">
                <span className="font-mono text-3xl font-bold text-foreground">
                  {locale === "vi" ? "49.000" : "49,000"}
                </span>
                <span className="text-sm text-text-secondary">{t.jobHuntDuration}</span>
              </div>
            </CardHeader>
            <CardContent className="space-y-4">
              <ul className="space-y-2.5 text-sm text-foreground">
                {t.jobHuntFeatures.map((item) => (
                  <li key={item} className="flex items-start gap-2">
                    <CheckCircle2 className="mt-0.5 h-4 w-4 shrink-0 text-success" />
                    <span>{item}</span>
                  </li>
                ))}
              </ul>
            </CardContent>
          </div>
          <CardContent className="pt-0">
            <Button variant="outline" className="w-full" asChild>
              <Link href="/register">{t.jobHuntCta}</Link>
            </Button>
          </CardContent>
        </Card>

        <Card className="flex flex-col justify-between border-primary shadow-md">
          <div>
            <CardHeader>
              <div className="min-h-[1.75rem]">
                <Badge variant="ai" className="gap-1 text-[11px]">
                  <Sparkles className="h-3 w-3" />
                  {t.popular}
                </Badge>
              </div>
              <CardTitle className="mt-1.5 min-h-[2.75rem] text-lg leading-snug">
                {t.premiumTitle}
              </CardTitle>
              <div className="mt-2 flex items-baseline gap-1">
                <span className="font-mono text-3xl font-bold text-primary">
                  {locale === "vi" ? "99.000" : "99,000"}
                </span>
                <span className="text-sm text-text-secondary">{t.perMonth}</span>
              </div>
            </CardHeader>
            <CardContent className="space-y-4">
              <ul className="space-y-2.5 text-sm text-foreground">
                {t.premiumFeatures.map((item) => (
                  <li key={item} className="flex items-start gap-2">
                    <CheckCircle2 className="mt-0.5 h-4 w-4 shrink-0 text-success" />
                    <span>{item}</span>
                  </li>
                ))}
              </ul>
            </CardContent>
          </div>
          <CardContent className="pt-0">
            <Button className="w-full" asChild>
              <Link href="/register">{t.premiumCta}</Link>
            </Button>
          </CardContent>
        </Card>

        <Card className="flex flex-col justify-between border-ai-accent/40 bg-ai-soft/20">
          <div>
            <CardHeader>
              <div className="min-h-[1.75rem]">
                <Badge variant="ai" className="text-[11px]">
                  {t.proBadge}
                </Badge>
              </div>
              <CardTitle className="mt-1.5 flex min-h-[2.75rem] items-start gap-1.5 text-lg leading-snug">
                <Crown className="mt-1 h-4 w-4 shrink-0 text-ai-accent" />
                <span>{t.proTitle}</span>
              </CardTitle>
              <div className="mt-2 flex items-baseline gap-1">
                <span className="font-mono text-3xl font-bold text-ai-accent">
                  {locale === "vi" ? "299.000" : "299,000"}
                </span>
                <span className="text-sm text-text-secondary">{t.perMonth}</span>
              </div>
            </CardHeader>
            <CardContent className="space-y-4">
              <ul className="space-y-2.5 text-sm text-foreground">
                {t.proFeatures.map((item) => (
                  <li key={item} className="flex items-start gap-2">
                    <CheckCircle2 className="mt-0.5 h-4 w-4 shrink-0 text-success" />
                    <span>{item}</span>
                  </li>
                ))}
              </ul>
            </CardContent>
          </div>
          <CardContent className="pt-0">
            <Button variant="outline" className="w-full border-ai-accent/40 text-ai-accent hover:bg-ai-soft" asChild>
              <Link href="/register">{t.proCta}</Link>
            </Button>
          </CardContent>
        </Card>
      </div>
    </section>
  );
}
