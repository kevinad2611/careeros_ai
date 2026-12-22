"use client";

import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { CheckCircle2, Coins, CreditCard, Loader2, Receipt } from "lucide-react";
import { useState } from "react";
import { toast } from "sonner";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Skeleton } from "@/components/ui/skeleton";
import { apiRequest } from "@/lib/api-client";

interface B2BPlanItem {
  code: string;
  name_vi: string;
  description_vi: string;
  billing_model: string;
  price_vnd: number;
  duration_days: number;
  job_post_credits: number;
  candidate_search_credits: number;
}

interface B2BOrderItem {
  id: string;
  order_code: string;
  plan_code: string;
  billing_model: string;
  amount_vnd: number;
  job_post_credits: number;
  candidate_credits: number;
  duration_days: number;
  payment_ref: string;
  status: string;
  created_at: string;
}

interface B2BBillingOverview {
  wallet: {
    job_post_credits: number;
    candidate_credits: number;
    active_plan_code: string | null;
    active_until: string | null;
    is_expired: boolean;
  };
  plans: B2BPlanItem[];
  orders: B2BOrderItem[];
}

const MODEL_LABELS: Record<string, string> = {
  per_post: "Theo tin đăng",
  per_candidate_pack: "Theo số ứng viên",
  daily: "Theo ngày",
  weekly: "Theo tuần",
  monthly: "Theo tháng",
  quarterly: "Theo quý",
  yearly: "Theo năm",
};

function fmtVnd(v: number): string {
  return `${v.toLocaleString("vi-VN")} VNĐ`;
}

export function EmployerBillingPanel() {
  const queryClient = useQueryClient();
  const [filterGroup, setFilterGroup] = useState<"all" | "usage" | "short" | "long">("all");

  const billingQuery = useQuery({
    queryKey: ["employer", "billing", "overview"],
    queryFn: async () => {
      const res = await apiRequest<B2BBillingOverview>("/employer/billing/overview");
      return res.data;
    },
  });

  const createOrderMutation = useMutation({
    mutationFn: async (planCode: string) => {
      const res = await apiRequest<B2BOrderItem>("/employer/billing/orders", {
        method: "POST",
        body: { plan_code: planCode },
      });
      return res.data;
    },
    onSuccess: (order) => {
      queryClient.invalidateQueries({ queryKey: ["employer", "billing", "overview"] });
      toast.success(
        `Đã tạo đơn B2B ${order.order_code} (${fmtVnd(order.amount_vnd)}). Mã chuyển khoản: ${order.payment_ref}.`,
      );
    },
    onError: (err: Error) => toast.error(err.message),
  });

  if (billingQuery.isLoading || !billingQuery.data) {
    return <Skeleton className="h-72 w-full" />;
  }

  const { wallet, plans, orders } = billingQuery.data;

  const filteredPlans = plans.filter((p) => {
    if (filterGroup === "all") return true;
    if (filterGroup === "usage") {
      return p.billing_model === "per_post" || p.billing_model === "per_candidate_pack";
    }
    if (filterGroup === "short") {
      return p.billing_model === "daily" || p.billing_model === "weekly";
    }
    return (
      p.billing_model === "monthly" ||
      p.billing_model === "quarterly" ||
      p.billing_model === "yearly"
    );
  });

  return (
    <div className="space-y-6">
      {/* Current Wallet */}
      <Card className="border-primary/30 bg-primary/[0.03]">
        <CardContent className="grid gap-4 p-4 sm:grid-cols-3">
          <div>
            <p className="text-xs text-text-secondary">Số dư lượt đăng tin B2B</p>
            <p className="mt-1 text-2xl font-bold text-foreground">
              {wallet.job_post_credits} tin
            </p>
          </div>
          <div>
            <p className="text-xs text-text-secondary">Số dư lượt lọc / mời ứng viên</p>
            <p className="mt-1 text-2xl font-bold text-primary">
              {wallet.candidate_credits} lượt
            </p>
          </div>
          <div>
            <p className="text-xs text-text-secondary">Thời hạn sử dụng gói</p>
            <p className="mt-1 text-sm font-bold text-foreground">
              {wallet.active_until
                ? new Date(wallet.active_until).toLocaleDateString("vi-VN")
                : "Chưa có gói hiệu lực"}
            </p>
            <p className="text-[11px] text-text-muted">
              Mỗi lần đăng tin trừ 1 tin · Mỗi lời mời phỏng vấn trừ 1 lượt
            </p>
          </div>
        </CardContent>
      </Card>

      {/* Filter pills */}
      <div className="flex flex-wrap items-center justify-between gap-2">
        <h2 className="flex items-center gap-2 text-base font-bold text-foreground">
          <Coins className="h-4 w-4 text-primary" />
          Bảng giá Dịch vụ Tuyển dụng B2B (7 gói linh hoạt)
        </h2>
        <div className="flex flex-wrap gap-1.5">
          {[
            { id: "all", label: "Tất cả (7)" },
            { id: "usage", label: "Theo tin / Số ứng viên" },
            { id: "short", label: "Theo Ngày / Tuần" },
            { id: "long", label: "Theo Tháng / Quý / Năm" },
          ].map((f) => (
            <Button
              key={f.id}
              type="button"
              size="sm"
              variant={filterGroup === f.id ? "default" : "outline"}
              onClick={() => setFilterGroup(f.id as "all" | "usage" | "short" | "long")}
            >
              {f.label}
            </Button>
          ))}
        </div>
      </div>

      {/* Plans Grid */}
      <div className="grid gap-4 md:grid-cols-2 xl:grid-cols-3">
        {filteredPlans.map((plan) => (
          <Card key={plan.code} className="flex flex-col justify-between">
            <CardHeader className="pb-2">
              <div className="flex items-center justify-between gap-2">
                <Badge variant="ai" className="text-[10px]">
                  {MODEL_LABELS[plan.billing_model] ?? plan.billing_model}
                </Badge>
                <span className="text-xs text-text-muted">{plan.duration_days} ngày</span>
              </div>
              <CardTitle className="mt-2 text-base">{plan.name_vi}</CardTitle>
            </CardHeader>
            <CardContent className="flex flex-1 flex-col justify-between space-y-4">
              <div className="space-y-2">
                <p className="text-2xl font-bold text-primary">{fmtVnd(plan.price_vnd)}</p>
                <p className="text-xs text-text-secondary">{plan.description_vi}</p>
                <ul className="space-y-1 pt-1 text-xs text-foreground">
                  <li className="flex items-center gap-1.5">
                    <CheckCircle2 className="h-3.5 w-3.5 text-success" />
                    <strong>{plan.job_post_credits}</strong> tin tuyển dụng chuẩn BLLĐ 2019
                  </li>
                  <li className="flex items-center gap-1.5">
                    <CheckCircle2 className="h-3.5 w-3.5 text-success" />
                    <strong>{plan.candidate_search_credits}</strong> lượt lọc & mời ứng viên khớp tin
                  </li>
                </ul>
              </div>
              <Button
                type="button"
                className="w-full"
                disabled={createOrderMutation.isPending}
                onClick={() => createOrderMutation.mutate(plan.code)}
              >
                {createOrderMutation.isPending ? (
                  <Loader2 className="mr-1.5 h-4 w-4 animate-spin" />
                ) : (
                  <CreditCard className="mr-1.5 h-4 w-4" />
                )}
                Mua gói này
              </Button>
            </CardContent>
          </Card>
        ))}
      </div>

      {/* B2B Order History */}
      <Card>
        <CardHeader className="pb-3">
          <CardTitle className="flex items-center gap-2 text-base">
            <Receipt className="h-4 w-4 text-primary" />
            Lịch sử Đơn hàng Gói Tuyển dụng B2B ({orders.length})
          </CardTitle>
        </CardHeader>
        <CardContent>
          {orders.length === 0 ? (
            <p className="py-4 text-center text-xs text-text-secondary">
              Chưa có đơn hàng B2B nào.
            </p>
          ) : (
            <div className="space-y-2">
              {orders.map((o) => (
                <div
                  key={o.id}
                  className="flex flex-wrap items-center justify-between gap-2 rounded-lg border border-border bg-surface p-3 text-xs"
                >
                  <div>
                    <p className="font-mono font-bold text-foreground">
                      {o.order_code} · Ref: {o.payment_ref}
                    </p>
                    <p className="text-text-secondary">
                      {o.job_post_credits} tin + {o.candidate_credits} lượt mời ({o.duration_days} ngày)
                    </p>
                  </div>
                  <div className="flex items-center gap-2">
                    <span className="font-bold text-foreground">{fmtVnd(o.amount_vnd)}</span>
                    <Badge variant={o.status === "paid" ? "success" : "warning"}>
                      {o.status === "paid" ? "Đã kích hoạt" : "Chờ thanh toán"}
                    </Badge>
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
