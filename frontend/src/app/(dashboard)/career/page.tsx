import type { Metadata } from "next";
import { Suspense } from "react";
import { LocalizedPageHeader } from "@/components/shared/LocalizedPageHeader";
import { Skeleton } from "@/components/ui/skeleton";
import { CareerContextBar } from "@/features/career-context/CareerContextBar";
import { CareerCoachWorkspace } from "@/features/career/components/CareerCoachWorkspace";

export const metadata: Metadata = {
  title: "AI Career Coach | CareerOS AI",
};

export default function CareerPage() {
  return (
    <div className="space-y-6">
      <LocalizedPageHeader section="career" />
      <CareerContextBar highlightDrift="roadmap" />
      <Suspense fallback={<Skeleton className="h-96 w-full" />}>
        <CareerCoachWorkspace />
      </Suspense>
    </div>
  );
}
