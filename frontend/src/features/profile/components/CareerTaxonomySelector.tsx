"use client";

import { FolderTree, Search, Sparkles, X } from "lucide-react";
import { useMemo, useState } from "react";
import { Badge } from "@/components/ui/badge";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { useI18n } from "@/lib/i18n";
import { cn } from "@/lib/utils";
import {
  useCareerTaxonomyQuery,
  type DynamicTaxonomyGroup,
} from "../hooks/use-career-taxonomy";
import { getTaxonomyBreadcrumb, getTaxonomyLabel } from "../taxonomy";

interface CareerTaxonomySelectorProps {
  groupCode: string | null | undefined;
  sectorCode: string | null | undefined;
  specCode: string | null | undefined;
  onChange: (patch: {
    industry_group_code: string | null;
    industry_sector_code: string | null;
    specialization_code: string | null;
  }) => void;
  layout?: "grid" | "stacked";
  requiredGroup?: boolean;
  showClear?: boolean;
  idPrefix?: string;
}

interface QuickMatchItem {
  groupCode: string;
  sectorCode: string;
  specCode: string;
  label: string;
  breadcrumb: string;
}

function buildDynamicBreadcrumb(
  groups: DynamicTaxonomyGroup[],
  groupCode: string | null | undefined,
  sectorCode: string | null | undefined,
  specCode: string | null | undefined,
  locale: "vi" | "en",
): string | null {
  const g = groups.find((item) => item.code === groupCode);
  if (!g) return getTaxonomyBreadcrumb(groupCode, sectorCode, specCode, locale);
  const parts = [getTaxonomyLabel(g, locale)];
  const s = g.sectors.find((item) => item.code === sectorCode);
  if (s) {
    parts.push(getTaxonomyLabel(s, locale));
    const sp = s.specializations.find((item) => item.code === specCode);
    if (sp) parts.push(getTaxonomyLabel(sp, locale));
  }
  return parts.join(" / ");
}

export function CareerTaxonomySelector({
  groupCode,
  sectorCode,
  specCode,
  onChange,
  layout = "grid",
  requiredGroup = false,
  showClear = true,
  idPrefix = "tax",
}: CareerTaxonomySelectorProps) {
  const { locale, isVi } = useI18n();
  const { data: groups = [] } = useCareerTaxonomyQuery();
  const [quickQuery, setQuickQuery] = useState("");

  const activeGroup = groups.find((g) => g.code === groupCode) ?? null;
  const activeSector = activeGroup?.sectors.find((s) => s.code === sectorCode) ?? null;
  const activeSpec = activeSector?.specializations.find((sp) => sp.code === specCode) ?? null;
  const breadcrumb = buildDynamicBreadcrumb(groups, groupCode, sectorCode, specCode, locale);
  const isStacked = layout === "stacked";

  const isArchivedSelection = Boolean(
    (groupCode && !activeGroup) ||
      (sectorCode && activeGroup && !activeSector) ||
      (specCode && activeSector && !activeSpec),
  );

  const quickMatches = useMemo<QuickMatchItem[]>(() => {
    const q = quickQuery.trim().toLowerCase();
    if (q.length < 2) return [];
    const results: QuickMatchItem[] = [];
    for (const g of groups) {
      const gLabel = getTaxonomyLabel(g, locale);
      for (const s of g.sectors) {
        const sLabel = getTaxonomyLabel(s, locale);
        for (const sp of s.specializations) {
          const spLabel = getTaxonomyLabel(sp, locale);
          const haystack = [
            g.code,
            g.name_vi,
            g.name_en,
            s.code,
            s.name_vi,
            s.name_en,
            sp.code,
            sp.name_vi,
            sp.name_en,
            ...(sp.aliases ?? []),
            ...(s.aliases ?? []),
          ]
            .join(" ")
            .toLowerCase();
          if (haystack.includes(q)) {
            results.push({
              groupCode: g.code,
              sectorCode: s.code,
              specCode: sp.code,
              label: spLabel,
              breadcrumb: `${gLabel} / ${sLabel}`,
            });
            if (results.length >= 6) return results;
          }
        }
      }
    }
    return results;
  }, [groups, locale, quickQuery]);

  const activeDescription = activeSpec
    ? isVi
      ? activeSpec.description_vi
      : activeSpec.description_en
    : activeSector
      ? isVi
        ? activeSector.description_vi
        : activeSector.description_en
      : null;

  return (
    <div
      className={cn(
        "min-w-0 max-w-full space-y-3 overflow-hidden rounded-xl border border-border bg-surface-muted/40",
        isStacked ? "p-3.5" : "p-4 md:col-span-2",
      )}
    >
      <div className="flex flex-wrap items-center justify-between gap-2">
        <div className="flex items-center gap-2">
          <FolderTree className="h-4 w-4 text-primary" />
          <p className="text-sm font-semibold text-foreground">
            {isVi
              ? "Nhóm ngành nghề chuẩn (3 cấp độ)"
              : "Standard Career Industry (3 Levels)"}
            {requiredGroup ? " *" : ""}
          </p>
        </div>
        {showClear && groupCode ? (
          <button
            type="button"
            onClick={() => {
              setQuickQuery("");
              onChange({
                industry_group_code: null,
                industry_sector_code: null,
                specialization_code: null,
              });
            }}
            className="inline-flex items-center gap-1 text-xs text-text-secondary hover:text-error"
          >
            <X className="h-3.5 w-3.5" />
            {isVi ? "Xóa chọn" : "Clear"}
          </button>
        ) : null}
      </div>

      {/* 1-click quick search across VI / EN / Aliases */}
      <div className="relative">
        <Search className="pointer-events-none absolute left-3 top-2.5 h-4 w-4 text-text-muted" />
        <Input
          id={`${idPrefix}-quick-search`}
          value={quickQuery}
          onChange={(e) => setQuickQuery(e.target.value)}
          placeholder={
            isVi
              ? "Tìm nhanh chuyên ngành (VD: OT, Fintech, AI, Kế toán, Bác sĩ)..."
              : "Quick search specialization (e.g. OT, Fintech, AI, Auditing)..."
          }
          className="h-9 pl-9 text-xs"
        />
        {quickMatches.length > 0 ? (
          <div className="mt-1.5 space-y-1 rounded-lg border border-primary/25 bg-surface p-1.5 shadow-sm">
            {quickMatches.map((m) => (
              <button
                key={m.specCode}
                type="button"
                onClick={() => {
                  onChange({
                    industry_group_code: m.groupCode,
                    industry_sector_code: m.sectorCode,
                    specialization_code: m.specCode,
                  });
                  setQuickQuery("");
                }}
                className="flex w-full items-center justify-between gap-2 rounded-md px-2.5 py-1.5 text-left text-xs transition-colors hover:bg-primary-soft"
              >
                <span className="font-semibold text-foreground">{m.label}</span>
                <span className="truncate text-[11px] text-text-secondary">{m.breadcrumb}</span>
              </button>
            ))}
          </div>
        ) : null}
      </div>

      <div className={cn("grid min-w-0 gap-3", isStacked ? "grid-cols-1" : "md:grid-cols-12")}>
        <div className={cn("min-w-0 space-y-1.5", !isStacked && "md:col-span-3")}>
          <Label htmlFor={`${idPrefix}-group`}>
            {isVi ? "Cấp 1 · Nhóm ngành lớn" : "Level 1 · Industry Group"}
            {requiredGroup ? " *" : ""}
          </Label>
          <select
            id={`${idPrefix}-group`}
            value={groupCode ?? ""}
            required={requiredGroup}
            onChange={(e) =>
              onChange({
                industry_group_code: e.target.value || null,
                industry_sector_code: null,
                specialization_code: null,
              })
            }
            className="flex h-10 w-full min-w-0 max-w-full rounded-md border border-border bg-surface px-3 py-2 text-sm text-foreground focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-primary"
          >
            <option value="">
              {isVi ? "-- Chọn nhóm ngành --" : "-- Select industry group --"}
            </option>
            {groups.map((g) => (
              <option key={g.code} value={g.code}>
                {getTaxonomyLabel(g, locale)}
              </option>
            ))}
          </select>
        </div>

        <div className={cn("min-w-0 space-y-1.5", !isStacked && "md:col-span-5")}>
          <Label htmlFor={`${idPrefix}-sector`}>
            {isVi ? "Cấp 2 · Ngành nghề" : "Level 2 · Industry Sector"}
          </Label>
          <select
            id={`${idPrefix}-sector`}
            value={sectorCode ?? ""}
            disabled={!activeGroup}
            onChange={(e) =>
              onChange({
                industry_group_code: activeGroup?.code ?? null,
                industry_sector_code: e.target.value || null,
                specialization_code: null,
              })
            }
            className="flex h-10 w-full min-w-0 max-w-full rounded-md border border-border bg-surface px-3 py-2 text-sm text-foreground focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-primary disabled:opacity-50"
          >
            <option value="">
              {isVi ? "-- Chọn ngành nghề --" : "-- Select sector --"}
            </option>
            {(activeGroup?.sectors ?? []).map((s) => (
              <option key={s.code} value={s.code}>
                {getTaxonomyLabel(s, locale)}
              </option>
            ))}
          </select>
        </div>

        <div className={cn("min-w-0 space-y-1.5", !isStacked && "md:col-span-4")}>
          <Label htmlFor={`${idPrefix}-spec`}>
            {isVi ? "Cấp 3 · Chuyên ngành cụ thể" : "Level 3 · Specialization"}
          </Label>
          <select
            id={`${idPrefix}-spec`}
            value={specCode ?? ""}
            disabled={!activeSector}
            onChange={(e) =>
              onChange({
                industry_group_code: activeGroup?.code ?? null,
                industry_sector_code: activeSector?.code ?? null,
                specialization_code: e.target.value || null,
              })
            }
            className="flex h-10 w-full min-w-0 max-w-full rounded-md border border-border bg-surface px-3 py-2 text-sm text-foreground focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-primary disabled:opacity-50"
          >
            <option value="">
              {isVi ? "-- Chọn chuyên ngành --" : "-- Select specialization --"}
            </option>
            {(activeSector?.specializations ?? []).map((sp) => (
              <option key={sp.code} value={sp.code}>
                {getTaxonomyLabel(sp, locale)}
              </option>
            ))}
          </select>
        </div>
      </div>

      {breadcrumb ? (
        <div className="flex flex-wrap items-center gap-2 pt-0.5">
          <Badge variant="ai" className="max-w-full whitespace-normal text-left text-xs">
            {breadcrumb}
          </Badge>
          {isArchivedSelection ? (
            <Badge variant="warning" className="text-[11px]">
              {isVi ? "Mã lưu trữ (Lịch sử)" : "Archived Code"}
            </Badge>
          ) : null}
        </div>
      ) : null}

      {activeDescription ? (
        <p className="flex items-start gap-1.5 text-xs text-text-secondary">
          <Sparkles className="mt-0.5 h-3.5 w-3.5 shrink-0 text-primary" />
          <span>{activeDescription}</span>
        </p>
      ) : null}
    </div>
  );
}
