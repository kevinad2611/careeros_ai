"use client";

import { Languages } from "lucide-react";
import { useI18n } from "@/lib/i18n/context";
import type { Locale } from "@/lib/i18n/types";
import { cn } from "@/lib/utils";

interface LanguageSwitcherProps {
  value?: Locale;
  onChange?: (locale: Locale) => void;
  className?: string;
}

export function LanguageSwitcher({
  value,
  onChange,
  className,
}: LanguageSwitcherProps) {
  const ctx = useI18n();
  const activeLocale = value ?? ctx.locale;
  const handleSelect = onChange ?? ctx.setLocale;

  return (
    <div
      role="group"
      aria-label={activeLocale === "vi" ? "Chuyển ngôn ngữ giao diện" : "Switch interface language"}
      className={cn(
        "inline-flex items-center gap-0.5 rounded-lg border border-border bg-surface-muted p-0.5 text-xs font-semibold",
        className,
      )}
    >
      <span className="hidden px-1.5 text-text-muted sm:inline-flex" aria-hidden="true">
        <Languages className="h-3.5 w-3.5" />
      </span>
      <button
        type="button"
        onClick={() => handleSelect("vi")}
        aria-pressed={activeLocale === "vi"}
        className={cn(
          "rounded-md px-2 py-1 transition-colors",
          activeLocale === "vi"
            ? "bg-primary text-white shadow-xs"
            : "text-text-secondary hover:text-foreground",
        )}
      >
        VI
      </button>
      <button
        type="button"
        onClick={() => handleSelect("en")}
        aria-pressed={activeLocale === "en"}
        className={cn(
          "rounded-md px-2 py-1 transition-colors",
          activeLocale === "en"
            ? "bg-primary text-white shadow-xs"
            : "text-text-secondary hover:text-foreground",
        )}
      >
        EN
      </button>
    </div>
  );
}
