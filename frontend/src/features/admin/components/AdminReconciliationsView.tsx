"use client";

import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import {
  AlertTriangle,
  Building2,
  CheckCircle2,
  Loader2,
  RotateCcw,
  ShieldCheck,
  Upload,
  XCircle,
} from "lucide-react";
import { useRef, useState } from "react";
import { toast } from "sonner";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Skeleton } from "@/components/ui/skeleton";
import { apiRequest } from "@/lib/api-client";
import { getAdminDict, useI18n } from "@/lib/i18n";
import { useAdminPermissionsQuery } from "../hooks";

interface ReconciliationItem {
  id: string;
  order_id: string;
  order_code: string;
  plan_code: string;
  order_status: string;
  user_email: string | null;
  gateway_code: string;
  bank_txn_id: string | null;
  expected_amount_vnd: number;
  received_amount_vnd: number | null;
  expected_reference: string;
  received_reference: string | null;
  beneficiary_matched: boolean;
  mismatch_reason: string | null;
  status: string;
  resolution_note: string | null;
  resolved_at: string | null;
  created_at: string;
}

export function AdminReconciliationsView() {
  const { locale, isVi } = useI18n();
  const r = getAdminDict(locale).reconciliations;
  const dateLocale = isVi ? "vi-VN" : "en-US";
  const queryClient = useQueryClient();
  const permsQuery = useAdminPermissionsQuery();
  const permSet = new Set(permsQuery.data?.permissions ?? []);
  const canReconcile = permSet.has("payments:reconcile");
  const canRefund = permSet.has("payments:refund");

  const [statusFilter, setStatusFilter] = useState<string>("");
  const [verifyingId, setVerifyingId] = useState<string | null>(null);
  const [bankTxnId, setBankTxnId] = useState("");
  const [receivedAmount, setReceivedAmount] = useState("");
  const [receivedRef, setReceivedRef] = useState("");
  const [beneficiaryMatched, setBeneficiaryMatched] = useState(true);
  const [note, setNote] = useState("");
  const fileInputRef = useRef<HTMLInputElement | null>(null);
  const [importSummary, setImportSummary] = useState<{
    filename: string;
    total_rows: number;
    matched_count: number;
    mismatch_count: number;
    duplicate_count: number;
    unmatched_count: number;
  } | null>(null);

  const importCsvMutation = useMutation({
    mutationFn: async (file: File) => {
      const formData = new FormData();
      formData.append("file", file);
      const res = await apiRequest<{
        filename: string;
        total_rows: number;
        matched_count: number;
        mismatch_count: number;
        duplicate_count: number;
        unmatched_count: number;
      }>("/admin/payment-reconciliations/import-statement", {
        method: "POST",
        body: formData,
      });
      return res.data;
    },
    onSuccess: (summary) => {
      setImportSummary(summary);
      queryClient.invalidateQueries({ queryKey: ["admin", "reconciliations"] });
      toast.success(
        isVi
          ? `Đã nhập sao kê ${summary.filename}: ${summary.matched_count} khớp (chờ bước 2), ${summary.mismatch_count} lệch, ${summary.duplicate_count} trùng.`
          : `Imported ${summary.filename}: ${summary.matched_count} matched (pending Step 2), ${summary.mismatch_count} mismatch, ${summary.duplicate_count} duplicate.`,
      );
    },
    onError: (err) => toast.error(err instanceof Error ? err.message : "Import failed"),
  });

  const listQuery = useQuery<ReconciliationItem[]>({
    queryKey: ["admin", "reconciliations", statusFilter],
    queryFn: async () => {
      const qs = statusFilter ? `?status=${encodeURIComponent(statusFilter)}` : "";
      const res = await apiRequest<ReconciliationItem[]>(
        `/admin/payment-reconciliations${qs}`,
        { method: "GET" },
      );
      return res.data;
    },
  });

  const verifyMutation = useMutation({
    mutationFn: async (itemId: string) => {
      const res = await apiRequest<ReconciliationItem>(
        `/admin/payment-reconciliations/${itemId}/verify`,
        {
          method: "POST",
          body: {
            bank_txn_id: bankTxnId.trim(),
            received_amount_vnd: Number(receivedAmount || 0),
            received_reference: receivedRef.trim(),
            beneficiary_matched: beneficiaryMatched,
            note: note.trim() || undefined,
          },
        },
      );
      return res.data;
    },
    onSuccess: (res) => {
      setVerifyingId(null);
      queryClient.invalidateQueries({ queryKey: ["admin", "reconciliations"] });
      if (res.status === "matched") {
        toast.success(
          isVi
            ? "Bước 1 đạt: Giao dịch khớp 100%. Có thể bấm Duyệt & Kích hoạt gói (Bước 2)."
            : "Step 1 matched: Transfer verified. Ready for Step 2 approval & activation.",
        );
      } else {
        toast.warning(
          isVi
            ? `Phát hiện lệch thông tin: ${res.mismatch_reason ?? "Không khớp"}. Gói KHÔNG được kích hoạt.`
            : `Mismatch detected: ${res.mismatch_reason ?? "Invalid"}. Plan NOT activated.`,
        );
      }
    },
    onError: (err) => toast.error(err instanceof Error ? err.message : "Request failed"),
  });

  const approveMutation = useMutation({
    mutationFn: async (itemId: string) => {
      const res = await apiRequest<ReconciliationItem>(
        `/admin/payment-reconciliations/${itemId}/approve`,
        {
          method: "POST",
          body: { note: "Approved via Finance Reconciliation Queue" },
        },
      );
      return res.data;
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["admin", "reconciliations"] });
      toast.success(
        isVi
          ? "Đã duyệt đối soát & kích hoạt gói thành công (idempotent, đã ghi audit)."
          : "Reconciliation approved & subscription activated (idempotent, audited).",
      );
    },
    onError: (err) => toast.error(err instanceof Error ? err.message : "Request failed"),
  });

  const rejectMutation = useMutation({
    mutationFn: async (itemId: string) => {
      const res = await apiRequest<ReconciliationItem>(
        `/admin/payment-reconciliations/${itemId}/reject`,
        {
          method: "POST",
          body: { note: "Rejected by Finance Admin" },
        },
      );
      return res.data;
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["admin", "reconciliations"] });
      toast.success(isVi ? "Đã từ chối khoản đối soát." : "Reconciliation rejected.");
    },
    onError: (err) => toast.error(err instanceof Error ? err.message : "Request failed"),
  });

  const refundMutation = useMutation({
    mutationFn: async ({ orderId, reason }: { orderId: string; reason: string }) => {
      await apiRequest(`/admin/orders/${orderId}/refund`, {
        method: "POST",
        body: { reason },
      });
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["admin", "reconciliations"] });
      toast.success(
        isVi
          ? "Đã ghi nhận hoàn tiền và cập nhật trạng thái đơn."
          : "Order refunded and audited successfully.",
      );
    },
    onError: (err) => toast.error(err instanceof Error ? err.message : "Request failed"),
  });

  function openVerify(item: ReconciliationItem) {
    setVerifyingId(item.id);
    setBankTxnId(item.bank_txn_id ?? "");
    setReceivedAmount(String(item.received_amount_vnd ?? item.expected_amount_vnd));
    setReceivedRef(item.received_reference ?? item.expected_reference);
    setBeneficiaryMatched(true);
    setNote("");
  }

  function statusBadge(st: string) {
    if (st === "approved") return <Badge variant="success">{r.badges.approved}</Badge>;
    if (st === "matched") return <Badge variant="ai">{r.badges.matched}</Badge>;
    if (st === "mismatch") return <Badge variant="error">{r.badges.mismatch}</Badge>;
    if (st === "rejected") return <Badge variant="outline">{r.badges.rejected}</Badge>;
    if (st === "refunded") return <Badge variant="outline">{r.badges.refunded}</Badge>;
    return <Badge variant="warning">{r.badges.pending}</Badge>;
  }

  const statuses = [
    { key: "", label: r.filters.all },
    { key: "pending", label: r.filters.pending },
    { key: "matched", label: r.filters.matched },
    { key: "mismatch", label: r.filters.mismatch },
    { key: "approved", label: r.filters.approved },
    { key: "refunded", label: r.filters.refunded },
  ];

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-start justify-between gap-3">
        <div>
          <h1 className="flex items-center gap-2 text-2xl font-bold tracking-tight text-foreground">
            <Building2 className="h-6 w-6 text-primary" />
            {r.title}
          </h1>
          <p className="mt-1 text-sm text-text-secondary">{r.subtitle}</p>
        </div>
        {canReconcile ? (
          <div>
            <input
              ref={fileInputRef}
              type="file"
              accept=".csv,text/csv"
              className="hidden"
              onChange={(e) => {
                const file = e.target.files?.[0];
                if (file) {
                  importCsvMutation.mutate(file);
                  e.target.value = "";
                }
              }}
            />
            <Button
              type="button"
              variant="outline"
              disabled={importCsvMutation.isPending}
              onClick={() => fileInputRef.current?.click()}
            >
              {importCsvMutation.isPending ? (
                <Loader2 className="mr-1.5 h-4 w-4 animate-spin" />
              ) : (
                <Upload className="mr-1.5 h-4 w-4" />
              )}
              {isVi ? "Nhập sao kê Vietcombank (CSV)" : "Import Vietcombank Statement (CSV)"}
            </Button>
          </div>
        ) : null}
      </div>

      {importSummary ? (
        <div className="rounded-lg border border-primary/30 bg-primary-soft/40 px-4 py-3 text-xs text-foreground">
          <p className="font-semibold">
            {isVi ? "Kết quả đối chiếu sao kê:" : "Statement import summary:"}{" "}
            <span className="font-mono">{importSummary.filename}</span> ({importSummary.total_rows}{" "}
            {isVi ? "dòng" : "rows"})
          </p>
          <p className="mt-1 text-text-secondary">
            {isVi
              ? `Khớp (chờ người thứ 2 duyệt): ${importSummary.matched_count} · Lệch tiền/nội dung: ${importSummary.mismatch_count} · Trùng mã GD: ${importSummary.duplicate_count} · Không khớp đơn: ${importSummary.unmatched_count}`
              : `Matched (awaiting 2nd approver): ${importSummary.matched_count} · Mismatch: ${importSummary.mismatch_count} · Duplicate: ${importSummary.duplicate_count} · Unmatched: ${importSummary.unmatched_count}`}
          </p>
        </div>
      ) : null}

      <div className="flex flex-wrap gap-2">
        {statuses.map((st) => (
          <Button
            key={st.key || "all"}
            type="button"
            size="sm"
            variant={statusFilter === st.key ? "default" : "outline"}
            onClick={() => setStatusFilter(st.key)}
          >
            {st.label}
          </Button>
        ))}
      </div>

      {listQuery.isLoading ? (
        <Skeleton className="h-64 w-full" />
      ) : !listQuery.data || listQuery.data.length === 0 ? (
        <Card>
          <CardContent className="p-8 text-center text-sm text-text-secondary">
            {isVi
              ? "Chưa có khoản đối soát Vietcombank nào trong bộ lọc này."
              : "No Vietcombank reconciliation items match this filter."}
          </CardContent>
        </Card>
      ) : (
        <div className="space-y-3">
          {listQuery.data.map((item) => (
            <Card key={item.id}>
              <CardHeader className="pb-2">
                <div className="flex flex-wrap items-center justify-between gap-2">
                  <div className="flex flex-wrap items-center gap-2">
                    <CardTitle className="font-mono text-sm">{item.order_code}</CardTitle>
                    {statusBadge(item.status)}
                    <Badge variant="outline" className="font-mono text-[11px]">
                      {item.plan_code}
                    </Badge>
                  </div>
                  <span className="font-mono text-sm font-bold text-primary">
                    {item.expected_amount_vnd.toLocaleString(dateLocale)} VNĐ
                  </span>
                </div>
                <p className="text-xs text-text-secondary">
                  {item.user_email ?? "—"} · {isVi ? "Mã tham chiếu:" : "Reference:"}{" "}
                  <span className="font-mono font-semibold text-foreground">
                    {item.expected_reference}
                  </span>{" "}
                  · {new Date(item.created_at).toLocaleString(dateLocale)}
                </p>
              </CardHeader>
              <CardContent className="space-y-3">
                {item.mismatch_reason ? (
                  <div className="flex items-start gap-2 rounded-lg border border-error/30 bg-error/10 p-2.5 text-xs text-error">
                    <AlertTriangle className="mt-0.5 h-4 w-4 shrink-0" />
                    <span>{item.mismatch_reason}</span>
                  </div>
                ) : null}

                {verifyingId === item.id ? (
                  <div className="space-y-3 rounded-lg border border-primary/30 bg-primary-soft/30 p-3">
                    <div className="grid gap-3 sm:grid-cols-3">
                      <div className="space-y-1">
                        <Label className="text-xs">
                          {isVi ? "Mã giao dịch ngân hàng (FT...)" : "Bank Transaction ID"}
                        </Label>
                        <Input
                          value={bankTxnId}
                          onChange={(e) => setBankTxnId(e.target.value)}
                          placeholder="VCB-FT-..."
                        />
                      </div>
                      <div className="space-y-1">
                        <Label className="text-xs">
                          {isVi ? "Số tiền thực nhận (VNĐ)" : "Received Amount (VND)"}
                        </Label>
                        <Input
                          type="number"
                          value={receivedAmount}
                          onChange={(e) => setReceivedAmount(e.target.value)}
                        />
                      </div>
                      <div className="space-y-1">
                        <Label className="text-xs">
                          {isVi ? "Nội dung chuyển khoản nhận được" : "Received Transfer Reference"}
                        </Label>
                        <Input
                          value={receivedRef}
                          onChange={(e) => setReceivedRef(e.target.value)}
                        />
                      </div>
                    </div>
                    <div className="flex flex-wrap items-center justify-between gap-2">
                      <label className="flex items-center gap-2 text-xs text-foreground">
                        <input
                          type="checkbox"
                          checked={beneficiaryMatched}
                          onChange={(e) => setBeneficiaryMatched(e.target.checked)}
                        />
                        {isVi
                          ? "Đã xác nhận đúng tài khoản thụ hưởng Vietcombank của CareerOS"
                          : "Confirmed matching CareerOS Vietcombank beneficiary account"}
                      </label>
                      <div className="flex items-center gap-2">
                        <Button
                          type="button"
                          size="sm"
                          variant="outline"
                          onClick={() => setVerifyingId(null)}
                        >
                          {isVi ? "Hủy" : "Cancel"}
                        </Button>
                        <Button
                          type="button"
                          size="sm"
                          disabled={verifyMutation.isPending || !bankTxnId.trim()}
                          onClick={() => verifyMutation.mutate(item.id)}
                        >
                          {verifyMutation.isPending ? (
                            <Loader2 className="mr-1.5 h-3.5 w-3.5 animate-spin" />
                          ) : (
                            <ShieldCheck className="mr-1.5 h-3.5 w-3.5" />
                          )}
                          {isVi ? "Chạy đối chiếu Bước 1" : "Run Step 1 Match"}
                        </Button>
                      </div>
                    </div>
                  </div>
                ) : (
                  <div className="flex flex-wrap items-center gap-2">
                    {canReconcile && (item.status === "pending" || item.status === "mismatch") ? (
                      <Button
                        type="button"
                        size="sm"
                        variant="outline"
                        onClick={() => openVerify(item)}
                      >
                        <ShieldCheck className="mr-1.5 h-3.5 w-3.5" />
                        {isVi ? "Bước 1: Nhập sao kê đối chiếu" : "Step 1: Verify Statement"}
                      </Button>
                    ) : null}

                    {canReconcile && item.status === "matched" ? (
                      <Button
                        type="button"
                        size="sm"
                        disabled={approveMutation.isPending}
                        onClick={() => approveMutation.mutate(item.id)}
                      >
                        <CheckCircle2 className="mr-1.5 h-3.5 w-3.5" />
                        {isVi ? "Bước 2: Duyệt & Kích hoạt gói" : "Step 2: Approve & Activate"}
                      </Button>
                    ) : null}

                    {canReconcile &&
                    item.status !== "approved" &&
                    item.status !== "rejected" &&
                    item.status !== "refunded" ? (
                      <Button
                        type="button"
                        size="sm"
                        variant="outline"
                        disabled={rejectMutation.isPending}
                        onClick={() => rejectMutation.mutate(item.id)}
                      >
                        <XCircle className="mr-1.5 h-3.5 w-3.5" />
                        {isVi ? "Từ chối" : "Reject"}
                      </Button>
                    ) : null}

                    {canRefund && item.status === "approved" && item.order_status === "paid" ? (
                      <Button
                        type="button"
                        size="sm"
                        variant="outline"
                        disabled={refundMutation.isPending}
                        onClick={() => {
                          const reason = window.prompt(
                            isVi
                              ? "Nhập lý do hoàn tiền (tối thiểu 5 ký tự):"
                              : "Enter refund reason (min 5 chars):",
                          );
                          if (reason && reason.trim().length >= 5) {
                            refundMutation.mutate({ orderId: item.order_id, reason: reason.trim() });
                          }
                        }}
                      >
                        <RotateCcw className="mr-1.5 h-3.5 w-3.5" />
                        {isVi ? "Hoàn tiền có kiểm toán" : "Audited Refund"}
                      </Button>
                    ) : null}
                  </div>
                )}
              </CardContent>
            </Card>
          ))}
        </div>
      )}
    </div>
  );
}
