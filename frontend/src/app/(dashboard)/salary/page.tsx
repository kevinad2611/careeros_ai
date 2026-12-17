import type { Metadata } from "next";
import { LocalizedPageHeader } from "@/components/shared/LocalizedPageHeader";
import { CareerContextBar } from "@/features/career-context/CareerContextBar";
import { SalaryIntelligenceWorkspace } from "@/features/growth/components/SalaryIntelligenceWorkspace";

export const metadata: Metadata = {
  title: "Trí tuệ Lương & Skill ROI | CareerOS AI",
};

export default function SalaryPage() {
  return (
    <div className="space-y-6">
      <LocalizedPageHeader
        titleVi="Trí tuệ Lương & Skill ROI"
        titleEn="Salary Intelligence & Skill ROI"
        subtitleVi="Khảo sát dải lương thị trường theo Nghề nghiệp L4 & khu vực, kỹ năng tăng thu nhập cao nhất, dự báo thăng tiến và kịch bản đàm phán lương."
        subtitleEn="Market Salary Benchmarks by Occupation & Region, High-ROI Skills, Promotion Forecast & Negotiation Playbook"
      />
      <CareerContextBar highlightDrift="none" />
      <SalaryIntelligenceWorkspace />
    </div>
  );
}
