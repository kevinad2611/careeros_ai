import type { ReactNode } from "react";
import { EmployerShell } from "@/features/employer/components/EmployerShell";

export default function EmployerLayout({ children }: { children: ReactNode }) {
  return <EmployerShell>{children}</EmployerShell>;
}
