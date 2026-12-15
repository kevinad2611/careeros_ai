"use client";

import { DollarSign, Download, Info, RefreshCw } from "lucide-react";
import { useState } from "react";
import { toast } from "sonner";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Skeleton } from "@/components/ui/skeleton";
import { getAccessToken } from "@/features/auth/session";
import { useI18n } from "@/lib/i18n";
import { useAdminPermissionsQuery, useAdminRevenueQuery } from "../hooks";

const API_BASE_URL =
  process.env.NEXT_PUBLIC_API_BASE_URL ?? "http://localhost:8000/api/v1";

function currentMonthHcmIso(): string {
  const hcmNow = new Date(Date.now() + 7 * 60 * 60 * 1000);
  return `${hcmNow.getUTCFullYear()}-${String(hcmNow.getUTCMonth() + 1).padStart(2, "0")}`;
}

export function AdminRevenueView() {
  const { locale } = useI18n();
  const isVi = locale === "vi";
  const [month, setMonth] = useState<string>(currentMonthHcmIso());
  const [exporting, setExporting] = useState(false);

  const permsQuery = useAdminPermissionsQuery();
  const canRead = Boolean(permsQuery.data?.permissions.includes("payments:read"));
  const revenueQuery = useAdminRevenueQuery(canRead, month);

  const fmtVnd = (n: number) =>
    `${n.toLocaleString(isVi ? "vi-VN" : "en-US")} VNĐ`;

  const handleExportCsv = async () => {
    setExporting(true);
    try {
      const token = getAccessToken();
      const res = await fetch(
        `${API_BASE_URL}/admin/revenue/export?billing_month=${encodeURIComponent(month)}`,
        {
          headers: token ? { Authorization: `Bearer ${token}` } : {},
        }
      );
      if (!res.ok) {
        throw new Error(`HTTP ${res.status}`);
      }
      const blob = await res.blob();
      const url = URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      a.download = `careeros-finance-ledger-${month}.csv`;
      a.click();
      URL.revokeObjectURL(url);
      toast.success(
        isVi
          ? `Đã xuất sổ cái tài chính tháng ${month} (Asia/Ho_Chi_Minh).`
          : `Exported finance ledger CSV for ${month} (Asia/Ho_Chi_Minh).`
      );
    } catch {
      toast.error(
        isVi
          ? "Không thể xuất file CSV tài chính lúc này."
          : "Failed to export finance ledger CSV."
      );
    } finally {
      setExporting(false);
    }
  };

  if (!canRead) {
    return (
      <Card>
        <CardContent className="p-6 text-sm text-text-secondary">
          {isVi
            ? "Tài khoản của bạn chưa có quyền payments:read để xem Phân tích Doanh thu."
            : "Your account does not have payments:read permission."}
        </CardContent>
      </Card>
    );
  }

  const data = revenueQuery.data;

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h1 className="flex items-center gap-2 text-2xl font-bold text-foreground">
            <DollarSign className="h-6 w-6 text-primary" />
            {isVi ? "Phân tích Doanh thu & Sổ cái Tài chính" : "Revenue Analytics & Finance Ledger"}
          </h1>
          <p className="text-sm text-text-secondary">
            {isVi
              ? "Tách bạch Thực thu (Cash Collected), Doanh thu ghi nhận (Recognized), MRR định kỳ và Hoàn tiền. Múi giờ hiển thị: Asia/Ho_Chi_Minh."
              : "Separates Cash Collected, Recognized Revenue, recurring MRR, and Refunds. Display timezone: Asia/Ho_Chi_Minh."}
          </p>
        </div>
        <div className="flex flex-wrap items-center gap-2">
          <Badge variant="outline" className="font-mono text-xs">
            Asia/Ho_Chi_Minh (UTC+7)
          </Badge>
          <Input
            type="month"
            aria-label={isVi ? "Chọn tháng báo cáo" : "Select reporting month"}
            value={month}
            onChange={(e) => setMonth(e.target.value)}
            className="w-40"
          />
          <Button
            size="sm"
            variant="outline"
            onClick={() => void revenueQuery.refetch()}
            disabled={revenueQuery.isFetching}
          >
            <RefreshCw className="mr-1.5 h-3.5 w-3.5" />
            {isVi ? "Làm mới" : "Refresh"}
          </Button>
          <Button
            size="sm"
            onClick={() => void handleExportCsv()}
            disabled={exporting}
          >
            <Download className="mr-1.5 h-3.5 w-3.5" />
            {isVi ? "Xuất Finance CSV" : "Export Finance CSV"}
          </Button>
        </div>
      </div>

      {/* Accounting discipline notice */}
      <div className="flex items-start gap-2 rounded-lg border border-primary/20 bg-primary/5 px-4 py-3 text-xs text-text-secondary">
        <Info className="mt-0.5 h-4 w-4 shrink-0 text-primary" />
        <span>
          {isVi
            ? "Nguyên tắc kế toán: Không tính đơn Pending hoặc giao dịch Hoàn tiền vào Thực thu; Gói Săn việc Ngắn hạn 14 ngày (49.000 VNĐ) chỉ tính vào Thực thu / Doanh thu ghi nhận, KHÔNG tính vào MRR định kỳ."
            : "Accounting policy: Pending and Refunded orders are excluded from net collected revenue; 14-day one-off Job Hunt Pass (49,000 VND) is excluded from recurring MRR."}
        </span>
      </div>

      {revenueQuery.isLoading ? (
        <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
          <Skeleton className="h-28" />
          <Skeleton className="h-28" />
          <Skeleton className="h-28" />
          <Skeleton className="h-28" />
        </div>
      ) : data ? (
        <>
          <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
            <Card>
              <CardHeader className="pb-2">
                <CardTitle className="text-xs font-medium text-text-secondary">
                  {isVi ? "Thực thu (Cash Collected)" : "Cash Collected"}
                </CardTitle>
              </CardHeader>
              <CardContent>
                <div className="text-2xl font-bold text-foreground">
                  {fmtVnd(data.cash_collected_vnd)}
                </div>
                <p className="mt-1 text-xs text-text-secondary">
                  {isVi
                    ? `${data.paid_orders_count} đơn đã thanh toán · Chờ duyệt: ${fmtVnd(data.pending_amount_vnd)}`
                    : `${data.paid_orders_count} paid orders · Pending: ${fmtVnd(data.pending_amount_vnd)}`}
                </p>
              </CardContent>
            </Card>

            <Card>
              <CardHeader className="pb-2">
                <CardTitle className="text-xs font-medium text-text-secondary">
                  {isVi ? "Doanh thu ghi nhận (Recognized)" : "Recognized Revenue"}
                </CardTitle>
              </CardHeader>
              <CardContent>
                <div className="text-2xl font-bold text-foreground">
                  {fmtVnd(data.recognized_revenue_vnd)}
                </div>
                <p className="mt-1 text-xs text-text-secondary">
                  {isVi
                    ? "Phân bổ theo số ngày hiệu lực trong tháng"
                    : "Prorated by active service days in month"}
                </p>
              </CardContent>
            </Card>

            <Card>
              <CardHeader className="pb-2">
                <CardTitle className="text-xs font-medium text-text-secondary">
                  {isVi ? "MRR định kỳ (Monthly Recurring)" : "Recurring MRR"}
                </CardTitle>
              </CardHeader>
              <CardContent>
                <div className="text-2xl font-bold text-primary">
                  {fmtVnd(data.mrr_vnd)}
                </div>
                <p className="mt-1 text-xs text-text-secondary">
                  {isVi
                    ? `${data.active_recurring_users} gói tháng đang hoạt động (trừ gói 14 ngày)`
                    : `${data.active_recurring_users} active monthly plans (excl. 14d pass)`}
                </p>
              </CardContent>
            </Card>

            <Card>
              <CardHeader className="pb-2">
                <CardTitle className="text-xs font-medium text-text-secondary">
                  {isVi ? "Hoàn tiền & Chuyển đổi" : "Refunds & Conversion"}
                </CardTitle>
              </CardHeader>
              <CardContent>
                <div className="text-2xl font-bold text-error">
                  {fmtVnd(data.refund_amount_vnd)}
                </div>
                <p className="mt-1 text-xs text-text-secondary">
                  {isVi
                    ? `Thành công: ${data.payment_success_rate_pct}% · Chuyển đổi: ${data.paid_conversion_pct}% · Churn: ${data.subscription_churn_pct}%`
                    : `Success: ${data.payment_success_rate_pct}% · Conv: ${data.paid_conversion_pct}% · Churn: ${data.subscription_churn_pct}%`}
                </p>
              </CardContent>
            </Card>
          </div>

          {/* By Plan */}
          <Card>
            <CardHeader>
              <CardTitle className="text-base">
                {isVi ? "Phân bổ Doanh thu theo Gói dịch vụ" : "Revenue Breakdown by Plan"}
              </CardTitle>
            </CardHeader>
            <CardContent className="overflow-x-auto">
              {data.by_plan.length === 0 ? (
                <p className="text-sm text-text-secondary">
                  {isVi ? "Chưa có dữ liệu đơn hàng trong tháng này." : "No orders in this billing month."}
                </p>
              ) : (
                <table className="w-full text-left text-sm">
                  <thead>
                    <tr className="border-b border-border text-xs text-text-secondary">
                      <th className="py-2 pr-4">{isVi ? "Mã gói" : "Plan"}</th>
                      <th className="py-2 pr-4">{isVi ? "Tính vào MRR" : "MRR Eligible"}</th>
                      <th className="py-2 pr-4">{isVi ? "Đơn đã thu" : "Paid Orders"}</th>
                      <th className="py-2 pr-4">{isVi ? "Thực thu" : "Cash Collected"}</th>
                      <th className="py-2 pr-4">{isVi ? "Doanh thu ghi nhận" : "Recognized"}</th>
                      <th className="py-2">{isVi ? "Hoàn tiền" : "Refunded"}</th>
                    </tr>
                  </thead>
                  <tbody>
                    {data.by_plan.map((p) => (
                      <tr key={p.plan_code} className="border-b border-border/60">
                        <td className="py-2.5 pr-4 font-mono text-xs">{p.plan_code}</td>
                        <td className="py-2.5 pr-4">
                          <Badge variant={p.is_recurring_mrr ? "success" : "outline"}>
                            {p.is_recurring_mrr
                              ? isVi
                                ? "Định kỳ (MRR)"
                                : "Recurring"
                              : isVi
                                ? "Một lần (Không MRR)"
                                : "One-off (No MRR)"}
                          </Badge>
                        </td>
                        <td className="py-2.5 pr-4">{p.paid_orders}</td>
                        <td className="py-2.5 pr-4 font-medium">{fmtVnd(p.cash_collected_vnd)}</td>
                        <td className="py-2.5 pr-4">{fmtVnd(p.recognized_revenue_vnd)}</td>
                        <td className="py-2.5 text-error">{fmtVnd(p.refund_amount_vnd)}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              )}
            </CardContent>
          </Card>

          {/* By Gateway */}
          <Card>
            <CardHeader>
              <CardTitle className="text-base">
                {isVi ? "Đối soát theo Cổng thanh toán" : "Reconciliation by Payment Gateway"}
              </CardTitle>
            </CardHeader>
            <CardContent className="overflow-x-auto">
              {data.by_gateway.length === 0 ? (
                <p className="text-sm text-text-secondary">
                  {isVi ? "Chưa có giao dịch theo cổng trong tháng này." : "No gateway transactions in this month."}
                </p>
              ) : (
                <table className="w-full text-left text-sm">
                  <thead>
                    <tr className="border-b border-border text-xs text-text-secondary">
                      <th className="py-2 pr-4">{isVi ? "Cổng thanh toán" : "Gateway"}</th>
                      <th className="py-2 pr-4">{isVi ? "Đã thu" : "Paid"}</th>
                      <th className="py-2 pr-4">{isVi ? "Chờ đối soát" : "Pending"}</th>
                      <th className="py-2 pr-4">{isVi ? "Hết hạn / Lỗi" : "Expired / Failed"}</th>
                      <th className="py-2 pr-4">{isVi ? "Thực thu" : "Cash Collected"}</th>
                      <th className="py-2">{isVi ? "Hoàn tiền" : "Refunded"}</th>
                    </tr>
                  </thead>
                  <tbody>
                    {data.by_gateway.map((g) => (
                      <tr key={g.gateway_code} className="border-b border-border/60">
                        <td className="py-2.5 pr-4 font-mono text-xs">{g.gateway_code}</td>
                        <td className="py-2.5 pr-4">{g.paid_orders}</td>
                        <td className="py-2.5 pr-4">{g.pending_orders}</td>
                        <td className="py-2.5 pr-4">{g.failed_or_expired_orders}</td>
                        <td className="py-2.5 pr-4 font-medium">{fmtVnd(g.cash_collected_vnd)}</td>
                        <td className="py-2.5 text-error">{fmtVnd(g.refund_amount_vnd)}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              )}
            </CardContent>
          </Card>
        </>
      ) : null}
    </div>
  );
}
