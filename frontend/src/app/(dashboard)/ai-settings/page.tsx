import type { Metadata } from "next";
import { UserAiSettingsView } from "@/features/ai-settings/components/UserAiSettingsView";

export const metadata: Metadata = {
  title: "Personal AI Agent (BYOK) | CareerOS AI",
};

export default function UserAiSettingsPage() {
  return <UserAiSettingsView />;
}
