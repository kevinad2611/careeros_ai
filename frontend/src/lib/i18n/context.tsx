"use client";

import {
  createContext,
  useCallback,
  useContext,
  useEffect,
  useMemo,
  useState,
  type ReactNode,
} from "react";
import { getAccessToken } from "@/features/auth/session";
import { apiRequest } from "@/lib/api-client";
import {
  DEFAULT_LOCALE,
  LOCALE_COOKIE_NAME,
  LOCALE_STORAGE_KEY,
  normalizeLocale,
  type Locale,
} from "./types";

interface LocalePreferencesPayload {
  preferred_locale: Locale;
  bilingual_auto_translate_consent: boolean;
}

interface I18nContextValue {
  locale: Locale;
  setLocale: (next: Locale) => void;
  toggleLocale: () => void;
  bilingualConsent: boolean;
  setBilingualConsent: (consent: boolean) => Promise<void>;
  isVi: boolean;
  isEn: boolean;
}

const I18nContext = createContext<I18nContextValue | null>(null);

interface I18nProviderProps {
  initialLocale?: Locale;
  children: ReactNode;
}

function persistLocaleLocally(next: Locale) {
  if (typeof document !== "undefined") {
    document.documentElement.lang = next;
    document.cookie = `${LOCALE_COOKIE_NAME}=${next}; Path=/; Max-Age=31536000; SameSite=Lax`;
  }
  if (typeof window !== "undefined") {
    window.localStorage.setItem(LOCALE_STORAGE_KEY, next);
  }
}

async function syncLocalePreferenceToDb(
  preferredLocale: Locale,
  consent?: boolean,
): Promise<void> {
  if (!getAccessToken()) return;
  try {
    await apiRequest<LocalePreferencesPayload>("/i18n/preferences", {
      method: "PATCH",
      body: {
        preferred_locale: preferredLocale,
        ...(consent !== undefined ? { bilingual_auto_translate_consent: consent } : {}),
      },
      skipAuthRefresh: true,
    });
  } catch {
    // Non-blocking: local cookie & React state already updated without losing form/wizard state
  }
}

export function I18nProvider({
  initialLocale = DEFAULT_LOCALE,
  children,
}: I18nProviderProps) {
  const [locale, setLocaleState] = useState<Locale>(initialLocale);
  const [bilingualConsent, setBilingualConsentState] = useState<boolean>(false);

  useEffect(() => {
    const stored =
      typeof window !== "undefined"
        ? window.localStorage.getItem(LOCALE_STORAGE_KEY)
        : null;
    if (stored && (stored === "vi" || stored === "en") && stored !== locale) {
      const normalized = normalizeLocale(stored);
      setLocaleState(normalized);
      persistLocaleLocally(normalized);
    }

    if (getAccessToken()) {
      apiRequest<LocalePreferencesPayload>("/i18n/preferences", {
        method: "GET",
        skipAuthRefresh: true,
      })
        .then((res) => {
          const dbLocale = normalizeLocale(res.data.preferred_locale);
          setBilingualConsentState(Boolean(res.data.bilingual_auto_translate_consent));
          if (!stored && dbLocale !== locale) {
            setLocaleState(dbLocale);
            persistLocaleLocally(dbLocale);
          }
        })
        .catch(() => {
          // Silent fallback to cookie/localStorage when offline or unauthenticated
        });
    }
    // Sync only once on mount so switching language never reloads or resets forms
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  const setLocale = useCallback((next: Locale) => {
    setLocaleState(next);
    persistLocaleLocally(next);
    void syncLocalePreferenceToDb(next);
  }, []);

  const toggleLocale = useCallback(() => {
    setLocaleState((prev) => {
      const next: Locale = prev === "vi" ? "en" : "vi";
      persistLocaleLocally(next);
      void syncLocalePreferenceToDb(next);
      return next;
    });
  }, []);

  const setBilingualConsent = useCallback(
    async (consent: boolean) => {
      setBilingualConsentState(consent);
      await syncLocalePreferenceToDb(locale, consent);
    },
    [locale],
  );

  const value = useMemo<I18nContextValue>(
    () => ({
      locale,
      setLocale,
      toggleLocale,
      bilingualConsent,
      setBilingualConsent,
      isVi: locale === "vi",
      isEn: locale === "en",
    }),
    [locale, setLocale, toggleLocale, bilingualConsent, setBilingualConsent],
  );

  return <I18nContext.Provider value={value}>{children}</I18nContext.Provider>;
}

export function useI18n(): I18nContextValue {
  const ctx = useContext(I18nContext);
  if (!ctx) {
    throw new Error("useI18n must be used within an I18nProvider");
  }
  return ctx;
}
