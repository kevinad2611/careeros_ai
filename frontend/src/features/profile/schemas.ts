import { z } from "zod";
import { userClassSchema } from "@/features/auth/schemas";

export const PROFICIENCY_OPTIONS = [
  { value: "beginner", label: "Beginner" },
  { value: "intermediate", label: "Intermediate" },
  { value: "advanced", label: "Advanced" },
  { value: "expert", label: "Expert" },
] as const;

export const skillProficiencySchema = z.enum([
  "beginner",
  "intermediate",
  "advanced",
  "expert",
]);

const optionalUrlSchema = z
  .string()
  .trim()
  .refine(
    (v) => v === "" || v.startsWith("https://") || v.startsWith("http://"),
    "URL phải bắt đầu bằng http:// hoặc https://",
  )
  .nullable()
  .optional()
  .transform((v) => (v && v.trim() ? v.trim() : null));

export const experienceItemSchema = z
  .object({
    id: z.string().optional().nullable(),
    company: z.string().trim().min(1, "Vui lòng nhập tên công ty.").max(150),
    position: z.string().trim().min(1, "Vui lòng nhập chức danh.").max(150),
    start_date: z.string().min(1, "Vui lòng chọn ngày bắt đầu."),
    end_date: z.string().nullable().optional(),
    is_current: z.boolean().default(false),
    description: z.string().max(4000).nullable().optional(),
  })
  .refine(
    (item) =>
      item.is_current || !item.end_date || item.end_date >= item.start_date,
    {
      message: "Ngày kết thúc phải lớn hơn hoặc bằng ngày bắt đầu.",
      path: ["end_date"],
    },
  );

export const educationItemSchema = z
  .object({
    id: z.string().optional().nullable(),
    institution: z.string().trim().min(1, "Vui lòng nhập tên trường.").max(200),
    degree: z.string().trim().min(1, "Vui lòng nhập bằng cấp.").max(120),
    field_of_study: z.string().max(150).nullable().optional(),
    start_year: z.number().int().min(1950).max(2100).nullable().optional(),
    end_year: z.number().int().min(1950).max(2100).nullable().optional(),
  })
  .refine(
    (item) =>
      item.start_year == null ||
      item.end_year == null ||
      item.end_year >= item.start_year,
    {
      message: "Năm tốt nghiệp phải lớn hơn hoặc bằng năm bắt đầu.",
      path: ["end_year"],
    },
  );

export const skillItemSchema = z.object({
  name: z.string().trim().min(1, "Tên kỹ năng không được để trống.").max(100),
  proficiency: skillProficiencySchema,
  years_of_experience: z.coerce.number().min(0).max(50),
  category: z.string().max(64).nullable().optional(),
});

export const certificationItemSchema = z
  .object({
    id: z.string().optional().nullable(),
    name: z.string().trim().min(1, "Vui lòng nhập tên chứng chỉ.").max(200),
    issuer: z.string().trim().min(1, "Vui lòng nhập đơn vị cấp.").max(150),
    issue_date: z.string().nullable().optional(),
    expiry_date: z.string().nullable().optional(),
    credential_url: optionalUrlSchema,
  })
  .refine(
    (item) =>
      !item.issue_date ||
      !item.expiry_date ||
      item.expiry_date >= item.issue_date,
    {
      message: "Ngày hết hạn phải lớn hơn hoặc bằng ngày cấp.",
      path: ["expiry_date"],
    },
  );

export const profileFormSchema = z.object({
  full_name: z.string().trim().min(2, "Họ tên tối thiểu 2 ký tự.").max(150),
  title: z.string().max(200).nullable().optional(),
  user_class: userClassSchema,
  current_role: z.string().max(120).nullable().optional(),
  target_role: z.string().max(120).nullable().optional(),
  location: z.string().max(120).nullable().optional(),
  bio: z.string().max(3000).nullable().optional(),
  linkedin_url: optionalUrlSchema,
  github_url: optionalUrlSchema,
  industry_group_code: z.string().max(64).nullable().optional(),
  industry_sector_code: z.string().max(64).nullable().optional(),
  specialization_code: z.string().max(64).nullable().optional(),
  career_goal_intent: z.string().max(32).nullable().optional(),
  primary_occupation_id: z.string().nullable().optional(),
  // Phase 12 Stage 1: Vietnam 2-tier Residence (01/07/2025) & Local Matching
  permanent_province_code: z.string().max(16).nullable().optional(),
  permanent_ward_code: z.string().max(24).nullable().optional(),
  permanent_street: z.string().max(255).nullable().optional(),
  same_as_permanent_address: z.boolean().default(false),
  temporary_province_code: z.string().max(16).nullable().optional(),
  temporary_ward_code: z.string().max(24).nullable().optional(),
  temporary_street: z.string().max(255).nullable().optional(),
  preferred_industrial_zone_code: z.string().max(48).nullable().optional(),
  commute_radius_km: z.coerce.number().int().min(1).max(150).default(15),
  open_to_work: z.boolean().default(false),
  pdpl_recruitment_consent: z.boolean().default(false),
  experiences: z.array(experienceItemSchema).max(30),
  educations: z.array(educationItemSchema).max(15),
  skills: z.array(skillItemSchema).max(80),
  certifications: z.array(certificationItemSchema).max(30),
});

export const profileResponseSchema = profileFormSchema.extend({
  avatar_url: z.string().nullable().optional(),
  pdpl_consent_at: z.string().nullable().optional(),
  open_to_work_locked: z.boolean().optional().default(false),
  open_to_work_lock_company: z.string().nullable().optional(),
  open_to_work_lock_start_date: z.string().nullable().optional(),
  completeness_score: z.number().int().min(0).max(100),
});

export type ExperienceItem = z.infer<typeof experienceItemSchema>;
export type EducationItem = z.infer<typeof educationItemSchema>;
export type SkillItem = z.infer<typeof skillItemSchema>;
export type CertificationItem = z.infer<typeof certificationItemSchema>;
export type ProfileFormData = z.infer<typeof profileFormSchema>;
export type ProfileResponse = z.infer<typeof profileResponseSchema>;

export type ProfileStepId =
  | "personal"
  | "experiences"
  | "educations"
  | "skills"
  | "certifications";

export function validateProfileStep(
  stepId: ProfileStepId,
  data: ProfileFormData,
  locale: "vi" | "en",
  options?: { requirePositioning?: boolean },
): { valid: boolean; error: string | null } {
  const isVi = locale === "vi";

  if (stepId === "personal") {
    if (data.full_name.trim().length < 2) {
      return {
        valid: false,
        error: isVi
          ? "Vui lòng nhập Họ và tên (tối thiểu 2 ký tự)."
          : "Please enter your Full Name (at least 2 characters).",
      };
    }
    if (options?.requirePositioning && !data.industry_group_code) {
      return {
        valid: false,
        error: isVi
          ? "Vui lòng chọn Cấp 1 · Nhóm ngành lớn để định hướng hồ sơ."
          : "Please select Level 1 · Industry Group to calibrate your profile.",
      };
    }
    if (options?.requirePositioning && (!data.target_role || data.target_role.trim().length < 2)) {
      return {
        valid: false,
        error: isVi
          ? "Vui lòng nhập Vị trí mục tiêu (tối thiểu 2 ký tự) trước khi chuyển sang Bước 2."
          : "Please enter your Target Role (at least 2 characters) before continuing to Step 2.",
      };
    }
    const urlCheck = (val: string | null | undefined, label: string): string | null => {
      const cleaned = (val ?? "").trim();
      if (cleaned && !cleaned.startsWith("http://") && !cleaned.startsWith("https://")) {
        return isVi
          ? `${label} phải bắt đầu bằng http:// hoặc https://`
          : `${label} must start with http:// or https://`;
      }
      return null;
    };
    const liErr = urlCheck(data.linkedin_url, "LinkedIn URL");
    if (liErr) return { valid: false, error: liErr };
    const ghErr = urlCheck(data.github_url, "GitHub URL");
    if (ghErr) return { valid: false, error: ghErr };
    return { valid: true, error: null };
  }

  if (stepId === "experiences") {
    if (data.experiences.length > 30) {
      return {
        valid: false,
        error: isVi ? "Tối đa 30 mục kinh nghiệm làm việc." : "Maximum 30 work experiences allowed.",
      };
    }
    for (let i = 0; i < data.experiences.length; i += 1) {
      const item = data.experiences[i];
      if (!item) continue;
      if (!item.company.trim() || !item.position.trim() || !item.start_date) {
        return {
          valid: false,
          error: isVi
            ? `Kinh nghiệm #${i + 1}: vui lòng nhập đầy đủ Công ty, Chức danh và Từ ngày.`
            : `Experience #${i + 1}: please fill Company, Job Title, and Start Date.`,
        };
      }
      if (!item.is_current && item.end_date && item.end_date < item.start_date) {
        return {
          valid: false,
          error: isVi
            ? `Kinh nghiệm #${i + 1}: Ngày kết thúc phải lớn hơn hoặc bằng Ngày bắt đầu.`
            : `Experience #${i + 1}: End Date must be on or after Start Date.`,
        };
      }
    }
    return { valid: true, error: null };
  }

  if (stepId === "educations") {
    if (data.educations.length > 15) {
      return {
        valid: false,
        error: isVi ? "Tối đa 15 mục học vấn." : "Maximum 15 education entries allowed.",
      };
    }
    for (let i = 0; i < data.educations.length; i += 1) {
      const item = data.educations[i];
      if (!item) continue;
      if (!item.institution.trim() || !item.degree.trim()) {
        return {
          valid: false,
          error: isVi
            ? `Học vấn #${i + 1}: vui lòng nhập Trường và Bằng cấp.`
            : `Education #${i + 1}: please fill University/Institution and Degree.`,
        };
      }
      if (
        item.start_year != null &&
        item.end_year != null &&
        item.end_year < item.start_year
      ) {
        return {
          valid: false,
          error: isVi
            ? `Học vấn #${i + 1}: Năm tốt nghiệp phải lớn hơn hoặc bằng Năm bắt đầu.`
            : `Education #${i + 1}: Graduation Year must be >= Start Year.`,
        };
      }
    }
    return { valid: true, error: null };
  }

  if (stepId === "skills") {
    if (data.skills.length > 80) {
      return {
        valid: false,
        error: isVi ? "Tối đa 80 kỹ năng." : "Maximum 80 skills allowed.",
      };
    }
    for (let i = 0; i < data.skills.length; i += 1) {
      const item = data.skills[i];
      if (!item || !item.name.trim()) {
        return {
          valid: false,
          error: isVi ? "Tên kỹ năng không được để trống." : "Skill name cannot be blank.",
        };
      }
    }
    return { valid: true, error: null };
  }

  // certifications
  if (data.certifications.length > 30) {
    return {
      valid: false,
      error: isVi ? "Tối đa 30 chứng chỉ." : "Maximum 30 certifications allowed.",
    };
  }
  for (let i = 0; i < data.certifications.length; i += 1) {
    const item = data.certifications[i];
    if (!item) continue;
    if (!item.name.trim() || !item.issuer.trim()) {
      return {
        valid: false,
        error: isVi
          ? `Chứng chỉ #${i + 1}: vui lòng nhập Tên chứng chỉ và Đơn vị cấp.`
          : `Certification #${i + 1}: please fill Certification Name and Issuing Organization.`,
      };
    }
    if (item.issue_date && item.expiry_date && item.expiry_date < item.issue_date) {
      return {
        valid: false,
        error: isVi
          ? `Chứng chỉ #${i + 1}: Ngày hết hạn phải lớn hơn hoặc bằng Ngày cấp.`
          : `Certification #${i + 1}: Expiry Date must be on or after Issue Date.`,
      };
    }
    const url = (item.credential_url ?? "").trim();
    if (url && !url.startsWith("http://") && !url.startsWith("https://")) {
      return {
        valid: false,
        error: isVi
          ? `Chứng chỉ #${i + 1}: Link xác thực phải bắt đầu bằng http:// hoặc https://`
          : `Certification #${i + 1}: Credential URL must start with http:// or https://`,
      };
    }
  }
  return { valid: true, error: null };
}
