"use client";

import { Briefcase, Compass, Factory, Layers, Link2, Lock, MapPin, ShieldCheck } from "lucide-react";
import { useState } from "react";
import { toast } from "sonner";
import {
  VnAddressSelector,
  useVnIndustrialZonesQuery,
} from "@/components/shared/VnAddressSelector";
import { Badge } from "@/components/ui/badge";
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
  openToWorkLocked?: boolean;
  openToWorkLockCompany?: string | null;
  openToWorkLockStartDate?: string | null;
  onJumpToExperiences?: () => void;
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
  openToWorkLocked = false,
  openToWorkLockCompany = null,
  openToWorkLockStartDate = null,
  onJumpToExperiences,
}: PersonalInfoTabProps) {
  const { locale } = useI18n();
  const isVi = locale === "vi";
  const t = getProfileDict(locale).personal;

  const { data: careerCtx } = useCareerContextQuery();
  const { data: occupations = [] } = usePublicOccupationsQuery();
  const { data: jobLevels = [] } = useJobLevelsQuery();
  const upsertPos = useUpsertCareerPositionMutation();
  const activeSearchProvince =
    (data.same_as_permanent_address
      ? data.permanent_province_code
      : data.temporary_province_code) ?? data.permanent_province_code;
  const { data: industrialZones = [] } = useVnIndustrialZonesQuery(activeSearchProvince);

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

      {/* Phase 12 Stage 1: Vietnam 2-Tier Residence (01/07/2025) & Local Job Matching */}
      <div className="space-y-4 rounded-xl border border-primary/20 bg-primary/[0.03] p-4 md:col-span-2">
        <div className="flex flex-wrap items-center justify-between gap-2">
          <div>
            <p className="flex items-center gap-1.5 text-sm font-bold text-foreground">
              <MapPin className="h-4 w-4 text-primary" />
              {isVi
                ? "Địa chỉ Cư trú & Khu vực Tìm việc (Địa giới 2 cấp mới 01/07/2025)"
                : "Residence & Local Job Area (Vietnam 2-Tier Admin Units)"}
            </p>
            <p className="mt-0.5 text-xs text-text-secondary">
              {isVi
                ? "Tách bạch Thường trú (căn cứ Sơ yếu lý lịch / HĐLĐ) và Tạm trú (căn cứ gợi ý việc làm gần nhà & KCN lân cận)."
                : "Separates Permanent Residence (for Labor Contracts) and Current/Temporary Residence (for nearby job matching)."}
            </p>
          </div>
          <Badge variant="ai" className="text-[10px]">
            34 Tỉnh/Thành · NQ 202/2025/QH15
          </Badge>
        </div>

        <VnAddressSelector
          idPrefix="perm-addr"
          title={isVi ? "1. Nơi ở thường trú (Theo CCCD / Căn cứ Hợp đồng lao động)" : "1. Permanent Residence"}
          provinceCode={data.permanent_province_code}
          wardCode={data.permanent_ward_code}
          street={data.permanent_street}
          isVi={isVi}
          onChange={(patch) =>
            onChange({
              permanent_province_code: patch.province_code,
              permanent_ward_code: patch.ward_code,
              permanent_street: patch.street,
              ...(data.same_as_permanent_address
                ? {
                    temporary_province_code: patch.province_code,
                    temporary_ward_code: patch.ward_code,
                    temporary_street: patch.street,
                  }
                : {}),
            })
          }
        />

        <label className="flex items-center gap-2 text-xs font-medium text-foreground">
          <input
            type="checkbox"
            checked={Boolean(data.same_as_permanent_address)}
            onChange={(e) => {
              const checked = e.target.checked;
              onChange({
                same_as_permanent_address: checked,
                ...(checked
                  ? {
                      temporary_province_code: data.permanent_province_code ?? null,
                      temporary_ward_code: data.permanent_ward_code ?? null,
                      temporary_street: data.permanent_street ?? null,
                    }
                  : {}),
              });
            }}
            className="h-4 w-4 rounded border-border accent-primary"
          />
          {isVi
            ? "Địa chỉ tạm trú / nơi ở hiện tại giống với nơi ở thường trú"
            : "Current / temporary residence is the same as permanent residence"}
        </label>

        {!data.same_as_permanent_address ? (
          <VnAddressSelector
            idPrefix="temp-addr"
            title={
              isVi
                ? "2. Địa chỉ tạm trú / Nơi ở hiện tại (Ưu tiên lọc việc làm gần nhà)"
                : "2. Temporary / Current Residence (Used for Nearby Jobs)"
            }
            provinceCode={data.temporary_province_code}
            wardCode={data.temporary_ward_code}
            street={data.temporary_street}
            isVi={isVi}
            onChange={(patch) =>
              onChange({
                temporary_province_code: patch.province_code,
                temporary_ward_code: patch.ward_code,
                temporary_street: patch.street,
              })
            }
          />
        ) : null}

        <div className="grid gap-3 sm:grid-cols-3">
          <div className="min-w-0 space-y-1 sm:col-span-2">
            <Label htmlFor="prof-kcn" className="flex items-center gap-1.5 text-xs">
              <Factory className="h-3.5 w-3.5 text-primary" />
              {isVi ? "Khu công nghiệp / KCX ưu tiên gần nhà (Tùy chọn)" : "Preferred Industrial Park (Optional)"}
            </Label>
            <select
              id="prof-kcn"
              value={data.preferred_industrial_zone_code ?? ""}
              onChange={(e) =>
                onChange({ preferred_industrial_zone_code: e.target.value || null })
              }
              className="flex h-10 w-full rounded-md border border-border bg-surface px-3 py-2 text-sm text-foreground"
            >
              <option value="">
                {isVi ? "-- Không giới hạn / Chọn KCN ưu tiên --" : "-- Any / Select Industrial Park --"}
              </option>
              {industrialZones.map((iz) => (
                <option key={iz.code} value={iz.code}>
                  {iz.name}
                </option>
              ))}
            </select>
          </div>

          <div className="min-w-0 space-y-1">
            <Label htmlFor="prof-radius" className="text-xs">
              {isVi ? "Bán kính tìm việc" : "Commute Radius"}
            </Label>
            <select
              id="prof-radius"
              value={data.commute_radius_km ?? 15}
              onChange={(e) => onChange({ commute_radius_km: Number(e.target.value) || 15 })}
              className="flex h-10 w-full rounded-md border border-border bg-surface px-3 py-2 text-sm text-foreground"
            >
              {[5, 10, 15, 20, 30, 50].map((km) => (
                <option key={km} value={km}>
                  {isVi ? `Trong vòng ${km} km` : `Within ${km} km`}
                </option>
              ))}
            </select>
          </div>
        </div>

        {/* PDPL 2026 Consent + Open To Work */}
        <div className="space-y-2.5 rounded-lg border border-border bg-surface p-3.5">
          <label className="flex items-start gap-2.5 text-xs text-foreground">
            <input
              type="checkbox"
              checked={Boolean(data.pdpl_recruitment_consent)}
              onChange={(e) => {
                const consent = e.target.checked;
                onChange({
                  pdpl_recruitment_consent: consent,
                  ...(!consent ? { open_to_work: false } : {}),
                });
              }}
              className="mt-0.5 h-4 w-4 rounded border-border accent-primary"
            />
            <span>
              <strong className="inline-flex items-center gap-1 text-foreground">
                <ShieldCheck className="h-3.5 w-3.5 text-success" />
                {isVi
                  ? "Đồng thuận xử lý dữ liệu tuyển dụng (Luật Bảo vệ Dữ liệu Cá nhân 01/01/2026)"
                  : "Recruitment Data Consent (Vietnam Personal Data Protection Law 2026)"}
              </strong>
              <span className="mt-0.5 block text-[11px] text-text-secondary">
                {isVi
                  ? "Doanh nghiệp đã xác thực MST chỉ thấy Xã/Phường, khoảng cách ước tính, nghề và kỹ năng — tuyệt đối ẩn Số nhà, SĐT, Email và CCCD cho đến khi bạn tự bấm đồng ý phỏng vấn."
                  : "Verified employers only see Ward/Province, distance, occupation & skills — street, phone, email, and ID stay strictly hidden until you accept an interview."}
              </span>
            </span>
          </label>

          <label
            className={`flex items-center justify-between gap-3 rounded-md border px-3 py-2 text-xs ${
              openToWorkLocked
                ? "cursor-not-allowed border-border bg-surface-muted/70 text-text-muted opacity-60"
                : data.pdpl_recruitment_consent
                  ? "border-success/30 bg-success/5 text-foreground"
                  : "border-border bg-background/60 text-text-muted opacity-70"
            }`}
          >
            <span className="flex items-center gap-1.5 font-semibold">
              {openToWorkLocked ? <Lock className="h-3.5 w-3.5 shrink-0" /> : null}
              {isVi
                ? openToWorkLocked
                  ? "Trạng thái Đang tìm việc đã tự động tắt (Bạn đã trúng tuyển)"
                  : "Bật trạng thái Đang tìm việc (cho phép doanh nghiệp gần nhà đề xuất phỏng vấn)"
                : openToWorkLocked
                  ? "Open to Work locked (Currently hired)"
                  : "Enable Open to Work (allow nearby verified employers to invite me)"}
            </span>
            <input
              type="checkbox"
              disabled={openToWorkLocked || !data.pdpl_recruitment_consent}
              checked={!openToWorkLocked && Boolean(data.open_to_work && data.pdpl_recruitment_consent)}
              onChange={(e) => onChange({ open_to_work: e.target.checked })}
              className="h-4 w-4 rounded border-border accent-success disabled:cursor-not-allowed"
            />
          </label>

          {openToWorkLocked ? (
            <div className="flex flex-wrap items-center justify-between gap-2 rounded-md border border-warning/40 bg-warning/5 px-3 py-2 text-[11px] text-foreground">
              <p className="leading-relaxed">
                {isVi ? (
                  <>
                    Bạn đã trúng tuyển tại{" "}
                    <strong>{openToWorkLockCompany || "doanh nghiệp"}</strong>
                    {openToWorkLockStartDate
                      ? ` (bắt đầu từ ${new Date(openToWorkLockStartDate).toLocaleDateString("vi-VN")})`
                      : ""}
                    . Kinh nghiệm làm việc đã được tự động thêm vào hồ sơ. Để mở khóa lại nút{" "}
                    <strong>Đang tìm việc</strong>, hãy cập nhật{" "}
                    <strong>ngày kết thúc làm việc</strong> tại Bước 2 (Kinh nghiệm).
                  </>
                ) : (
                  <>
                    You are currently hired at <strong>{openToWorkLockCompany}</strong>. Update
                    your employment end date in Step 2 (Experience) to re-enable Open to Work.
                  </>
                )}
              </p>
              {onJumpToExperiences ? (
                <button
                  type="button"
                  onClick={onJumpToExperiences}
                  className="shrink-0 font-semibold text-primary hover:underline"
                >
                  {isVi ? "Cập nhật Kinh nghiệm →" : "Update Experience →"}
                </button>
              ) : null}
            </div>
          ) : null}
        </div>

        <div className="min-w-0 space-y-1">
          <Label htmlFor="prof-location" className="text-xs text-text-secondary">
            {isVi ? "Địa điểm hiển thị tóm tắt trên CV / Portfolio (tự đồng bộ từ địa chỉ 2 cấp)" : t.location}
          </Label>
          <Input
            id="prof-location"
            value={data.location ?? ""}
            onChange={(e) => onChange({ location: e.target.value || null })}
            placeholder={t.locationPlaceholder}
          />
        </div>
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
