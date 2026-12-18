"use client";

import {
  AlertTriangle,
  ArrowRight,
  Briefcase,
  Compass,
  MapPin,
  ShieldAlert,
} from "lucide-react";
import Link from "next/link";
import { Badge } from "@/components/ui/badge";
import { getTaxonomyBreadcrumb } from "@/features/profile/taxonomy";
import { useI18n } from "@/lib/i18n";
import { useCareerContextQuery } from "./hooks";

interface CareerContextBarProps {
  /** Which drift warnings are most relevant on this screen */
  highlightDrift?: "roadmap" | "portfolio" | "all" | "none";
}

const GOAL_LABELS: Record<string, { vi: string; en: string }> = {
  find_job: { vi: "Tìm việc mới", en: "Find a job" },
  grow_current: { vi: "Phát triển trong nghề", en: "Grow in current role" },
  switch_career: { vi: "Chuyển đổi nghề nghiệp", en: "Switch career" },
  exploring: { vi: "Khám phá định hướng", en: "Exploring paths" },
};

export function CareerContextBar({ highlightDrift = "none" }: CareerContextBarProps) {
  const { locale } = useI18n();
  const isVi = locale === "vi";
  const { data: ctx } = useCareerContextQuery();

  if (!ctx) return null;

  const occName = isVi ? ctx.occupation_name_vi : ctx.occupation_name_en;
  const taxonomyFallback = getTaxonomyBreadcrumb(
    ctx.industry_group_code ?? null,
    ctx.industry_sector_code ?? null,
    ctx.specialization_code ?? null,
    locale,
  );
  const displayCareerLabel =
    occName ??
    taxonomyFallback ??
    (isVi ? "Chưa chọn ngành nghề" : "Industry not set yet");
  const hasAnyCareerBound = Boolean(occName || taxonomyFallback);
  const levelName = isVi ? ctx.job_level_name_vi : ctx.job_level_name_en;
  const goalLabel = ctx.career_goal_intent
    ? isVi
      ? GOAL_LABELS[ctx.career_goal_intent]?.vi ?? ctx.career_goal_intent
      : GOAL_LABELS[ctx.career_goal_intent]?.en ?? ctx.career_goal_intent
    : null;

  const showRoadmapDrift =
    ctx.roadmap_out_of_sync && (highlightDrift === "roadmap" || highlightDrift === "all");
  const showPortfolioDrift =
    ctx.portfolio_out_of_sync && (highlightDrift === "portfolio" || highlightDrift === "all");

  return (
    <div className="space-y-2">
      <div className="flex flex-wrap items-center justify-between gap-3 rounded-xl border border-primary/20 bg-primary/5 px-4 py-2.5 text-xs">
        <div className="flex flex-wrap items-center gap-2">
          <span className="inline-flex items-center gap-1.5 font-semibold text-primary">
            <Briefcase className="h-3.5 w-3.5 shrink-0" />
            {displayCareerLabel}
          </span>
          <Badge variant="outline" className="bg-surface text-[11px]">
            {levelName}
          </Badge>
          {ctx.current_role || ctx.target_role ? (
            <span className="inline-flex items-center gap-1 text-foreground">
              <span className="font-medium">{ctx.current_role || "—"}</span>
              <ArrowRight className="h-3 w-3 text-text-secondary" />
              <span className="font-semibold text-primary">{ctx.target_role || "—"}</span>
            </span>
          ) : null}
          {goalLabel ? (
            <Badge variant="default" className="bg-primary/15 text-primary hover:bg-primary/20">
              <Compass className="mr-1 h-3 w-3" />
              {goalLabel}
            </Badge>
          ) : null}
          <span className="inline-flex items-center gap-1 text-text-secondary">
            <MapPin className="h-3 w-3" />
            {ctx.normalized_market_region}
          </span>
          {ctx.occupation_is_regulated ? (
            <Badge variant="warning" className="text-[11px]">
              <ShieldAlert className="mr-1 h-3 w-3" />
              {isVi ? "Nghề có điều kiện hành nghề" : "Regulated Occupation"}
            </Badge>
          ) : null}
        </div>

        <Link
          href="/profile"
          className="shrink-0 font-medium text-primary underline-offset-2 hover:underline"
        >
          {hasAnyCareerBound
            ? isVi
              ? "Đổi hồ sơ nghề nghiệp"
              : "Edit career profile"
            : isVi
              ? "Chọn ngành nghề & Cấp bậc →"
              : "Set Industry & Level →"}
        </Link>
      </div>

      {showRoadmapDrift && (
        <div className="flex flex-wrap items-center justify-between gap-2 rounded-lg border border-amber-300 bg-amber-50/80 px-4 py-2 text-xs text-amber-900 dark:bg-amber-950/30 dark:text-amber-200">
          <span className="flex items-center gap-1.5">
            <AlertTriangle className="h-3.5 w-3.5 shrink-0" />
            {isVi
              ? `Lộ trình hiện tại đang sinh cho "${ctx.roadmap_current_role ?? "—"} → ${ctx.roadmap_target_role ?? "—"}", khác với Hồ sơ mới "${ctx.current_role ?? "—"} → ${ctx.target_role ?? "—"}".`
              : `Your saved roadmap targets "${ctx.roadmap_current_role ?? "—"} → ${ctx.roadmap_target_role ?? "—"}", which differs from your updated Profile.`}
          </span>
          <Link href="/career" className="font-semibold underline">
            {isVi ? "Cập nhật lại Lộ trình →" : "Refresh Roadmap →"}
          </Link>
        </div>
      )}

      {showPortfolioDrift && (
        <div className="flex flex-wrap items-center justify-between gap-2 rounded-lg border border-amber-300 bg-amber-50/80 px-4 py-2 text-xs text-amber-900 dark:bg-amber-950/30 dark:text-amber-200">
          <span className="flex items-center gap-1.5">
            <AlertTriangle className="h-3.5 w-3.5 shrink-0" />
            {isVi
              ? `Tiêu đề Portfolio hiện tại ("${ctx.portfolio_hero_title}") khác với vị trí mới trên Hồ sơ ("${ctx.current_role}").`
              : `Your Portfolio headline differs from your updated Profile role ("${ctx.current_role}").`}
          </span>
          <Link href="/portfolio" className="font-semibold underline">
            {isVi ? "Đồng bộ lại Portfolio →" : "Sync Portfolio →"}
          </Link>
        </div>
      )}
    </div>
  );
}
