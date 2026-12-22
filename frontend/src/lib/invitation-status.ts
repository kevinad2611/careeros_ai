export type InvitationBadgeVariant = "warning" | "success" | "error" | "outline" | "ai";

export interface InvitationStatusPresentation {
  label: string;
  variant: InvitationBadgeVariant;
  detail: string;
}

function fmtDateVi(iso: string | null | undefined): string | null {
  if (!iso) return null;
  const d = new Date(iso);
  if (Number.isNaN(d.getTime())) return null;
  return d.toLocaleDateString("vi-VN");
}

export function getEmployerInvitationMeta(args: {
  status: string;
  contactShared: boolean;
  startWorkDate?: string | null;
  endWorkDate?: string | null;
}): InvitationStatusPresentation {
  const start = fmtDateVi(args.startWorkDate);
  const end = fmtDateVi(args.endWorkDate);

  switch (args.status) {
    case "pending":
      return {
        label: "Chờ ứng viên phản hồi",
        variant: "warning",
        detail:
          "Đang chờ ứng viên xem xét lời mời. SĐT và Email tạm ẩn cho đến khi ứng viên chủ động đồng ý phỏng vấn (Luật BVDLCN 01/01/2026).",
      };
    case "accepted":
      return {
        label: "Ứng viên đã đồng ý phỏng vấn",
        variant: "success",
        detail: args.contactShared
          ? "Ứng viên đã đồng ý phỏng vấn — SĐT và Email tạm mở khóa để phối hợp lịch phỏng vấn."
          : "Ứng viên đã đồng ý phỏng vấn.",
      };
    case "interviewed":
      return {
        label: "Đã phỏng vấn · Chờ chốt kết quả",
        variant: "ai",
        detail:
          "Đã hoàn tất phỏng vấn. Vui lòng chốt kết quả Trúng tuyển (kèm ngày nhận việc) hoặc Không đạt để đóng hồ sơ tuyển dụng.",
      };
    case "declined":
      return {
        label: "Ứng viên đã từ chối lời mời",
        variant: "error",
        detail:
          "Ứng viên đã từ chối lời mời phỏng vấn này. Toàn bộ thông tin cá nhân (SĐT/Email) đã được ẩn và không thể truy cập.",
      };
    case "rejected":
      return {
        label: "Không đạt phỏng vấn",
        variant: "error",
        detail:
          "Hồ sơ đã chốt Không đạt sau phỏng vấn. Toàn bộ SĐT và Email ứng viên đã tự động thu hồi vĩnh viễn theo Luật BVDLCN 01/01/2026.",
      };
    case "hired":
      return {
        label: "Đã trúng tuyển · Đang làm việc",
        variant: "success",
        detail: `Đã chốt Trúng tuyển${start ? ` (nhận việc từ ${start})` : ""}. SĐT và Email đã tự động thu hồi khỏi cổng tuyển dụng — chuyển sang quản lý hồ sơ nhân sự nội bộ theo Luật BVDLCN 01/01/2026.`,
      };
    case "employment_ended":
      return {
        label: "Đã kết thúc làm việc / Hết hạn HĐLĐ",
        variant: "outline",
        detail: `Người lao động đã kết thúc làm việc / hết hạn HĐLĐ${start && end ? ` (từ ${start} đến ${end})` : end ? ` (ngày kết thúc ${end})` : ""}. Hồ sơ tuyển dụng đã đóng và toàn bộ PII đã được ẩn hoàn toàn.`,
      };
    case "revoked":
      return {
        label: "Doanh nghiệp đã thu hồi lời mời",
        variant: "outline",
        detail:
          "Doanh nghiệp đã chủ động thu hồi lời mời phỏng vấn này. Thông tin liên hệ của ứng viên đã được ẩn.",
      };
    default:
      return {
        label: args.status,
        variant: "outline",
        detail: "Trạng thái hồ sơ tuyển dụng đã được ghi nhận.",
      };
  }
}

export function getCandidateInvitationMeta(args: {
  status: string;
  companyName: string;
  startWorkDate?: string | null;
  endWorkDate?: string | null;
}): InvitationStatusPresentation {
  const start = fmtDateVi(args.startWorkDate);
  const end = fmtDateVi(args.endWorkDate);

  switch (args.status) {
    case "pending":
      return {
        label: "Chờ bạn phản hồi",
        variant: "warning",
        detail:
          "Doanh nghiệp đã xác thực MST đang chờ bạn phản hồi. SĐT và Email của bạn vẫn đang được ẩn tuyệt đối.",
      };
    case "accepted":
      return {
        label: "Đã đồng ý phỏng vấn",
        variant: "success",
        detail: `Bạn đã đồng ý phỏng vấn · SĐT & Email tạm mở khóa cho ${args.companyName} để sắp xếp lịch. Bạn có thể hủy lịch và ẩn lại SĐT bất cứ lúc nào.`,
      };
    case "interviewed":
      return {
        label: "Đã tham gia phỏng vấn · Chờ kết quả",
        variant: "ai",
        detail: `Bạn đã tham gia phỏng vấn tại ${args.companyName} và đang chờ doanh nghiệp thông báo kết quả.`,
      };
    case "declined":
      return {
        label: "Bạn đã từ chối lời mời",
        variant: "outline",
        detail:
          "Bạn đã từ chối lời mời phỏng vấn này. SĐT và Email của bạn không được chia sẻ (hoặc đã được ẩn lại) theo Luật BVDLCN 01/01/2026.",
      };
    case "rejected":
      return {
        label: "Không đạt phỏng vấn",
        variant: "error",
        detail: `Kết quả phỏng vấn tại ${args.companyName}: Không đạt. Toàn bộ SĐT và Email của bạn đã được hệ thống tự động thu hồi và ẩn khỏi doanh nghiệp này.`,
      };
    case "hired":
      return {
        label: "Đã trúng tuyển · Đang làm việc",
        variant: "success",
        detail: `Chúc mừng bạn đã trúng tuyển tại ${args.companyName}${start ? ` (bắt đầu từ ${start})` : ""}. Kinh nghiệm đã tự động cập nhật vào Hồ sơ cá nhân; nút Đang tìm việc tạm khóa cho đến khi bạn kết thúc làm việc tại đây.`,
      };
    case "employment_ended":
      return {
        label: "Đã kết thúc làm việc / Hết hạn HĐLĐ",
        variant: "outline",
        detail: `Đã ghi nhận kết thúc làm việc / hết hạn HĐLĐ tại ${args.companyName}${start && end ? ` (${start} – ${end})` : end ? ` (kết thúc ${end})` : ""}. Trạng thái Đang tìm việc của bạn đã được mở khóa và PII trên cổng tuyển dụng đã ẩn hoàn toàn.`,
      };
    case "revoked":
      return {
        label: "Doanh nghiệp đã thu hồi lời mời",
        variant: "outline",
        detail: `${args.companyName} đã thu hồi lời mời phỏng vấn này. Thông tin cá nhân của bạn được bảo vệ và không chia sẻ.`,
      };
    default:
      return {
        label: args.status,
        variant: "outline",
        detail: "",
      };
  }
}
