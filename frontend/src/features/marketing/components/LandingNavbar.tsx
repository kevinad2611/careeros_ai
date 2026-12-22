"use client";

import { Building2, Sparkles } from "lucide-react";
import Link from "next/link";
import { LanguageSwitcher } from "@/components/shared/LanguageSwitcher";
import { Button } from "@/components/ui/button";
import { getMarketingDict, useI18n } from "@/lib/i18n";

export function LandingNavbar() {
  const { locale } = useI18n();
  const t = getMarketingDict(locale).navbar;

  return (
    <header className="sticky top-0 z-40 w-full overflow-x-clip border-b border-border bg-surface/90 backdrop-blur">
      <div className="mx-auto flex h-14 max-w-7xl items-center justify-between gap-1.5 px-2.5 sm:h-16 sm:gap-2 sm:px-6 lg:px-8">
        <Link
          href="/"
          className="inline-flex min-w-0 shrink-0 items-center gap-1.5 whitespace-nowrap text-xs font-bold text-foreground min-[360px]:text-sm sm:gap-2 sm:text-base"
        >
          <span className="flex h-7 w-7 shrink-0 items-center justify-center rounded-lg bg-primary text-white sm:h-8 sm:w-8">
            <Sparkles className="h-4 w-4" />
          </span>
          <span>CareerOS AI</span>
        </Link>

        <nav className="hidden items-center gap-5 text-sm font-medium text-text-secondary lg:flex xl:gap-7">
          <a href="#features" className="whitespace-nowrap hover:text-foreground">
            {t.features}
          </a>
          <a href="#roles" className="whitespace-nowrap hover:text-foreground">
            {t.roles}
          </a>
          <a href="#pricing" className="whitespace-nowrap hover:text-foreground">
            {t.pricing}
          </a>
        </nav>

        <div className="flex shrink-0 items-center gap-1 sm:gap-2">
          <LanguageSwitcher />
          <Button
            variant="outline"
            size="sm"
            asChild
            className="h-8 border-primary/30 px-2 text-xs text-primary hover:bg-primary/5 sm:h-9 sm:px-2.5 sm:text-sm"
          >
            <Link href="/employer/login" className="inline-flex items-center gap-1 whitespace-nowrap">
              <Building2 className="hidden h-3.5 w-3.5 shrink-0 min-[360px]:inline-block" />
              <span className="hidden xl:inline">
                {locale === "vi" ? "Nhà tuyển dụng" : "Employers"}
              </span>
              <span className="xl:hidden">B2B</span>
            </Link>
          </Button>
          <Button
            variant="ghost"
            size="sm"
            asChild
            className="hidden h-9 px-2.5 text-sm md:inline-flex"
          >
            <Link href="/login" className="whitespace-nowrap">
              {t.login}
            </Link>
          </Button>
          <Button
            size="sm"
            asChild
            className="h-8 px-2 text-xs sm:h-9 sm:px-3.5 sm:text-sm"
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
