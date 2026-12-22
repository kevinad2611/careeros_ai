"use client";

import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import {
  Building2,
  CheckCircle2,
  CreditCard,
  RefreshCw,
  ShieldAlert,
  ShieldCheck,
  XCircle,
} from "lucide-react";
import { toast } from "sonner";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Skeleton } from "@/components/ui/skeleton";
import { apiRequest } from "@/lib/api-client";

interface AdminB2BOrderRow {
  id: string;
  order_code: string;
  company_name: string;
  tax_code: string;
  plan_code: string;
  billing_model: string;
  amount_vnd: number;
  job_post_credits: number;
  candidate_credits: number;
  duration_days: number;
  payment_ref: string;
  status: string;
}

interface AdminEmployerRow {
  id: string;
  company_name: string;
  tax_code: string;
  business_type: string;
  contact_person: string;
  contact_phone: string;
  contact_email: string;
  location_summary: string | null;
  street_address: string | null;
  kyc_status: "pending" | "verified" | "rejected" | "suspended";
  kyc_notes: string | null;
}

export function AdminEmployersView() {
  const queryClient = useQueryClient();

  const employersQuery = useQuery({
    queryKey: ["admin", "employers"],
    queryFn: async () => {
      const res = await apiRequest<AdminEmployerRow[]>("/employer/admin/accounts");
      return res.data;
    },
  });

  const ordersQuery = useQuery({
    queryKey: ["admin", "employer-b2b-orders"],
    queryFn: async () => {
      const res = await apiRequest<AdminB2BOrderRow[]>("/employer/admin/orders");
      return res.data;
    },
  });

  const confirmOrderMutation = useMutation({
    mutationFn: async (orderId: string) => {
      const res = await apiRequest(`/employer/admin/orders/${orderId}/confirm-paid`, {
        method: "POST",
        body: { reason: "Đối soát thanh toán gói tuyển dụng B2B hợp lệ" },
      });
      return res.data;
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["admin", "employer-b2b-orders"] });
      toast.success("Đã xác nhận thanh toán & cộng Credit B2B vào Ví Doanh nghiệp.");
    },
    onError: (err: Error) => toast.error(err.message),
  });

  const kycMutation = useMutation({
    mutationFn: async (args: { id: string; decision: "verified" | "rejected" | "suspended"; notes: string }) => {
      const res = await apiRequest(`/employer/admin/accounts/${args.id}/kyc`, {
        method: "POST",
        body: { decision: args.decision, notes: args.notes },
      });
      return res.data;
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["admin", "employers"] });
      toast.success("Đã cập nhật trạng thái KYC Doanh nghiệp & ghi Audit Log.");
    },
    onError: (err: Error) => toast.error(err.message),
  });

  if (employersQuery.isLoading) {
    return (
      <div className="space-y-4">
        <Skeleton className="h-12 w-full" />
        <Skeleton className="h-64 w-full" />
      </div>
    );
  }

  const rows = employersQuery.data ?? [];

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h1 className="text-xl font-bold tracking-tight text-foreground sm:text-2xl">
            Duyệt KYC Doanh nghiệp / Nhà tuyển dụng
          </h1>
          <p className="mt-1 text-sm text-text-secondary">
            Xác thực Mã số thuế (MST) & địa chỉ nhà máy/văn phòng trước khi mở quyền tìm ứng viên
            theo khu vực (chống lừa đảo tuyển dụng).
          </p>
        </div>
        <Button type="button" size="sm" variant="outline" onClick={() => employersQuery.refetch()}>
          <RefreshCw className="mr-1.5 h-3.5 w-3.5" />
          Làm mới
        </Button>
      </div>

      {rows.length === 0 ? (
        <Card>
          <CardContent className="p-8 text-center text-sm text-text-secondary">
            Chưa có doanh nghiệp nào đăng ký KYC.
          </CardContent>
        </Card>
      ) : (
        <div className="space-y-3">
          {rows.map((emp) => (
            <Card key={emp.id}>
              <CardContent className="flex flex-col gap-3 p-4 sm:flex-row sm:items-center sm:justify-between">
                <div className="space-y-1 text-xs">
                  <div className="flex flex-wrap items-center gap-2">
                    <Building2 className="h-4 w-4 text-primary" />
                    <span className="text-sm font-bold text-foreground">{emp.company_name}</span>
                    <Badge variant="outline" className="font-mono text-[10px]">
                      MST: {emp.tax_code}
                    </Badge>
                    <Badge
                      variant={
                        emp.kyc_status === "verified"
                          ? "success"
                          : emp.kyc_status === "pending"
                            ? "warning"
                            : "error"
                      }
                    >
                      {emp.kyc_status}
                    </Badge>
                  </div>
                  <p className="text-text-secondary">
                    Địa chỉ: {emp.street_address ? `${emp.street_address}, ` : ""}
                    {emp.location_summary || "Chưa cập nhật"}
                  </p>
                  <p className="text-text-secondary">
                    HR: {emp.contact_person} · {emp.contact_phone} · {emp.contact_email}
                  </p>
                </div>

                <div className="flex flex-wrap gap-2">
                  {emp.kyc_status !== "verified" ? (
                    <Button
                      type="button"
                      size="sm"
                      onClick={() =>
                        kycMutation.mutate({
                          id: emp.id,
                          decision: "verified",
                          notes: "Đã xác minh MST & địa chỉ cơ sở sản xuất hợp lệ",
                        })
                      }
                      disabled={kycMutation.isPending}
                    >
                      <ShieldCheck className="mr-1.5 h-3.5 w-3.5" />
                      Duyệt KYC
                    </Button>
                  ) : (
                    <Button
                      type="button"
                      size="sm"
                      variant="outline"
                      className="text-warning"
                      onClick={() =>
                        kycMutation.mutate({
                          id: emp.id,
                          decision: "suspended",
                          notes: "Tạm khóa kiểm tra lại hồ sơ doanh nghiệp",
                        })
                      }
                      disabled={kycMutation.isPending}
                    >
                      <ShieldAlert className="mr-1.5 h-3.5 w-3.5" />
                      Tạm khóa
                    </Button>
                  )}
                  {emp.kyc_status === "pending" ? (
                    <Button
                      type="button"
                      size="sm"
                      variant="ghost"
                      className="text-error"
                      onClick={() =>
                        kycMutation.mutate({
                          id: emp.id,
                          decision: "rejected",
                          notes: "Từ chối do thông tin MST/địa chỉ chưa khớp hồ sơ pháp lý",
                        })
                      }
                      disabled={kycMutation.isPending}
                    >
                      <XCircle className="mr-1.5 h-3.5 w-3.5" />
                      Từ chối
                    </Button>
                  ) : null}
                  {emp.kyc_status === "verified" ? (
                    <span className="inline-flex items-center gap-1 text-xs font-medium text-success">
                      <CheckCircle2 className="h-3.5 w-3.5" />
                      Đang hoạt động
                    </span>
                  ) : null}
                </div>
              </CardContent>
            </Card>
          ))}
        </div>
      )}

      {/* B2B Orders Reconciliation */}
      <Card>
        <CardHeader className="pb-3">
          <CardTitle className="flex items-center gap-2 text-base">
            <CreditCard className="h-4 w-4 text-primary" />
            Đơn hàng Gói Tuyển dụng B2B ({(ordersQuery.data ?? []).length})
          </CardTitle>
        </CardHeader>
        <CardContent>
          {(ordersQuery.data ?? []).length === 0 ? (
            <p className="py-4 text-center text-xs text-text-secondary">
              Chưa có đơn hàng B2B nào.
            </p>
          ) : (
            <div className="space-y-2.5">
              {(ordersQuery.data ?? []).map((o) => (
                <div
                  key={o.id}
                  className="flex flex-col gap-2 rounded-lg border border-border bg-surface p-3 text-xs sm:flex-row sm:items-center sm:justify-between"
                >
                  <div>
                    <p className="font-bold text-foreground">
                      {o.company_name} (MST {o.tax_code}) ·{" "}
                      <span className="font-mono text-primary">{o.order_code}</span>
                    </p>
                    <p className="text-text-secondary">
                      {o.amount_vnd.toLocaleString("vi-VN")} VNĐ · {o.job_post_credits} tin +{" "}
                      {o.candidate_credits} lượt mời ({o.duration_days} ngày) · Ref: {o.payment_ref}
                    </p>
                  </div>
                  <div className="flex items-center gap-2">
                    <Badge variant={o.status === "paid" ? "success" : "warning"}>
                      {o.status === "paid" ? "Đã kích hoạt" : "Chờ đối soát"}
                    </Badge>
                    {o.status === "pending" ? (
                      <Button
                        type="button"
                        size="sm"
                        disabled={confirmOrderMutation.isPending}
                        onClick={() => confirmOrderMutation.mutate(o.id)}
                      >
                        Xác nhận & Cấp Credit
                      </Button>
                    ) : null}
                  </div>
                </div>
              ))}
            </div>
          )}
        </CardContent>
      </Card>
    </div>
  );
}
