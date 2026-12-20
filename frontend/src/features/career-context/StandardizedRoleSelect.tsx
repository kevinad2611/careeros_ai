"use client";

import { useMemo } from "react";
import { useI18n } from "@/lib/i18n";
import { cn } from "@/lib/utils";
import { useJobRolesQuery } from "./hooks";

interface StandardizedRoleSelectProps {
  id?: string;
  value: string;
  onChange: (value: string) => void;
  occupationCode?: string | null;
  placeholderVi?: string;
  placeholderEn?: string;
  allowEmpty?: boolean;
  disabled?: boolean;
  className?: string;
  ariaLabel?: string;
}

/**
 * Standardized Job Role dropdown governed by Control Panel Master Data (/admin/job-roles).
 * Prevents free-text typos and ensures 100% consistent job titles across Profile, ATS CV,
 * AI Career Roadmap, and Portfolio while safely preserving legacy non-standard values.
 */
export function StandardizedRoleSelect({
  id,
  value,
  onChange,
  occupationCode,
  placeholderVi = "-- Chọn chức danh chuẩn --",
  placeholderEn = "-- Select standardized job role --",
  allowEmpty = true,
  disabled = false,
  className,
  ariaLabel,
}: StandardizedRoleSelectProps) {
  const { isVi } = useI18n();
  const rolesQuery = useJobRolesQuery(occupationCode);
  const roles = useMemo(() => rolesQuery.data ?? [], [rolesQuery.data]);

  const { recommended, others, hasExactMatch } = useMemo(() => {
    const cleanOcc = (occupationCode ?? "").trim().toLowerCase();
    const rec: typeof roles = [];
    const rest: typeof roles = [];
    const normalizedVal = value.trim().toLowerCase();
    let matched = !normalizedVal;

    for (const role of roles) {
      const label = isVi ? role.name_vi : role.name_en;
      if (
        normalizedVal &&
        (label.toLowerCase() === normalizedVal ||
          role.name_vi.toLowerCase() === normalizedVal ||
          role.name_en.toLowerCase() === normalizedVal)
      ) {
        matched = true;
      }
      if (cleanOcc && role.linked_occupation_codes.includes(cleanOcc)) {
        rec.push(role);
      } else {
        rest.push(role);
      }
    }
    return { recommended: rec, others: rest, hasExactMatch: matched };
  }, [roles, occupationCode, value, isVi]);

  // If user's saved value matches the other language name of a canonical role, display canonical label
  const resolvedValue = useMemo(() => {
    const normalizedVal = value.trim().toLowerCase();
    if (!normalizedVal) return "";
    const found = roles.find(
      (r) =>
        r.name_vi.toLowerCase() === normalizedVal ||
        r.name_en.toLowerCase() === normalizedVal,
    );
    if (found) {
      return isVi ? found.name_vi : found.name_en;
    }
    return value;
  }, [roles, value, isVi]);

  return (
    <div className="space-y-1">
      <select
        id={id}
        value={resolvedValue}
        disabled={disabled}
        aria-label={ariaLabel}
        onChange={(e) => onChange(e.target.value)}
        className={cn(
          "h-10 w-full rounded-lg border border-border bg-surface px-3 text-sm text-foreground transition-colors focus:border-primary focus:outline-none focus:ring-2 focus:ring-primary/20 disabled:cursor-not-allowed disabled:opacity-60",
          className,
        )}
      >
        {allowEmpty ? (
          <option value="">{isVi ? placeholderVi : placeholderEn}</option>
        ) : null}

        {!hasExactMatch && value.trim() ? (
          <option value={value}>
            {value} ({isVi ? "Giá trị cũ — nên chọn chức danh chuẩn" : "Legacy — pick canonical role"})
          </option>
        ) : null}

        {recommended.length > 0 ? (
          <optgroup
            label={
              isVi
                ? "Chức danh chuẩn theo Nghề L4 đang chọn"
                : "Recommended for your L4 Occupation"
            }
          >
            {recommended.map((role) => {
              const label = isVi ? role.name_vi : role.name_en;
              return (
                <option key={role.code} value={label}>
                  {label}
                </option>
              );
            })}
          </optgroup>
        ) : null}

        {others.length > 0 ? (
          <optgroup
            label={
              recommended.length > 0
                ? isVi
                  ? "Chức danh chuẩn khác trong danh mục"
                  : "Other standardized roles"
                : isVi
                  ? "Danh mục chức danh chuẩn"
                  : "Standardized job roles"
            }
          >
            {others.map((role) => {
              const label = isVi ? role.name_vi : role.name_en;
              return (
                <option key={role.code} value={label}>
                  {label}
                </option>
              );
            })}
          </optgroup>
        ) : null}
      </select>
      {!hasExactMatch && value.trim() ? (
        <p className="text-[11px] text-warning">
          {isVi
            ? "Giá trị cũ chưa nằm trong danh mục chuẩn — vui lòng chọn lại từ danh sách để đồng bộ CV, Lộ trình & Portfolio."
            : "Legacy custom title — please select a canonical role above to unify CV, Roadmap & Portfolio."}
        </p>
      ) : null}
    </div>
  );
}
