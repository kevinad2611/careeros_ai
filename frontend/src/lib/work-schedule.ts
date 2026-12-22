export const WORK_SCHEDULE_LABELS_VI: Record<string, string> = {
  office_hours: "Giờ hành chính (8h–17h)",
  day_shift: "Ca ngày",
  night_shift: "Ca đêm",
  rotating_shift: "Xoay ca (Ca 1 / Ca 2 / Ca 3)",
  overtime_ok: "Sẵn sàng tăng ca (OT)",
  flexible_part_time: "Linh hoạt / Bán thời gian",
};

export function formatWorkScheduleVi(
  raw: string | string[] | null | undefined,
): string {
  if (!raw) return "";
  const list = Array.isArray(raw)
    ? raw
    : raw
        .split(",")
        .map((s) => s.trim())
        .filter(Boolean);
  return list.map((code) => WORK_SCHEDULE_LABELS_VI[code] ?? code).join(", ");
}
