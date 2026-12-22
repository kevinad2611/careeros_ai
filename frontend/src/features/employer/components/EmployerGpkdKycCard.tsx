"use client";

import { useMutation, useQueryClient } from "@tanstack/react-query";
import {
  AlertTriangle,
  ArrowRight,
  CheckCircle2,
  FileCheck2,
  FileUp,
  Loader2,
  RefreshCw,
  ShieldCheck,
  XCircle,
} from "lucide-react";
import { useRef, type ChangeEvent } from "react";
import { toast } from "sonner";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { apiRequest } from "@/lib/api-client";

export interface GpkdMatchField {
  field: string;
  label_vi: string;
  required: boolean;
  declared: string;
  extracted: string;
  matched: boolean;
  reason_vi: string;
}

export interface GpkdMatchReport {
  auto_verified: boolean;
  matched_required_count: number;
  total_required_count: number;
  mismatched_fields: string[];
  extraction_engine: string;
  checked_at: string;
  fields: GpkdMatchField[];
  summary_vi: string;
}

interface EmployerGpkdKycCardProps {
  kycStatus: string;
  gpkdFileName: string | null | undefined;
  matchReport: GpkdMatchReport | null | undefined;
  profileReadyForUpload: boolean;
  onGoToNextStep?: () => void;
}

export function EmployerGpkdKycCard({
  kycStatus,
  gpkdFileName,
  matchReport,
  profileReadyForUpload,
  onGoToNextStep,
}: EmployerGpkdKycCardProps) {
  const queryClient = useQueryClient();
  const fileInputRef = useRef<HTMLInputElement | null>(null);

  const uploadMutation = useMutation({
    mutationFn: async (file: File) => {
      const fd = new FormData();
      fd.append("file", file);
      const res = await apiRequest<{
        kyc_status: string;
        match_report: GpkdMatchReport;
      }>("/employer/kyc/upload-gpkd", {
        method: "POST",
        body: fd,
      });
      return res.data;
    },
    onSuccess: (data) => {
      queryClient.invalidateQueries({ queryKey: ["employer", "me"] });
      queryClient.invalidateQueries({ queryKey: ["employer", "me", "context"] });
      if (data.match_report.auto_verified) {
        toast.success("Xác thực danh tính tự động qua GPKD thành công 100%!");
      } else {
        toast.warning(data.match_report.summary_vi, { duration: 6000 });
      }
    },
    onError: (err: Error) => toast.error(err.message),
  });

  const reverifyMutation = useMutation({
    mutationFn: async () => {
      const res = await apiRequest<{
        kyc_status: string;
        match_report: GpkdMatchReport;
      }>("/employer/kyc/reverify", {
        method: "POST",
      });
      return res.data;
    },
    onSuccess: (data) => {
      queryClient.invalidateQueries({ queryKey: ["employer", "me"] });
      queryClient.invalidateQueries({ queryKey: ["employer", "me", "context"] });
      if (data.match_report.auto_verified) {
        toast.success("Đối chiếu lại thành công — Tài khoản doanh nghiệp đã được xác thực!");
      } else {
        toast.warning(data.match_report.summary_vi, { duration: 6000 });
      }
    },
    onError: (err: Error) => toast.error(err.message),
  });

  function handleFileChange(e: ChangeEvent<HTMLInputElement>) {
    const file = e.target.files?.[0];
    if (!file) return;
    uploadMutation.mutate(file);
    e.target.value = "";
  }

  const isVerified = kycStatus === "verified";

  return (
    <Card className={isVerified ? "border-success/40 bg-success/[0.03]" : "border-primary/30"}>
      <CardHeader className="pb-3">
        <div className="flex flex-wrap items-center justify-between gap-2">
          <CardTitle className="flex items-center gap-2 text-base">
            <FileCheck2 className="h-5 w-5 text-primary" />
            Bước 2B · Tải Giấy phép Kinh doanh (GPKD/ĐKKD) &amp; Đối chiếu Tự động
          </CardTitle>
          {isVerified ? (
            <Badge variant="success" className="gap-1">
              <ShieldCheck className="h-3.5 w-3.5" />
              Đã xác thực danh tính
            </Badge>
          ) : (
            <Badge variant="warning">Chưa xác thực · Cần đối chiếu GPKD</Badge>
          )}
        </div>
        <p className="text-xs leading-relaxed text-text-secondary">
          Tải bản scan PDF hoặc ảnh chụp rõ nét Giấy chứng nhận đăng ký doanh nghiệp (≤ 10 MB). Hệ
          thống sẽ tự động trích xuất <strong>MST, Tên công ty, Người đại diện pháp luật</strong>{" "}
          để so khớp với hồ sơ kê khai ở trên — khớp 100% sẽ tự động mở khóa tài khoản ngay lập tức.
        </p>
      </CardHeader>

      <CardContent className="space-y-4">
        <div className="flex flex-col items-start justify-between gap-3 rounded-xl border-2 border-dashed border-border bg-surface p-4 sm:flex-row sm:items-center">
          <div className="space-y-1 text-xs">
            <p className="font-semibold text-foreground">
              {gpkdFileName
                ? `Tệp GPKD gần nhất: ${gpkdFileName}`
                : "Chưa tải bản scan Giấy phép kinh doanh"}
            </p>
            <p className="text-text-secondary">
              Hỗ trợ PDF, JPG, PNG, WebP (tối đa 10 MB). Tài liệu được lưu trữ riêng tư, tuyệt đối
              không công khai.
            </p>
          </div>

          <div className="flex shrink-0 flex-wrap gap-2">
            <input
              ref={fileInputRef}
              type="file"
              accept=".pdf,.jpg,.jpeg,.png,.webp,application/pdf,image/jpeg,image/png,image/webp"
              onChange={handleFileChange}
              className="hidden"
            />
            <Button
              type="button"
              size="sm"
              disabled={!profileReadyForUpload || uploadMutation.isPending}
              onClick={() => fileInputRef.current?.click()}
            >
              {uploadMutation.isPending ? (
                <>
                  <Loader2 className="mr-1.5 h-4 w-4 animate-spin" />
                  Đang trích xuất &amp; đối chiếu...
                </>
              ) : (
                <>
                  <FileUp className="mr-1.5 h-4 w-4" />
                  {gpkdFileName ? "Tải lại bản scan GPKD" : "Tải bản scan GPKD"}
                </>
              )}
            </Button>

            {gpkdFileName && !isVerified ? (
              <Button
                type="button"
                size="sm"
                variant="outline"
                disabled={reverifyMutation.isPending}
                onClick={() => reverifyMutation.mutate()}
              >
                {reverifyMutation.isPending ? (
                  <Loader2 className="mr-1.5 h-3.5 w-3.5 animate-spin" />
                ) : (
                  <RefreshCw className="mr-1.5 h-3.5 w-3.5" />
                )}
                Đối chiếu lại với GPKD
              </Button>
            ) : null}
          </div>
        </div>

        {!profileReadyForUpload ? (
          <p className="flex items-center gap-1.5 text-xs font-medium text-warning">
            <AlertTriangle className="h-3.5 w-3.5 shrink-0" />
            Vui lòng điền &amp; bấm <strong>Lưu Hồ sơ Doanh nghiệp</strong> (gồm Tên công ty, MST và
            Người đại diện theo pháp luật) ở mục 2A phía trên trước khi tải GPKD.
          </p>
        ) : null}

        {/* Field-by-Field Cross-Match Report */}
        {matchReport ? (
          <div className="space-y-3">
            <div
              className={`rounded-lg border p-3 text-xs ${
                matchReport.auto_verified
                  ? "border-success/40 bg-success/10 text-success"
                  : "border-error/40 bg-error/5 text-error"
              }`}
            >
              <p className="font-semibold">{matchReport.summary_vi}</p>
            </div>

            <div className="overflow-x-auto rounded-lg border border-border">
              <table className="w-full text-left text-xs">
                <thead className="border-b border-border bg-surface-muted/60 text-[11px] text-text-secondary">
                  <tr>
                    <th className="px-3 py-2 font-semibold">Hạng mục đối chiếu</th>
                    <th className="px-3 py-2 font-semibold">Bạn đã kê khai</th>
                    <th className="px-3 py-2 font-semibold">Trích xuất từ GPKD</th>
                    <th className="px-3 py-2 font-semibold">Kết quả</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-border bg-surface">
                  {matchReport.fields.map((f) => (
                    <tr key={f.field}>
                      <td className="px-3 py-2 font-medium text-foreground">
                        {f.label_vi}
                        {f.required ? <span className="ml-1 text-error">*</span> : null}
                      </td>
                      <td className="px-3 py-2 text-text-secondary">{f.declared || "—"}</td>
                      <td className="px-3 py-2 font-mono text-[11px] text-foreground">
                        {f.extracted || "Không đọc được"}
                      </td>
                      <td className="px-3 py-2">
                        {f.matched ? (
                          <span className="inline-flex items-center gap-1 font-semibold text-success">
                            <CheckCircle2 className="h-3.5 w-3.5" />
                            Khớp
                          </span>
                        ) : (
                          <span className="inline-flex items-center gap-1 font-semibold text-error">
                            <XCircle className="h-3.5 w-3.5" />
                            Sai lệch
                          </span>
                        )}
                        <p className="mt-0.5 text-[10px] text-text-muted">{f.reason_vi}</p>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        ) : null}

        {isVerified && onGoToNextStep ? (
          <div className="flex justify-end pt-1">
            <Button type="button" size="sm" onClick={onGoToNextStep}>
              Tiếp tục: Chọn gói B2B hoặc Đăng tin tuyển dụng
              <ArrowRight className="ml-1.5 h-4 w-4" />
            </Button>
          </div>
        ) : null}
      </CardContent>
    </Card>
  );
}
