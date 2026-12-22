import type { Metadata } from "next";
import { EmployerPortalView } from "@/features/employer/components/EmployerPortalView";

export const metadata: Metadata = {
  title: "CareerOS Business · Cổng Nhà tuyển dụng B2B",
};

export default function EmployerStandalonePage() {
  return <EmployerPortalView />;
}
