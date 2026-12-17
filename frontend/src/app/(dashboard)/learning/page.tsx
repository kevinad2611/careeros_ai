import type { Metadata } from "next";
import { LocalizedPageHeader } from "@/components/shared/LocalizedPageHeader";
import { CareerContextBar } from "@/features/career-context/CareerContextBar";
import { LearningEngineWorkspace } from "@/features/growth/components/LearningEngineWorkspace";

export const metadata: Metadata = {
  title: "Học tập & Chứng chỉ | CareerOS AI",
};

export default function LearningPage() {
  return (
    <div className="space-y-6">
      <LocalizedPageHeader
        titleVi="Động cơ Gợi ý Học tập & Chứng chỉ"
        titleEn="Learning & Certification Engine"
        subtitleVi="Khóa học, chứng chỉ chuyên môn và dự án thực hành cá nhân hóa theo Nghề nghiệp L4, kỹ năng còn thiếu và mục tiêu sự nghiệp của bạn."
        subtitleEn="Personalized courses, certifications & hands-on projects tailored to your L4 Occupation, skill gaps, and career goals"
      />
      <CareerContextBar highlightDrift="none" />
      <LearningEngineWorkspace />
    </div>
  );
}
