import type { Metadata } from "next";
import { LocalizedPageHeader } from "@/components/shared/LocalizedPageHeader";
import { CareerContextBar } from "@/features/career-context/CareerContextBar";
import { CareerAnalyticsWorkspace } from "@/features/growth/components/CareerAnalyticsWorkspace";

export const metadata: Metadata = {
  title: "Phân tích Sự nghiệp | CareerOS AI",
};

export default function AnalyticsPage() {
  return (
    <div className="space-y-6">
      <LocalizedPageHeader
        titleVi="Phân tích Sự nghiệp & Chỉ số Tăng trưởng"
        titleEn="Career Analytics & Growth Score"
        subtitleVi="Theo dõi Career Health Score, Career Success Score, Phiên tăng trưởng hàng tháng, Cảnh báo chủ động & Mục tiêu sự nghiệp."
        subtitleEn="Career Health Score, Career Success Score, North Star Sessions, Alerts & Goals"
      />
      <CareerContextBar highlightDrift="all" />
      <CareerAnalyticsWorkspace />
    </div>
  );
}
