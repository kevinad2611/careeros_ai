"use client";

import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import {
  AlertTriangle,
  Building2,
  CheckCircle2,
  Clock,
  Mail,
  MapPin,
  MessageSquare,
  Phone,
  ShieldCheck,
  ShieldOff,
  XCircle,
} from "lucide-react";
import { useState } from "react";
import { toast } from "sonner";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent } from "@/components/ui/card";
import { Label } from "@/components/ui/label";
import { Skeleton } from "@/components/ui/skeleton";
import { apiRequest } from "@/lib/api-client";
import { getCandidateInvitationMeta } from "@/lib/invitation-status";
import { formatWorkScheduleVi } from "@/lib/work-schedule";

interface ReceivedInvitation {
  id: string;
  company_name: string;
  tax_code: string;
  kyc_verified: boolean;
  contact_person: string;
  contact_phone: string;
  contact_email?: string | null;
  position_title: string;
  salary_offer_text: string;
  shift_info: string | null;
  interview_location: string;
  interview_time_text: string;
  message: string | null;
  status: string;
  contact_shared: boolean;
  candidate_note?: string | null;
  start_work_date?: string | null;
  end_work_date?: string | null;
  responded_at?: string | null;
  reported_scam: boolean;
  created_at: string;
}

export function CandidateInvitationsView() {
  const queryClient = useQueryClient();
  const [filter, setFilter] = useState<"all" | "pending">("all");
  const [notesById, setNotesById] = useState<Record<string, string>>({});

  const invQuery = useQuery({
    queryKey: ["candidate", "invitations"],
    queryFn: async () => {
      const res = await apiRequest<ReceivedInvitation[]>("/employer/candidate/invitations");
      return res.data;
    },
  });

  const respondMutation = useMutation({
    mutationFn: async (args: {
      id: string;
      action: "accept" | "decline";
      reportScam?: boolean;
      candidateNote?: string;
    }) => {
      const res = await apiRequest(`/employer/candidate/invitations/${args.id}/respond`, {
        method: "POST",
        body: {
          action: args.action,
          candidate_note: args.candidateNote?.trim() || null,
          report_scam: Boolean(args.reportScam),
        },
      });
      return res.data;
    },
    onSuccess: (_, vars) => {
      queryClient.invalidateQueries({ queryKey: ["candidate", "invitations"] });
      toast.success(
        vars.action === "accept"
          ? "Đã đồng ý phỏng vấn & mở khóa SĐT/Email cho doanh nghiệp đã xác thực."
          : vars.reportScam
            ? "Đã từ chối và báo cáo vi phạm tới Control Panel."
            : "Đã cập nhật từ chối / thu hồi chia sẻ liên hệ (Luật BVDLCN 2026).",
      );
    },
    onError: (err: Error) => toast.error(err.message),
  });

  if (invQuery.isLoading) {
    return (
      <div className="space-y-4">
        <Skeleton className="h-14 w-full" />
        <Skeleton className="h-44 w-full" />
      </div>
    );
  }

  const allItems = invQuery.data ?? [];
  const pendingCount = allItems.filter((i) => i.status === "pending").length;
  const items = filter === "pending" ? allItems.filter((i) => i.status === "pending") : allItems;

  return (
    <div className="space-y-6">
      <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
        <div>
          <h1 className="text-xl font-bold tracking-tight text-foreground sm:text-2xl">
            Lời mời Phỏng vấn từ Doanh nghiệp gần bạn
          </h1>
          <p className="mt-1 text-sm text-text-secondary">
            Chỉ doanh nghiệp đã xác thực Mã số thuế (KYC) mới có thể gửi lời mời. SĐT/Email của bạn
            chỉ được mở khóa khi bạn chủ động bấm Đồng ý và có thể thu hồi bất cứ lúc nào.
          </p>
        </div>

        <div className="flex shrink-0 gap-2">
          <Button
            type="button"
            size="sm"
            variant={filter === "all" ? "default" : "outline"}
            onClick={() => setFilter("all")}
          >
            Tất cả ({allItems.length})
          </Button>
          <Button
            type="button"
            size="sm"
            variant={filter === "pending" ? "default" : "outline"}
            onClick={() => setFilter("pending")}
          >
            Chờ phản hồi ({pendingCount})
          </Button>
        </div>
      </div>

      {/* Anti-scam banner */}
      <Card className="border-warning/40 bg-warning/5">
        <CardContent className="flex items-start gap-2.5 p-3.5 text-xs text-foreground">
          <AlertTriangle className="mt-0.5 h-4 w-4 shrink-0 text-warning" />
          <p>
            <strong>Cảnh báo An toàn Tuyển dụng (Điều 17 BLLĐ 2019):</strong> Tuyệt đối{" "}
            <strong>không đóng phí giữ chỗ / phí đồng phục trước</strong> và{" "}
            <strong>không giao bản gốc CCCD/hộ chiếu</strong>. Nếu thấy dấu hiệu bất thường, hãy bấm{" "}
            <em>Báo cáo lừa đảo</em> ngay.
          </p>
        </CardContent>
      </Card>

      {items.length === 0 ? (
        <Card>
          <CardContent className="p-8 text-center text-sm text-text-secondary">
            {filter === "pending"
              ? "Không có lời mời nào đang chờ phản hồi."
              : "Chưa có lời mời phỏng vấn nào. Hãy đảm bảo bạn đã bật trạng thái Đang tìm việc tại trang Hồ sơ cá nhân."}
          </CardContent>
        </Card>
      ) : (
        <div className="space-y-4">
          {items.map((inv) => {
            const meta = getCandidateInvitationMeta({
              status: inv.status,
              companyName: inv.company_name,
              startWorkDate: inv.start_work_date,
              endWorkDate: inv.end_work_date,
            });
            const draftNote = notesById[inv.id] ?? "";

            return (
              <Card
                key={inv.id}
                className={inv.status === "pending" ? "border-primary/40 shadow-sm" : undefined}
              >
                <CardContent className="space-y-4 p-4 sm:p-5">
                  <div className="flex flex-wrap items-start justify-between gap-2">
                    <div className="space-y-1">
                      <div className="flex flex-wrap items-center gap-2">
                        <Building2 className="h-4 w-4 text-primary" />
                        <span className="font-bold text-foreground">{inv.company_name}</span>
                        {inv.kyc_verified ? (
                          <Badge variant="success" className="gap-1 text-[10px]">
                            <ShieldCheck className="h-3 w-3" />
                            MST {inv.tax_code}
                          </Badge>
                        ) : null}
                        <Badge variant={meta.variant}>{meta.label}</Badge>
                      </div>
                      <p className="text-sm font-semibold text-primary">
                        {inv.position_title} · {inv.salary_offer_text}
                      </p>
                    </div>
                    <span className="text-[11px] text-text-muted">
                      Gửi lúc {new Date(inv.created_at).toLocaleString("vi-VN")}
                    </span>
                  </div>

                  <div className="grid gap-2 rounded-lg border border-border bg-surface-muted/30 p-3 text-xs text-text-secondary sm:grid-cols-2">
                    <p className="flex items-center gap-1.5">
                      <MapPin className="h-3.5 w-3.5 shrink-0 text-primary" />
                      <span>
                        <strong>Địa điểm:</strong> {inv.interview_location}
                      </span>
                    </p>
                    <p className="flex items-center gap-1.5">
                      <Clock className="h-3.5 w-3.5 shrink-0 text-primary" />
                      <span>
                        <strong>Thời gian:</strong> {inv.interview_time_text}
                      </span>
                    </p>
                    {inv.shift_info ? (
                      <p>
                        <strong>Ca làm việc:</strong> {formatWorkScheduleVi(inv.shift_info)}
                      </p>
                    ) : null}
                    {inv.start_work_date ? (
                      <p className="font-semibold text-success">
                        <strong>Ngày bắt đầu làm việc:</strong>{" "}
                        {new Date(inv.start_work_date).toLocaleDateString("vi-VN")}
                        {inv.end_work_date
                          ? ` · Kết thúc: ${new Date(inv.end_work_date).toLocaleDateString("vi-VN")}`
                          : ""}
                      </p>
                    ) : null}
                    <p className="flex items-center gap-1.5">
                      <Phone className="h-3.5 w-3.5 shrink-0 text-primary" />
                      <span>
                        <strong>HR liên hệ:</strong> {inv.contact_person} ({inv.contact_phone})
                      </span>
                    </p>
                    {inv.contact_email ? (
                      <p className="flex items-center gap-1.5 sm:col-span-2">
                        <Mail className="h-3.5 w-3.5 shrink-0 text-primary" />
                        <span>
                          <strong>Email tuyển dụng:</strong> {inv.contact_email}
                        </span>
                      </p>
                    ) : null}
                  </div>

                  {inv.message ? (
                    <div className="rounded-lg border border-primary/20 bg-primary/5 p-3 text-xs text-foreground">
                      <p className="flex items-center gap-1.5 font-semibold text-primary">
                        <MessageSquare className="h-3.5 w-3.5" />
                        Lời nhắn từ Nhà tuyển dụng:
                      </p>
                      <p className="mt-1 whitespace-pre-wrap leading-relaxed">{inv.message}</p>
                    </div>
                  ) : null}

                  {inv.candidate_note ? (
                    <div className="rounded-lg border border-border bg-surface p-3 text-xs text-foreground">
                      <p className="font-semibold text-text-secondary">
                        Phản hồi của bạn đã gửi:
                      </p>
                      <p className="mt-1 whitespace-pre-wrap">{inv.candidate_note}</p>
                    </div>
                  ) : null}

                  {inv.status === "pending" ? (
                    <div className="space-y-3 rounded-lg border border-border bg-surface p-3.5">
                      <div className="space-y-1.5">
                        <Label htmlFor={`note-${inv.id}`} className="text-xs font-semibold">
                          Lời nhắn phản hồi gửi Nhà tuyển dụng (tùy chọn — VD: xác nhận giờ đến, đề
                          xuất đổi lịch, hoặc lý do từ chối)
                        </Label>
                        <textarea
                          id={`note-${inv.id}`}
                          rows={2}
                          value={draftNote}
                          onChange={(e) =>
                            setNotesById((prev) => ({ ...prev, [inv.id]: e.target.value }))
                          }
                          placeholder="VD: Tôi đồng ý tham gia phỏng vấn đúng 09:00 thứ Hai. Xin cảm ơn!"
                          className="w-full rounded-md border border-border bg-background px-3 py-2 text-xs text-foreground focus:outline-none focus:ring-2 focus:ring-primary/40"
                        />
                      </div>

                      <div className="flex flex-wrap gap-2">
                        <Button
                          type="button"
                          size="sm"
                          onClick={() =>
                            respondMutation.mutate({
                              id: inv.id,
                              action: "accept",
                              candidateNote: draftNote,
                            })
                          }
                          disabled={respondMutation.isPending}
                        >
                          <CheckCircle2 className="mr-1.5 h-3.5 w-3.5" />
                          Đồng ý phỏng vấn &amp; chia sẻ SĐT/Email
                        </Button>
                        <Button
                          type="button"
                          size="sm"
                          variant="outline"
                          onClick={() =>
                            respondMutation.mutate({
                              id: inv.id,
                              action: "decline",
                              candidateNote: draftNote,
                            })
                          }
                          disabled={respondMutation.isPending}
                        >
                          <XCircle className="mr-1.5 h-3.5 w-3.5" />
                          Từ chối lời mời
                        </Button>
                        <Button
                          type="button"
                          size="sm"
                          variant="ghost"
                          className="text-error"
                          onClick={() =>
                            respondMutation.mutate({
                              id: inv.id,
                              action: "decline",
                              reportScam: true,
                              candidateNote: draftNote || "Báo cáo dấu hiệu tuyển dụng bất thường",
                            })
                          }
                          disabled={respondMutation.isPending}
                        >
                          <AlertTriangle className="mr-1.5 h-3.5 w-3.5" />
                          Báo cáo lừa đảo
                        </Button>
                      </div>
                    </div>
                  ) : inv.status === "accepted" ? (
                    <div className="flex flex-wrap items-center justify-between gap-2 rounded-lg border border-success/30 bg-success/5 p-3 text-xs">
                      <p className="font-medium text-success">
                        Bạn đã đồng ý phỏng vấn · SĐT &amp; Email của bạn đã được mở khóa cho{" "}
                        {inv.company_name}.
                      </p>
                      <Button
                        type="button"
                        size="sm"
                        variant="outline"
                        className="text-error"
                        onClick={() =>
                          respondMutation.mutate({
                            id: inv.id,
                            action: "decline",
                            candidateNote: "Ứng viên chủ động hủy lịch và thu hồi chia sẻ liên hệ.",
                          })
                        }
                        disabled={respondMutation.isPending}
                      >
                        <ShieldOff className="mr-1.5 h-3.5 w-3.5" />
                        Hủy lịch &amp; Ẩn lại SĐT
                      </Button>
                    </div>
                  ) : inv.status !== "pending" ? (
                    <div
                      className={`rounded-lg border p-3 text-xs ${
                        inv.status === "hired"
                          ? "border-success/30 bg-success/5 text-success"
                          : inv.status === "rejected"
                            ? "border-error/30 bg-error/5 text-error"
                            : "border-border bg-surface-muted/40 text-text-secondary"
                      }`}
                    >
                      <p className="font-medium leading-relaxed">{meta.detail}</p>
                    </div>
                  ) : null}
                </CardContent>
              </Card>
            );
          })}
        </div>
      )}
    </div>
  );
}
