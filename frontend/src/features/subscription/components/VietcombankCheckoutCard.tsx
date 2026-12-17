"use client";

import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import {
  AlertTriangle,
  Building2,
  Check,
  CheckCircle2,
  Clock,
  Copy,
  ExternalLink,
  Loader2,
  RefreshCw,
  ShieldCheck,
  Zap,
} from "lucide-react";
import { useEffect, useState } from "react";
import { toast } from "sonner";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { apiRequest } from "@/lib/api-client";
import { useI18n } from "@/lib/i18n";
import type { BillingTier } from "../schemas";

interface GatewayOption {
  gateway_code: string;
  display_name_vi: string;
  display_name_en: string;
  enabled: boolean;
  is_primary: boolean;
  is_automated?: boolean;
  bank_config_ready: boolean;
  cost_tier_vi?: string;
  cost_tier_en?: string;
  settlement_speed_vi?: string;
  settlement_speed_en?: string;
  description_vi: string;
  description_en: string;
}

interface BankTransferInstruction {
  bank_name: string;
  bank_bin: string;
  account_number: string;
  account_name: string;
  branch: string;
  amount_vnd: number;
  payment_reference: string;
  qr_image_url: string | null;
  checkout_url?: string | null;
  payos_order_code?: number | null;
  bank_config_ready: boolean;
  config_warning_vi: string | null;
  config_warning_en: string | null;
}

interface BillingOrder {
  id: string;
  order_code: string;
  plan_code: string;
  amount_vnd: number;
  currency: string;
  gateway_code: string;
  payment_reference: string;
  status: string;
  expires_at: string | null;
  paid_at: string | null;
  created_at: string;
  bank_instruction: BankTransferInstruction | null;
}

interface VietcombankCheckoutCardProps {
  selectedTier: BillingTier;
  selectedTierLabel: string;
  selectedPriceLabel: string;
  checkoutBlocked: boolean;
  isProfessional: boolean;
  upgradeHint?: string | null;
}

export function VietcombankCheckoutCard({
  selectedTier,
  selectedTierLabel,
  selectedPriceLabel,
  checkoutBlocked,
  isProfessional,
  upgradeHint,
}: VietcombankCheckoutCardProps) {
  const { isVi } = useI18n();
  const dateLocale = isVi ? "vi-VN" : "en-US";
  const queryClient = useQueryClient();
  const [activeOrderId, setActiveOrderId] = useState<string | null>(null);
  const [copiedKey, setCopiedKey] = useState<string | null>(null);
  const [selectedGatewayCode, setSelectedGatewayCode] = useState<string | null>(null);

  const gatewaysQuery = useQuery<GatewayOption[]>({
    queryKey: ["billing", "gateways"],
    queryFn: async () => {
      const res = await apiRequest<GatewayOption[]>("/billing/gateways", { method: "GET" });
      return res.data;
    },
  });

  const ordersQuery = useQuery<BillingOrder[]>({
    queryKey: ["billing", "orders"],
    queryFn: async () => {
      const res = await apiRequest<BillingOrder[]>("/billing/orders", { method: "GET" });
      return res.data;
    },
  });

  const createOrderMutation = useMutation({
    mutationFn: async (planCode: BillingTier) => {
      const enabledList = gatewaysQuery.data ?? [];
      const chosen =
        selectedGatewayCode ??
        enabledList.find((g) => g.is_primary)?.gateway_code ??
        enabledList[0]?.gateway_code ??
        "payos";
      const res = await apiRequest<BillingOrder>("/billing/orders", {
        method: "POST",
        body: {
          plan_code: planCode,
          gateway_code: chosen,
        },
      });
      return res.data;
    },
    onSuccess: (order) => {
      setActiveOrderId(order.id);
      queryClient.invalidateQueries({ queryKey: ["billing", "orders"] });
      toast.success(
        isVi
          ? `Đã tạo đơn ${order.order_code}. Quét mã VietQR hoặc mở cổng payOS để kích hoạt tự động.`
          : `Order ${order.order_code} created. Scan VietQR or open payOS to activate automatically.`,
      );
    },
    onError: (err) => toast.error(err instanceof Error ? err.message : "Request failed"),
  });

  const checkStatusMutation = useMutation({
    mutationFn: async (orderId: string) => {
      const res = await apiRequest<BillingOrder>(`/billing/orders/${orderId}`, {
        method: "GET",
      });
      return res.data;
    },
    onSuccess: (order) => {
      queryClient.invalidateQueries({ queryKey: ["billing", "orders"] });
      queryClient.invalidateQueries({ queryKey: ["subscription", "status"] });
      if (order.status === "paid") {
        toast.success(
          isVi
            ? "Thanh toán đã được đối soát thành công! Gói của bạn đã được kích hoạt."
            : "Payment reconciled! Your subscription is now active.",
        );
      } else if (order.status === "expired") {
        toast.warning(
          isVi
            ? "Đơn hàng đã hết hạn. Vui lòng tạo đơn mới nếu bạn chưa chuyển khoản."
            : "This order has expired. Please create a new order if you have not transferred.",
        );
      } else {
        toast.info(
          isVi
            ? "Đơn hàng đang chờ đối soát giao dịch từ Vietcombank."
            : "Order is awaiting Vietcombank transfer reconciliation.",
        );
      }
    },
    onError: (err) => toast.error(err instanceof Error ? err.message : "Request failed"),
  });

  const enabledGateways = gatewaysQuery.data ?? [];
  useEffect(() => {
    if (enabledGateways.length === 0) return;
    if (!selectedGatewayCode || !enabledGateways.some((g) => g.gateway_code === selectedGatewayCode)) {
      const def = enabledGateways.find((g) => g.is_primary) ?? enabledGateways[0];
      if (def) {
        setSelectedGatewayCode(def.gateway_code);
      }
    }
  }, [enabledGateways, selectedGatewayCode]);

  const activeGateway =
    enabledGateways.find((g) => g.gateway_code === selectedGatewayCode) ??
    enabledGateways.find((g) => g.is_primary) ??
    enabledGateways[0] ??
    null;
  const orders = ordersQuery.data ?? [];
  const activeOrder =
    orders.find((o) => o.id === activeOrderId) ??
    orders.find((o) => o.status === "pending") ??
    orders[0] ??
    null;

  function copyValue(key: string, value: string) {
    if (!value || typeof navigator === "undefined") return;
    navigator.clipboard.writeText(value);
    setCopiedKey(key);
    toast.success(isVi ? "Đã sao chép!" : "Copied!");
    setTimeout(() => setCopiedKey(null), 1800);
  }

  function statusBadge(status: string) {
    if (status === "paid") {
      return (
        <Badge variant="success">{isVi ? "Đã đối soát & kích hoạt" : "Paid & Activated"}</Badge>
      );
    }
    if (status === "pending") {
      return <Badge variant="warning">{isVi ? "Đang chờ đối soát" : "Pending Reconciliation"}</Badge>;
    }
    if (status === "expired") {
      return <Badge variant="outline">{isVi ? "Hết hạn" : "Expired"}</Badge>;
    }
    if (status === "refunded") {
      return <Badge variant="outline">{isVi ? "Đã hoàn tiền" : "Refunded"}</Badge>;
    }
    return <Badge variant="error">{status}</Badge>;
  }

  return (
    <Card className="border-primary/30">
      <CardHeader className="pb-3">
        <div className="flex flex-wrap items-center justify-between gap-2">
          <CardTitle className="flex items-center gap-2 text-base">
            <Building2 className="h-4 w-4 text-primary" />
            {isVi ? "Phương thức Thanh toán" : "Payment Method"}
          </CardTitle>
          <Badge variant="ai" className="font-mono">
            {selectedTierLabel} · {selectedPriceLabel}
          </Badge>
        </div>
        {upgradeHint ? <p className="text-xs text-text-secondary">{upgradeHint}</p> : null}
      </CardHeader>

      <CardContent className="space-y-4">
        {enabledGateways.length === 0 && !gatewaysQuery.isLoading ? (
          <div className="rounded-xl border border-warning/30 bg-warning/10 p-4 text-xs text-warning">
            <p className="font-semibold">
              {isVi
                ? "Hệ thống thanh toán đang tạm bảo trì"
                : "Payment methods are currently paused"}
            </p>
            <p className="mt-1">
              {isVi
                ? "Quản trị viên chưa bật cổng thanh toán nào trong Control Panel. Vui lòng thử lại sau."
                : "No payment gateway is currently enabled in the Control Panel. Please try again later."}
            </p>
          </div>
        ) : (
          <div className="space-y-2.5" role="radiogroup" aria-label={isVi ? "Chọn cổng thanh toán" : "Select payment gateway"}>
            <div className="grid gap-2.5 sm:grid-cols-2">
              {enabledGateways.map((gw) => {
                const selected = activeGateway?.gateway_code === gw.gateway_code;
                return (
                  <button
                    key={gw.gateway_code}
                    type="button"
                    role="radio"
                    aria-checked={selected}
                    onClick={() => setSelectedGatewayCode(gw.gateway_code)}
                    className={`rounded-xl border p-3 text-left transition-colors ${
                      selected
                        ? "border-primary bg-primary-soft/60 shadow-sm"
                        : "border-border bg-surface hover:bg-surface-muted/60"
                    }`}
                  >
                    <div className="flex flex-wrap items-center justify-between gap-1.5">
                      <span className="text-xs font-semibold text-foreground">
                        {isVi ? gw.display_name_vi : gw.display_name_en}
                      </span>
                      {gw.is_automated ? (
                        <Badge variant="success" className="text-[10px]">
                          <Zap className="mr-0.5 h-2.5 w-2.5" />
                          {isVi ? "Tự động" : "Instant"}
                        </Badge>
                      ) : (
                        <Badge variant="outline" className="text-[10px]">
                          {isVi ? "Thủ công" : "Manual"}
                        </Badge>
                      )}
                    </div>
                    <p className="mt-1 line-clamp-2 text-[11px] text-text-secondary">
                      {isVi ? gw.description_vi : gw.description_en}
                    </p>
                  </button>
                );
              })}
            </div>
          </div>
        )}

        {activeGateway ? (
          <div className="rounded-xl border border-primary/25 bg-primary-soft/40 p-3.5 text-xs text-foreground">
            <div className="flex items-start gap-2">
              <ShieldCheck className="mt-0.5 h-4 w-4 shrink-0 text-primary" />
              <div className="space-y-1">
                <p className="font-semibold">
                  {isVi ? activeGateway.display_name_vi : activeGateway.display_name_en}
                </p>
                <p className="text-text-secondary">
                  {isVi ? activeGateway.description_vi : activeGateway.description_en}
                </p>
                {activeOrder?.bank_instruction?.checkout_url ? (
                  <div className="pt-2">
                    <Button size="sm" asChild>
                      <a
                        href={activeOrder.bank_instruction.checkout_url}
                        target="_blank"
                        rel="noopener noreferrer"
                      >
                        <ExternalLink className="mr-1.5 h-3.5 w-3.5" />
                        {isVi ? "Mở trang thanh toán payOS VietQR" : "Open payOS VietQR Checkout"}
                      </a>
                    </Button>
                  </div>
                ) : null}
              </div>
            </div>
          </div>
        ) : null}

        <Button
          type="button"
          size="lg"
          className="w-full"
          disabled={checkoutBlocked || createOrderMutation.isPending || !activeGateway}
          onClick={() => createOrderMutation.mutate(selectedTier)}
        >
          {createOrderMutation.isPending ? (
            <>
              <Loader2 className="mr-2 h-4 w-4 animate-spin" />
              {isVi ? "Đang tạo đơn thanh toán..." : "Creating payment order..."}
            </>
          ) : isProfessional ? (
            isVi
              ? "Tài khoản đang ở gói Professional (cao nhất)"
              : "You are on Professional (highest tier)"
          ) : checkoutBlocked ? (
            isVi ? "Vui lòng chọn gói cao hơn để nâng cấp" : "Please select a higher tier to upgrade"
          ) : !activeGateway ? (
            isVi ? "Chưa có cổng thanh toán khả dụng" : "No payment gateway available"
          ) : isVi ? (
            `Thanh toán ${selectedPriceLabel} qua ${activeGateway.display_name_vi}`
          ) : (
            `Pay ${selectedPriceLabel} via ${activeGateway.display_name_en}`
          )}
        </Button>

        {activeOrder && activeOrder.bank_instruction ? (
          <div className="space-y-3 rounded-xl border border-border bg-surface p-4">
            <div className="flex flex-wrap items-center justify-between gap-2 border-b border-border pb-3">
              <div>
                <p className="text-xs text-text-secondary">
                  {isVi ? "Mã đơn hàng" : "Order Code"}
                </p>
                <p className="font-mono text-sm font-bold text-foreground">
                  {activeOrder.order_code}
                </p>
              </div>
              <div className="flex items-center gap-2">
                {statusBadge(activeOrder.status)}
                <Button
                  type="button"
                  size="sm"
                  variant="outline"
                  disabled={checkStatusMutation.isPending}
                  onClick={() => checkStatusMutation.mutate(activeOrder.id)}
                >
                  <RefreshCw
                    className={`mr-1.5 h-3.5 w-3.5 ${
                      checkStatusMutation.isPending ? "animate-spin" : ""
                    }`}
                  />
                  {isVi ? "Kiểm tra trạng thái" : "Check Status"}
                </Button>
              </div>
            </div>

            {!activeOrder.bank_instruction.bank_config_ready ? (
              <div className="flex items-start gap-2 rounded-lg border border-warning/40 bg-warning/10 p-3 text-xs text-foreground">
                <AlertTriangle className="mt-0.5 h-4 w-4 shrink-0 text-warning" />
                <span>
                  {isVi
                    ? activeOrder.bank_instruction.config_warning_vi
                    : activeOrder.bank_instruction.config_warning_en}
                </span>
              </div>
            ) : null}

            <div className="grid gap-4 md:grid-cols-[1fr_200px]">
              <div className="space-y-2 text-xs">
                <div className="flex items-center justify-between rounded-lg border border-border px-3 py-2">
                  <span className="text-text-secondary">{isVi ? "Ngân hàng" : "Bank"}</span>
                  <span className="font-semibold text-foreground">
                    {activeOrder.bank_instruction.bank_name}
                  </span>
                </div>

                {activeOrder.bank_instruction.account_number ? (
                  <div className="flex items-center justify-between rounded-lg border border-border px-3 py-2">
                    <span className="text-text-secondary">
                      {isVi ? "Số tài khoản" : "Account Number"}
                    </span>
                    <div className="flex items-center gap-2">
                      <span className="font-mono font-semibold text-foreground">
                        {activeOrder.bank_instruction.account_number}
                      </span>
                      <button
                        type="button"
                        onClick={() =>
                          copyValue("acct", activeOrder.bank_instruction?.account_number ?? "")
                        }
                        className="text-primary hover:underline"
                        aria-label="Copy account number"
                      >
                        {copiedKey === "acct" ? (
                          <Check className="h-3.5 w-3.5" />
                        ) : (
                          <Copy className="h-3.5 w-3.5" />
                        )}
                      </button>
                    </div>
                  </div>
                ) : null}

                {activeOrder.bank_instruction.account_name ? (
                  <div className="flex items-center justify-between rounded-lg border border-border px-3 py-2">
                    <span className="text-text-secondary">
                      {isVi ? "Người thụ hưởng" : "Beneficiary"}
                    </span>
                    <span className="font-semibold text-foreground">
                      {activeOrder.bank_instruction.account_name}
                    </span>
                  </div>
                ) : null}

                <div className="flex items-center justify-between rounded-lg border border-border px-3 py-2">
                  <span className="text-text-secondary">
                    {isVi ? "Số tiền chính xác" : "Exact Amount"}
                  </span>
                  <div className="flex items-center gap-2">
                    <span className="font-mono font-bold text-primary">
                      {activeOrder.amount_vnd.toLocaleString(dateLocale)} VNĐ
                    </span>
                    <button
                      type="button"
                      onClick={() => copyValue("amt", String(activeOrder.amount_vnd))}
                      className="text-primary hover:underline"
                      aria-label="Copy amount"
                    >
                      {copiedKey === "amt" ? (
                        <Check className="h-3.5 w-3.5" />
                      ) : (
                        <Copy className="h-3.5 w-3.5" />
                      )}
                    </button>
                  </div>
                </div>

                <div className="flex items-center justify-between rounded-lg border border-primary/30 bg-primary-soft/40 px-3 py-2">
                  <span className="font-medium text-foreground">
                    {isVi ? "Nội dung chuyển khoản" : "Transfer Reference"}
                  </span>
                  <div className="flex items-center gap-2">
                    <span className="font-mono text-sm font-bold text-primary">
                      {activeOrder.payment_reference}
                    </span>
                    <button
                      type="button"
                      onClick={() => copyValue("ref", activeOrder.payment_reference)}
                      className="text-primary hover:underline"
                      aria-label="Copy payment reference"
                    >
                      {copiedKey === "ref" ? (
                        <Check className="h-3.5 w-3.5" />
                      ) : (
                        <Copy className="h-3.5 w-3.5" />
                      )}
                    </button>
                  </div>
                </div>

                {activeOrder.expires_at ? (
                  <p className="flex items-center gap-1.5 pt-1 text-[11px] text-text-secondary">
                    <Clock className="h-3.5 w-3.5" />
                    {isVi ? "Hiệu lực đến:" : "Valid until:"}{" "}
                    {new Date(activeOrder.expires_at).toLocaleString(dateLocale)}
                  </p>
                ) : null}
              </div>

              {activeOrder.bank_instruction.qr_image_url ? (
                <div className="flex flex-col items-center justify-center rounded-lg border border-border bg-white p-2">
                  {/* eslint-disable-next-line @next/next/no-img-element */}
                  <img
                    src={activeOrder.bank_instruction.qr_image_url}
                    alt="VietQR Vietcombank"
                    className="h-44 w-44 object-contain"
                  />
                  <span className="mt-1 text-[10px] font-medium text-slate-600">
                    VietQR · Vietcombank
                  </span>
                </div>
              ) : (
                <div className="flex flex-col items-center justify-center rounded-lg border border-dashed border-border p-3 text-center text-[11px] text-text-secondary">
                  <CheckCircle2 className="mb-1 h-5 w-5 text-primary/60" />
                  {isVi
                    ? "Mã QR tự động xuất hiện khi cấu hình VCB_* hoàn tất"
                    : "VietQR renders automatically once VCB_* secrets are set"}
                </div>
              )}
            </div>
          </div>
        ) : null}
      </CardContent>
    </Card>
  );
}
