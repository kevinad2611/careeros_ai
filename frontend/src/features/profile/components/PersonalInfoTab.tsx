"use client";

import { Briefcase, Compass, Layers, Link2 } from "lucide-react";
import { useState } from "react";
import { toast } from "sonner";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Textarea } from "@/components/ui/textarea";
import {
  useCareerContextQuery,
  useJobLevelsQuery,
  usePublicOccupationsQuery,
  useUpsertCareerPositionMutation,
} from "@/features/career-context/hooks";
import { StandardizedRoleSelect } from "@/features/career-context/StandardizedRoleSelect";
import { getProfileDict, useI18n } from "@/lib/i18n";
import type { ProfileFormData } from "../schemas";
import { deriveLegacyUserClass } from "../taxonomy";
import { CareerTaxonomySelector } from "./CareerTaxonomySelector";

interface PersonalInfoTabProps {
  data: ProfileFormData;
  onChange: (patch: Partial<ProfileFormData>) => void;
  requirePositioning?: boolean;
}

const GOAL_OPTIONS = [
  { value: "find_job", vi: "Tìm việc mới", en: "Find a job" },
  { value: "grow_current", vi: "Phát triển trong nghề hiện tại", en: "Grow in current career" },
  { value: "switch_career", vi: "Chuyển đổi nghề nghiệp", en: "Switch career" },
  { value: "exploring", vi: "Khám phá định hướng", en: "Exploring options" },
];

export function PersonalInfoTab({
  data,
  onChange,
  requirePositioning = false,
}: PersonalInfoTabProps) {
  const { locale } = useI18n();
  const isVi = locale === "vi";
  const t = getProfileDict(locale).personal;

  const { data: careerCtx } = useCareerContextQuery();
  const { data: occupations = [] } = usePublicOccupationsQuery();
  const { data: jobLevels = [] } = useJobLevelsQuery();
  const upsertPos = useUpsertCareerPositionMutation();

  const isTech = !data.industry_group_code || data.industry_group_code === "tech-data";
  const showGithubMode = careerCtx ? careerCtx.show_github_field : isTech;
  const isGeneralLabor =
    careerCtx?.occupation_code === "general-laborer" ||
    careerCtx?.job_level_code === "entry_unskilled" ||
    careerCtx?.occupation_code === "culinary-chef";
  const hasSavedLinks = Boolean(data.linkedin_url?.trim() || data.github_url?.trim());
  const [expandOptionalLinks, setExpandOptionalLinks] = useState(false);
  const showLinksSection = !isGeneralLabor || hasSavedLinks || expandOptionalLinks;
  const currentOccId = data.primary_occupation_id ?? careerCtx?.occupation_id ?? "";
  const currentLevelId = careerCtx?.job_level_id ?? "";
  const currentGoal = data.career_goal_intent ?? careerCtx?.career_goal_intent ?? "";

  const handleSavePositionField = async (patch: {
    occupation_id?: string | null;
    job_level_id?: string | null;
    career_goal_intent?: string | null;
  }) => {
    try {
      await upsertPos.mutateAsync({
        occupation_id: patch.occupation_id !== undefined ? patch.occupation_id : currentOccId || null,
        job_level_id: patch.job_level_id !== undefined ? patch.job_level_id : currentLevelId || null,
        career_goal_intent:
          patch.career_goal_intent !== undefined ? patch.career_goal_intent : currentGoal || null,
        custom_title: data.current_role || null,
      });
      toast.success(
        isVi
          ? "Đã đồng bộ Nghề nghiệp L4 & Cấp bậc tới toàn hệ thống."
          : "Synced L4 Occupation & Career Level across all modules.",
      );
    } catch {
      // Handled silently if user hasn't saved profile yet; profile save will persist fields too
    }
  };

  return (
    <div className="grid min-w-0 gap-5 md:grid-cols-2">
      <div className="min-w-0 space-y-1.5 md:col-span-2">
        <Label htmlFor="prof-fullname">{t.fullName} *</Label>
        <Input
          id="prof-fullname"
          value={data.full_name}
          onChange={(e) => onChange({ full_name: e.target.value })}
          placeholder="Nguyễn Văn A / Alex Nguyen"
        />
      </div>

      <CareerTaxonomySelector
        groupCode={data.industry_group_code}
        sectorCode={data.industry_sector_code}
        specCode={data.specialization_code}
        onChange={(patch) =>
          onChange({
            ...patch,
            user_class: deriveLegacyUserClass(
              patch.industry_group_code,
              patch.industry_sector_code,
              patch.specialization_code,
            ),
          })
        }
      />

      {/* Cross-Industry v2.0 Binding: Occupation L4, Career Level, Career Goal */}
      <div className="grid gap-4 rounded-xl border border-primary/20 bg-primary/5 p-4 md:col-span-2 md:grid-cols-2">
        <div className="min-w-0 space-y-1.5 md:col-span-2">
          <Label htmlFor="prof-occupation-l4" className="flex items-center gap-1.5 text-primary">
            <Briefcase className="h-3.5 w-3.5" />
            {isVi ? "Nghề nghiệp chuẩn (Cấp 4)" : "Occupation (L4)"}
          </Label>
          <select
            id="prof-occupation-l4"
            className="flex h-10 w-full rounded-md border border-border bg-surface px-3 py-2 text-sm text-foreground"
            value={currentOccId}
            onChange={(e) => {
              const nextId = e.target.value || null;
              onChange({ primary_occupation_id: nextId });
              void handleSavePositionField({ occupation_id: nextId });
            }}
          >
            <option value="">
              {isVi ? "-- Chọn Nghề nghiệp L4 --" : "-- Select L4 Occupation --"}
            </option>
            {occupations.map((occ) => (
              <option key={occ.code} value={occ.id ?? ""}>
                {isVi ? occ.name_vi : occ.name_en}
                {occ.is_regulated ? (isVi ? " (Có điều kiện)" : " (Regulated)") : ""}
              </option>
            ))}
          </select>
        </div>

        <div className="min-w-0 space-y-1.5">
          <Label htmlFor="prof-job-level" className="flex items-center gap-1.5 text-primary">
            <Layers className="h-3.5 w-3.5" />
            {isVi ? "Cấp bậc nghề nghiệp" : "Career Level"}
          </Label>
          <select
            id="prof-job-level"
            className="flex h-10 w-full rounded-md border border-border bg-surface px-3 py-2 text-sm text-foreground"
            value={currentLevelId}
            onChange={(e) => {
              const nextLvl = e.target.value || null;
              void handleSavePositionField({ job_level_id: nextLvl });
            }}
          >
            <option value="">
              {isVi
                ? `Tự động suy luận (${careerCtx?.job_level_name_vi ?? "Trung cấp"})`
                : `Auto-inferred (${careerCtx?.job_level_name_en ?? "Mid-Level"})`}
            </option>
            {jobLevels.map((lvl) => (
              <option key={lvl.code} value={lvl.id ?? ""}>
                {isVi ? lvl.name_vi : lvl.name_en}
              </option>
            ))}
          </select>
        </div>

        <div className="min-w-0 space-y-1.5">
          <Label htmlFor="prof-career-goal" className="flex items-center gap-1.5 text-primary">
            <Compass className="h-3.5 w-3.5" />
            {isVi ? "Mục tiêu sự nghiệp" : "Career Goal"}
          </Label>
          <select
            id="prof-career-goal"
            className="flex h-10 w-full rounded-md border border-border bg-surface px-3 py-2 text-sm text-foreground"
            value={currentGoal}
            onChange={(e) => {
              const nextGoal = e.target.value || null;
              onChange({ career_goal_intent: nextGoal });
              void handleSavePositionField({ career_goal_intent: nextGoal });
            }}
          >
            <option value="">{isVi ? "-- Chọn mục tiêu --" : "-- Select goal --"}</option>
            {GOAL_OPTIONS.map((g) => (
              <option key={g.value} value={g.value}>
                {isVi ? g.vi : g.en}
              </option>
            ))}
          </select>
        </div>
      </div>

      <div className="min-w-0 space-y-1.5 md:col-span-2">
        <Label htmlFor="prof-title">{t.title}</Label>
        <StandardizedRoleSelect
          id="prof-title"
          value={data.title ?? ""}
          occupationCode={careerCtx?.occupation_code}
          placeholderVi="-- Chọn chức danh hiển thị chuẩn --"
          placeholderEn="-- Select standardized display title --"
          onChange={(val) => onChange({ title: val || null })}
        />
      </div>

      <div className="min-w-0 space-y-1.5">
        <Label htmlFor="prof-current-role">{t.currentRole}</Label>
        <StandardizedRoleSelect
          id="prof-current-role"
          value={data.current_role ?? ""}
          occupationCode={careerCtx?.occupation_code}
          placeholderVi="-- Chọn vị trí hiện tại chuẩn --"
          placeholderEn="-- Select standardized current role --"
          onChange={(val) =>
            onChange({
              current_role: val || null,
              ...(!data.title && val ? { title: val } : {}),
            })
          }
        />
      </div>

      <div className="min-w-0 space-y-1.5">
        <Label htmlFor="prof-target-role">
          {t.targetRole}
          {requirePositioning ? " *" : ""}
        </Label>
        <StandardizedRoleSelect
          id="prof-target-role"
          value={data.target_role ?? ""}
          occupationCode={careerCtx?.occupation_code}
          placeholderVi="-- Chọn vị trí mục tiêu chuẩn --"
          placeholderEn="-- Select standardized target role --"
          onChange={(val) => onChange({ target_role: val || null })}
        />
      </div>

      <div className={showLinksSection ? "min-w-0 space-y-1.5" : "min-w-0 space-y-1.5 md:col-span-2"}>
        <Label htmlFor="prof-location">{t.location}</Label>
        <Input
          id="prof-location"
          value={data.location ?? ""}
          onChange={(e) => onChange({ location: e.target.value || null })}
          placeholder={t.locationPlaceholder}
        />
      </div>

      {showLinksSection ? (
        <>
          <div className="min-w-0 space-y-1.5">
            <Label htmlFor="prof-linkedin">{t.linkedin}</Label>
            <Input
              id="prof-linkedin"
              value={data.linkedin_url ?? ""}
              onChange={(e) => onChange({ linkedin_url: e.target.value || null })}
              placeholder="https://linkedin.com/in/..."
            />
          </div>

          <div className="min-w-0 space-y-1.5 md:col-span-2">
            <Label htmlFor="prof-github">
              {showGithubMode
                ? isVi
                  ? "Liên kết GitHub / Website Portfolio"
                  : "GitHub / Portfolio URL"
                : isVi
                  ? "Website / Portfolio / Hồ sơ chuyên môn (tùy chọn)"
                  : "Website / Portfolio / Professional Link (optional)"}
            </Label>
            <Input
              id="prof-github"
              value={data.github_url ?? ""}
              onChange={(e) => onChange({ github_url: e.target.value || null })}
              placeholder={
                showGithubMode
                  ? isVi
                    ? "https://github.com/... hoặc https://your-portfolio.dev"
                    : "https://github.com/... or https://your-portfolio.dev"
                  : isVi
                    ? "https://behance.net/..., https://orcid.org/... hoặc website cá nhân"
                    : "https://behance.net/..., https://orcid.org/... or personal website"
              }
            />
            <p className="text-[11px] text-text-secondary">
              {showGithubMode
                ? isVi
                  ? "Hỗ trợ GitHub, Website cá nhân hoặc trang dự án kỹ thuật."
                  : "Supports GitHub, personal website, or technical project portfolio."
                : isVi
                  ? "Tùy chọn — dùng để đính kèm trang hồ sơ năng lực, tác phẩm hoặc ấn phẩm chuyên môn."
                  : "Optional — attach your portfolio, work samples, or professional publications."}
            </p>
          </div>
        </>
      ) : (
        <div className="md:col-span-2">
          <button
            type="button"
            onClick={() => setExpandOptionalLinks(true)}
            className="inline-flex items-center gap-1.5 text-xs font-medium text-primary hover:underline"
          >
            <Link2 className="h-3.5 w-3.5" />
            {isVi
              ? "Thêm liên kết mạng xã hội / hồ sơ trực tuyến (không bắt buộc cho nghề thực hành)"
              : "Add optional social / online portfolio links (not required for practical roles)"}
          </button>
        </div>
      )}

      <div className="min-w-0 space-y-1.5 md:col-span-2">
        <div className="flex items-center justify-between gap-2">
          <Label htmlFor="prof-bio">{t.bio}</Label>
          <span className="font-mono text-[11px] text-text-muted">
            {(data.bio ?? "").length} {isVi ? "ký tự" : "chars"}
          </span>
        </div>
        <Textarea
          id="prof-bio"
          value={data.bio ?? ""}
          onChange={(e) => onChange({ bio: e.target.value || null })}
          placeholder={t.bioPlaceholder}
        />
      </div>
    </div>
  );
}
