import type { Metadata } from "next";
import { AdminJobRolesView } from "@/features/admin/components/AdminJobRolesView";

export const metadata: Metadata = {
  title: "Standardized Job Roles | CareerOS Control Panel",
};

export default function AdminJobRolesPage() {
  return <AdminJobRolesView />;
}
