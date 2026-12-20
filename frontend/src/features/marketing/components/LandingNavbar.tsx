"use client";

import { Sparkles } from "lucide-react";
import Link from "next/link";
import { LanguageSwitcher } from "@/components/shared/LanguageSwitcher";
import { Button } from "@/components/ui/button";
import { getMarketingDict, useI18n } from "@/lib/i18n";

export function LandingNavbar() {
  const { locale } = useI18n();
  const t = getMarketingDict(locale).navbar;

  return (
    <header className="sticky top-0 z-40 overflow-x-clip border-b border-border bg-surface/90 backdrop-blur">
      <div className="mx-auto flex h-14 max-w-7xl items-center justify-between gap-2 px-3 sm:h-16 sm:px-6 lg:px-8">
        <Link
          href="/"
          className="inline-flex shrink-0 items-center gap-2 whitespace-nowrap text-sm font-bold text-foreground sm:text-base"
        >
          <span className="flex h-7 w-7 shrink-0 items-center justify-center rounded-lg bg-primary text-white sm:h-8 sm:w-8">
            <Sparkles className="h-4 w-4" />
          </span>
          <span>CareerOS AI</span>
        </Link>

        <nav className="hidden items-center gap-7 text-sm font-medium text-text-secondary md:flex">
          <a href="#features" className="hover:text-foreground">
            {t.features}
          </a>
          <a href="#roles" className="hover:text-foreground">
            {t.roles}
          </a>
          <a href="#pricing" className="hover:text-foreground">
            {t.pricing}
          </a>
        </nav>

        <div className="flex shrink-0 items-center gap-1.5 sm:gap-2">
          <LanguageSwitcher />
          <Button
            variant="ghost"
            size="sm"
            asChild
            className="hidden h-9 px-3 text-sm sm:inline-flex"
          >
            <Link href="/login" className="whitespace-nowrap">
              {t.login}
            </Link>
          </Button>
          <Button
            size="sm"
            asChild
            className="h-8 px-2.5 text-xs sm:h-9 sm:px-3.5 sm:text-sm"
          >
            <Link href="/register" className="whitespace-nowrap">
              <span className="sm:hidden">{locale === "vi" ? "Bắt đầu" : "Start"}</span>
              <span className="hidden sm:inline">{t.startFree}</span>
            </Link>
          </Button>
        </div>
      </div>
    </header>
  );
}
