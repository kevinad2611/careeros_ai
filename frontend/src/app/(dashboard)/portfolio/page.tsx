import type { Metadata } from "next";
import { LocalizedPageHeader } from "@/components/shared/LocalizedPageHeader";
import { CareerContextBar } from "@/features/career-context/CareerContextBar";
import { PortfolioBuilderWorkspace } from "@/features/portfolio/components/PortfolioBuilderWorkspace";

export const metadata: Metadata = {
  title: "AI Portfolio Generator | CareerOS AI",
};

export default function PortfolioPage() {
  return (
    <div className="space-y-6">
      <LocalizedPageHeader section="portfolio" />
      <CareerContextBar highlightDrift="portfolio" />
      <PortfolioBuilderWorkspace />
    </div>
  );
}
