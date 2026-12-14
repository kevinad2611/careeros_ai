import type { Metadata } from "next";
import { AdminReconciliationsView } from "@/features/admin/components/AdminReconciliationsView";

export const metadata: Metadata = {
  title: "Vietcombank Reconciliation | CareerOS Control Panel",
};

export default function AdminReconciliationsPage() {
  return <AdminReconciliationsView />;
}
