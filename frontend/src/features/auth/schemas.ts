import { z } from "zod";

export const USER_CLASS_OPTIONS = [
  { value: "it_support", label: "IT Support" },
  { value: "ot_engineer", label: "OT Engineer" },
  { value: "data_analyst", label: "Data Analyst" },
  { value: "engineer", label: "Engineer" },
  { value: "it_manager", label: "IT Manager" },
] as const;

export const userClassSchema = z.enum([
  "it_support",
  "ot_engineer",
  "data_analyst",
  "engineer",
  "it_manager",
  "employer",
]);

const strongPasswordSchema = z
  .string()
  .min(8, "Mật khẩu phải có ít nhất 8 ký tự.")
  .max(128, "Mật khẩu tối đa 128 ký tự.")
  .refine((v) => /[A-Z]/.test(v), "Mật khẩu cần ít nhất 1 chữ cái in hoa.")
  .refine((v) => /[a-z]/.test(v), "Mật khẩu cần ít nhất 1 chữ cái thường.")
  .refine((v) => /\d/.test(v), "Mật khẩu cần ít nhất 1 chữ số.");

export const CAREER_GOAL_INTENTS = [
  {
    value: "find_job",
    label_vi: "Tôi muốn tìm việc",
    label_en: "I want to find a job",
  },
  {
    value: "grow_current",
    label_vi: "Tôi muốn phát triển trong nghề hiện tại",
    label_en: "I want to grow in my current profession",
  },
  {
    value: "switch_career",
    label_vi: "Tôi muốn chuyển nghề",
    label_en: "I want to switch careers",
  },
  {
    value: "exploring",
    label_vi: "Tôi chưa biết nên bắt đầu từ đâu",
    label_en: "I am not sure where to start",
  },
] as const;

export const careerGoalIntentSchema = z.enum([
  "find_job",
  "grow_current",
  "switch_career",
  "exploring",
]);

export const registerFormSchema = z.object({
  full_name: z.string().trim().min(2, "Họ tên phải có ít nhất 2 ký tự.").max(150),
  email: z.string().trim().email("Địa chỉ email không hợp lệ."),
  user_class: userClassSchema.optional(),
  career_goal_intent: careerGoalIntentSchema.optional(),
  industry_group_code: z.string().trim().nullable().optional(),
  industry_sector_code: z.string().trim().nullable().optional(),
  specialization_code: z.string().trim().nullable().optional(),
  referral_code: z.string().trim().max(32).optional(),
  password: strongPasswordSchema,
});

export const loginFormSchema = z.object({
  email: z.string().trim().email("Địa chỉ email không hợp lệ."),
  password: z.string().min(1, "Vui lòng nhập mật khẩu."),
});

export const forgotPasswordSchema = z.object({
  email: z.string().trim().email("Địa chỉ email không hợp lệ."),
});

export const resetPasswordSchema = z
  .object({
    access_token: z.string().min(1, "Thiếu mã xác thực đặt lại mật khẩu."),
    new_password: strongPasswordSchema,
    confirm_password: z.string().min(1, "Vui lòng xác nhận mật khẩu."),
  })
  .refine((data) => data.new_password === data.confirm_password, {
    message: "Mật khẩu xác nhận không khớp.",
    path: ["confirm_password"],
  });

export const registerResponseSchema = z.object({
  user_id: z.string(),
  email: z.string(),
  email_verified: z.boolean(),
  message: z.string(),
  industry_group_code: z.string().nullable().optional(),
  industry_sector_code: z.string().nullable().optional(),
  specialization_code: z.string().nullable().optional(),
});

export const loginResponseSchema = z.object({
  access_token: z.string(),
  refresh_token: z.string(),
  token_type: z.string(),
  expires_in: z.number(),
  user: z.object({
    id: z.string(),
    email: z.string(),
    full_name: z.string(),
    user_class: userClassSchema,
    plan: z.string(),
    industry_group_code: z.string().nullable().optional(),
    industry_sector_code: z.string().nullable().optional(),
    specialization_code: z.string().nullable().optional(),
  }),
});

export const logoutResponseSchema = z.object({
  logged_out: z.boolean(),
});

export const verifyEmailResponseSchema = z.object({
  email: z.string(),
  email_verified: z.boolean(),
  message: z.string(),
});

export const forgotPasswordResponseSchema = z.object({
  message: z.string(),
});

export const resetPasswordResponseSchema = z.object({
  password_reset: z.boolean(),
  message: z.string(),
});

export type RegisterFormInput = z.infer<typeof registerFormSchema>;
export type LoginFormInput = z.infer<typeof loginFormSchema>;
export type ForgotPasswordInput = z.infer<typeof forgotPasswordSchema>;
export type ResetPasswordInput = z.infer<typeof resetPasswordSchema>;
