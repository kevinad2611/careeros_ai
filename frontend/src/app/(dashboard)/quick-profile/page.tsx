import type { Metadata } from "next";
import { WorkerDossierView } from "@/features/worker-dossier/components/WorkerDossierView";

export const metadata: Metadata = {
  title: "Hồ sơ Phổ thông & HĐLĐ | CareerOS AI",
};

export default function QuickProfilePage() {
  return <WorkerDossierView />;
}
