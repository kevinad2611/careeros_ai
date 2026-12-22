import type { Metadata } from "next";
import { CandidateInvitationsView } from "@/features/employer/components/CandidateInvitationsView";

export const metadata: Metadata = {
  title: "Lời mời Phỏng vấn | CareerOS AI",
};

export default function CandidateInvitationsPage() {
  return <CandidateInvitationsView />;
}
