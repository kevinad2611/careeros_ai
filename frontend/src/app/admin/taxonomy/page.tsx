import type { Metadata } from "next";
import { AdminTaxonomyView } from "@/features/admin/components/AdminTaxonomyView";

export const metadata: Metadata = {
  title: "Career Taxonomy Master Data | CareerOS Control Panel",
};

export default function AdminTaxonomyPage() {
  return <AdminTaxonomyView />;
}
