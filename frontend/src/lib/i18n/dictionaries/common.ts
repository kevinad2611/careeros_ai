import type { Locale } from "../types";

export const commonDict = {
  vi: {
    nav: {
      groupCore: "Nền tảng Lõi",
      groupGrowth: "Tăng trưởng Sự nghiệp",
      dashboard: "Tổng quan",
      profile: "Hồ sơ cá nhân",
      resume: "Phân tích & Tạo CV",
      career: "Cố vấn Sự nghiệp AI",
      portfolio: "Hồ sơ Portfolio AI",
      interview: "Phỏng vấn AI",
      salary: "Trí tuệ Lương & ROI",
      learning: "Học tập & Chứng chỉ",
      analytics: "Phân tích Sự nghiệp",
      referral: "Giới thiệu & Thưởng",
      billing: "Gói & Thanh toán",
    },
    shell: {
      workspace: "Không gian làm việc CareerOS AI",
      updateProfile: "Cập nhật hồ sơ",
      logout: "Đăng xuất",
      closeMenu: "Đóng menu",
      openMenu: "Mở menu điều hướng",
      currentPlanLabel: "Gói hiện tại",
      managePlan: "Quản lý / Nâng cấp",
      tierNames: {
        free: "Miễn phí",
        job_hunt_pass: "Săn việc 14 ngày",
        monthly_premium: "Premium Tháng",
        professional: "Professional",
      },
    },
    quotaBanner: {
      exhaustedTitle: (limit: number) =>
        `Bạn đã sử dụng hết ${limit}/${limit} lượt AI miễn phí trong tháng`,
      lowTitle: (remaining: number, limit: number) =>
        `Cảnh báo: Bạn chỉ còn ${remaining}/${limit} lượt AI miễn phí trong tháng này`,
      subtitle:
        "Nâng cấp Gói Săn việc Ngắn hạn (49k/14 ngày), Premium Tháng (99k/30 ngày) hoặc Professional (299k/30 ngày) qua VietQR tự động.",
      upgradeCta: "Xem gói nâng cấp",
    },
    paywall: {
      defaultReason: "Bạn đã sử dụng hết 5 lượt AI miễn phí trong tháng này.",
      closeLabel: "Đóng hộp thoại",
      badge: "Nâng cấp CareerOS AI",
      title: "Chọn gói phù hợp nhu cầu của bạn",
      jobHuntTitle: "Gói Săn việc Ngắn hạn",
      jobHuntBadge: "14 ngày",
      jobHuntPrice: "49.000",
      jobHuntDuration: "VNĐ / 14 ngày",
      jobHuntPerks: [
        "Không giới hạn lượt AI trong 14 ngày liên tục",
        "CV ATS PDF+DOCX, chấm JD, Cover Letter, Lộ trình & Phỏng vấn HR/Tech",
      ],
      jobHuntCta: "Chọn Gói 14 ngày (49k)",
      premiumTitle: "Gói Premium Tháng",
      premiumBadge: "Phổ biến nhất",
      premiumPrice: "99.000",
      perMonth: "VNĐ / 30 ngày",
      perks: [
        "Toàn bộ quyền lợi Săn việc suốt 30 ngày + 2 bản Portfolio VI & EN + Tên miền riêng",
        "Mở khóa LinkedIn Sync, Học tập & Chứng chỉ, Trí tuệ Lương (Junior→Lead) & Career Analytics",
      ],
      upgradeNow: "Chọn Premium Tháng (99k)",
      proTitle: "Gói Professional",
      proBadge: "Executive",
      proPrice: "299.000",
      proPerks: [
        "Toàn bộ quyền lợi Gói Premium Tháng suốt 30 ngày",
        "Mở khóa Phỏng vấn Lãnh đạo & Giọng nói (Voice), Khung lương Manager/Director, Dự báo Thăng tiến & Báo cáo Executive",
      ],
      proCta: "Chọn Professional (299k)",
      later: "Để sau",
    },
    outputLanguage: {
      resumeLabel: "Ngôn ngữ kết quả phân tích CV",
      resumeHelper: "Chọn Tiếng Việt hoặc Tiếng Anh cho bản đánh giá ATS, điểm mạnh/yếu và gợi ý sửa CV.",
      careerLabel: "Ngôn ngữ lộ trình & Thiếu hụt kỹ năng",
      careerHelper: "AI sẽ biên soạn 12 hành động, sản phẩm đầu ra và gợi ý chứng chỉ theo ngôn ngữ đã chọn.",
      portfolioLabel: "Ngôn ngữ nội dung Portfolio & PDF",
      portfolioHelper: "Áp dụng cho cả trang Website Portfolio công khai và file PDF A4 xuất ra.",
    },
  },
  en: {
    nav: {
      groupCore: "Core Platform",
      groupGrowth: "Career Growth",
      dashboard: "Dashboard",
      profile: "User Profile",
      resume: "AI Resume & Cover Letter",
      career: "AI Career Coach",
      portfolio: "AI Portfolio",
      interview: "AI Interview Coach",
      salary: "Salary Intelligence",
      learning: "Learning & Certs",
      analytics: "Career Analytics",
      referral: "Referral Rewards",
      billing: "Plans & Billing",
    },
    shell: {
      workspace: "CareerOS AI Workspace",
      updateProfile: "Update Profile",
      logout: "Sign Out",
      closeMenu: "Close menu",
      openMenu: "Open navigation menu",
      currentPlanLabel: "Current Plan",
      managePlan: "Manage / Upgrade",
      tierNames: {
        free: "Free",
        job_hunt_pass: "14-Day Job Hunt",
        monthly_premium: "Monthly Premium",
        professional: "Professional",
      },
    },
    quotaBanner: {
      exhaustedTitle: (limit: number) =>
        `You have used all ${limit}/${limit} free AI requests this month`,
      lowTitle: (remaining: number, limit: number) =>
        `Heads up: You only have ${remaining}/${limit} free AI request left this month`,
      subtitle:
        "Upgrade to 14-Day Job-Hunt Pass (49k), Monthly Premium (99k), or Professional (299k) via instant VietQR.",
      upgradeCta: "View Plans",
    },
    paywall: {
      defaultReason: "You have used all 5 free AI requests for this billing month.",
      closeLabel: "Close dialog",
      badge: "Upgrade CareerOS AI",
      title: "Choose the right plan for your goal",
      jobHuntTitle: "14-Day Job-Hunt Pass",
      jobHuntBadge: "14 days",
      jobHuntPrice: "49,000",
      jobHuntDuration: "VND / 14 days",
      jobHuntPerks: [
        "Unlimited AI requests for 14 consecutive days",
        "ATS CV PDF+DOCX, JD Match, Cover Letter, Roadmap & HR/Tech Interviews",
      ],
      jobHuntCta: "Choose 14-Day Pass (49k)",
      premiumTitle: "Monthly Premium",
      premiumBadge: "Most Popular",
      premiumPrice: "99,000",
      perMonth: "VND / 30 days",
      perks: [
        "All Job-Hunt benefits for 30 days + 2 VI/EN Portfolios + Custom Domain",
        "Unlocks LinkedIn Sync, Learning Hub, Salary Intelligence (Junior→Lead) & Full Analytics",
      ],
      upgradeNow: "Choose Monthly Premium (99k)",
      proTitle: "Professional Plan",
      proBadge: "Executive",
      proPrice: "299,000",
      proPerks: [
        "Everything in Monthly Premium for 30 days",
        "Unlocks Leadership & Voice Interviews, Manager/Director Salary Forecast & Executive Reports",
      ],
      proCta: "Choose Professional (299k)",
      later: "Maybe Later",
    },
    outputLanguage: {
      resumeLabel: "CV Analysis Output Language",
      resumeHelper: "Choose Vietnamese or English for your ATS summary, strengths, weaknesses, and tips.",
      careerLabel: "Roadmap & Skill Gap Language",
      careerHelper: "AI will generate all 12 monthly actions, deliverables, and certification tips in this language.",
      portfolioLabel: "Portfolio Website & PDF Language",
      portfolioHelper: "Applies to your AI-written portfolio copy, public page labels, and exported A4 PDF.",
    },
  },
} as const;

export function getCommonDict(locale: Locale) {
  return commonDict[locale];
}
