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
  Lock,
  QrCode,
  RefreshCw,
  ShieldCheck,
  XCircle,
  Zap,
} from "lucide-react";
import { useEffect, useMemo, useRef, useState } from "react";
import { toast } from "sonner";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { apiRequest } from "@/lib/api-client";
import { useI18n } from "@/lib/i18n";
import type { BillingTier } from "../schemas";

export interface GatewayOption {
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

export interface BankTransferInstruction {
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

export interface BillingOrder {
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
  selectedDurationLabel: string;
  checkoutBlocked: boolean;
  isProfessional: boolean;
  upgradeHint?: string | null;
  onOrderStateChange?: (state: { hasActivePending: boolean; isJustPaid: boolean }) => void;
}

const NAPAS_BIN_TO_BANK: Record<string, string> = {
  "970422": "MB Bank",
  "970436": "Vietcombank",
  "970415": "VietinBank",
  "970418": "BIDV",
  "970407": "Techcombank",
  "970416": "ACB",
  "970423": "TPBank",
  "970432": "VPBank",
  "970403": "Sacombank",
  "970405": "Agribank",
  "970441": "VIB",
  "970448": "OCB",
};

function resolveBankLabel(bankBin?: string | null, fallbackName?: string | null): string {
  const cleanBin = (bankBin ?? "").trim();
  if (cleanBin && NAPAS_BIN_TO_BANK[cleanBin]) {
    return NAPAS_BIN_TO_BANK[cleanBin];
  }
  const cleanName = (fallbackName ?? "").trim();
  return cleanName || "VietQR";
}

function formatCountdown(totalSeconds: number): string {
  const clamped = Math.max(0, totalSeconds);
  const mins = Math.floor(clamped / 60);
  const secs = clamped % 60;
  return `${String(mins).padStart(2, "0")}:${String(secs).padStart(2, "0")}`;
}

export function VietcombankCheckoutCard({
  selectedTier,
  selectedTierLabel,
  selectedPriceLabel,
  selectedDurationLabel,
  checkoutBlocked,
  isProfessional,
  upgradeHint,
  onOrderStateChange,
}: VietcombankCheckoutCardProps) {
  const { isVi } = useI18n();
  const dateLocale = isVi ? "vi-VN" : "en-US";
  const queryClient = useQueryClient();
  const [activeOrderId, setActiveOrderId] = useState<string | null>(null);
  const [copiedKey, setCopiedKey] = useState<string | null>(null);
  const [selectedGatewayCode, setSelectedGatewayCode] = useState<string | null>(null);
  const [nowMs, setNowMs] = useState<number>(() => Date.now());
  const notifiedPaidOrderRef = useRef<string | null>(null);
  const syncedExpiredOrderRef = useRef<string | null>(null);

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

  const enabledGateways = useMemo(() => gatewaysQuery.data ?? [], [gatewaysQuery.data]);
  const orders = useMemo(() => ordersQuery.data ?? [], [ordersQuery.data]);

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

  // STRICT SECURITY RULE:
  // Never surface an expired order or an order belonging to a different plan in Step 3.
  const matchingOrder = useMemo(() => {
    const bySession = activeOrderId
      ? orders.find((o) => o.id === activeOrderId && o.plan_code === selectedTier)
      : null;
    if (bySession && (bySession.status === "pending" || bySession.status === "paid")) {
      return bySession;
    }
    const pendingForTier = orders.find(
      (o) =>
        o.status === "pending" &&
        o.plan_code === selectedTier &&
        (!o.expires_at || new Date(o.expires_at).getTime() > nowMs),
    );
    return pendingForTier ?? null;
  }, [orders, activeOrderId, selectedTier, nowMs]);

  const remainingSeconds = useMemo(() => {
    if (!matchingOrder?.expires_at || matchingOrder.status !== "pending") return null;
    const diff = Math.floor((new Date(matchingOrder.expires_at).getTime() - nowMs) / 1000);
    return Math.max(0, diff);
  }, [matchingOrder, nowMs]);

  const isLocallyExpired =
    matchingOrder?.status === "pending" && remainingSeconds !== null && remainingSeconds <= 0;
  const isOrderPayable = matchingOrder?.status === "pending" && !isLocallyExpired;
  const isOrderJustPaid = matchingOrder?.status === "paid" && matchingOrder.id === activeOrderId;

  // Live 1-second countdown while an order is actively pending
  useEffect(() => {
    if (!isOrderPayable) return;
    const timer = window.setInterval(() => {
      setNowMs(Date.now());
    }, 1000);
    return () => window.clearInterval(timer);
  }, [isOrderPayable]);

  // Automatic 5-second background polling while an unexpired order is awaiting payment
  useEffect(() => {
    if (!isOrderPayable || !matchingOrder) return;
    const poll = window.setInterval(() => {
      queryClient.invalidateQueries({ queryKey: ["billing", "orders"] });
      queryClient.invalidateQueries({ queryKey: ["subscription", "status"] });
    }, 5000);
    return () => window.clearInterval(poll);
  }, [isOrderPayable, matchingOrder, queryClient]);

  // Notify parent stepper state
  useEffect(() => {
    onOrderStateChange?.({
      hasActivePending: Boolean(isOrderPayable),
      isJustPaid: Boolean(isOrderJustPaid),
    });
  }, [isOrderPayable, isOrderJustPaid, onOrderStateChange]);

  // Toast once when polling detects payment confirmation
  useEffect(() => {
    if (isOrderJustPaid && matchingOrder && notifiedPaidOrderRef.current !== matchingOrder.id) {
      notifiedPaidOrderRef.current = matchingOrder.id;
      queryClient.invalidateQueries({ queryKey: ["subscription", "status"] });
      toast.success(
        isVi
          ? `Đơn ${matchingOrder.order_code} đã được xác thực! Gói của bạn đã kích hoạt.`
          : `Order ${matchingOrder.order_code} verified! Your subscription is now active.`,
      );
    }
  }, [isOrderJustPaid, matchingOrder, isVi, queryClient]);

  const createOrderMutation = useMutation({
    mutationFn: async (planCode: BillingTier) => {
      const chosen =
        selectedGatewayCode ??
        enabledGateways.find((g) => g.is_primary)?.gateway_code ??
        enabledGateways[0]?.gateway_code ??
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
      setNowMs(Date.now());
      setActiveOrderId(order.id);
      queryClient.invalidateQueries({ queryKey: ["billing", "orders"] });
      toast.success(
        isVi
          ? `Đã tạo đơn ${order.order_code}. Hoàn tất Bước 3 bằng cách quét mã VietQR hoặc mở cổng payOS.`
          : `Order ${order.order_code} created. Complete Step 3 by scanning VietQR or opening payOS.`,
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
      setNowMs(Date.now());
      queryClient.invalidateQueries({ queryKey: ["billing", "orders"] });
      queryClient.invalidateQueries({ queryKey: ["subscription", "status"] });
      if (order.status === "paid") {
        toast.success(
          isVi
            ? "Thanh toán đã được xác thực thành công! Gói của bạn đã kích hoạt."
            : "Payment verified! Your subscription is now active.",
        );
      } else if (order.status === "expired") {
        toast.warning(
          isVi
            ? "Đơn hàng đã hết hạn. Vui lòng tạo đơn mới để nhận mã VietQR hợp lệ."
            : "This order has expired. Please create a new order to get a fresh VietQR code.",
        );
      } else {
        toast.info(
          isVi
            ? "Đơn hàng đang chờ xác nhận giao dịch từ cổng thanh toán."
            : "Order is awaiting confirmation from the payment gateway.",
        );
      }
    },
    onError: (err) => toast.error(err instanceof Error ? err.message : "Request failed"),
  });

  const cancelOrderMutation = useMutation({
    mutationFn: async (orderId: string) => {
      const res = await apiRequest<BillingOrder>(`/billing/orders/${orderId}/cancel`, {
        method: "POST",
      });
      return res.data;
    },
    onSuccess: (order) => {
      setNowMs(Date.now());
      setActiveOrderId(null);
      queryClient.invalidateQueries({ queryKey: ["billing", "orders"] });
      toast.info(
        isVi
          ? `Đã hủy đơn ${order.order_code} đồng bộ trên CareerOS và cổng thanh toán.`
          : `Order ${order.order_code} cancelled on both CareerOS and payment gateway.`,
      );
    },
    onError: (err) => toast.error(err instanceof Error ? err.message : "Cancel failed"),
  });

  // Immediately trigger server-side expiry + payOS remote cancel the moment countdown hits 00:00
  useEffect(() => {
    if (
      isLocallyExpired &&
      matchingOrder &&
      syncedExpiredOrderRef.current !== matchingOrder.id
    ) {
      syncedExpiredOrderRef.current = matchingOrder.id;
      void apiRequest<BillingOrder>(`/billing/orders/${matchingOrder.id}`, {
        method: "GET",
      })
        .then(() => {
          queryClient.invalidateQueries({ queryKey: ["billing", "orders"] });
        })
        .catch(() => {
          // Best-effort sync; backend sweeper/list will retry safely.
        });
    }
  }, [isLocallyExpired, matchingOrder, queryClient]);

  function copyValue(key: string, value: string) {
    if (!value || typeof navigator === "undefined") return;
    navigator.clipboard.writeText(value);
    setCopiedKey(key);
    toast.success(isVi ? "Đã sao chép!" : "Copied!");
    setTimeout(() => setCopiedKey(null), 1800);
  }

  const bankDisplayName = matchingOrder?.bank_instruction
    ? resolveBankLabel(
        matchingOrder.bank_instruction.bank_bin,
        matchingOrder.bank_instruction.bank_name,
      )
    : "VietQR";

  return (
    <div id="billing-checkout" className="scroll-mt-20 space-y-5">
      {/* STEP 2: ORDER SUMMARY + PAYMENT METHOD + CREATE ORDER */}
      <Card className="border-primary/30">
        <CardHeader className="pb-3">
          <div className="flex flex-wrap items-center justify-between gap-2">
            <div className="flex items-center gap-2">
              <span className="flex h-6 w-6 shrink-0 items-center justify-center rounded-full bg-primary text-xs font-bold text-white">
                2
              </span>
              <CardTitle className="text-base">
                {isVi
                  ? "Bước 2: Xác nhận đơn & Tạo mã thanh toán"
                  : "Step 2: Confirm Order & Payment Method"}
              </CardTitle>
            </div>
            <Badge variant="ai" className="font-mono">
              {selectedTierLabel} · {selectedPriceLabel}
            </Badge>
          </div>
          {upgradeHint ? <p className="text-xs text-text-secondary">{upgradeHint}</p> : null}
        </CardHeader>

        <CardContent className="space-y-4">
          {/* Transparent Order Summary */}
          <div className="rounded-xl border border-border bg-surface-muted/40 p-4">
            <p className="mb-2.5 text-xs font-semibold uppercase tracking-wide text-text-secondary">
              {isVi ? "Tóm tắt đơn hàng" : "Order Summary"}
            </p>
            <div className="space-y-2 text-xs">
              <div className="flex flex-wrap items-center justify-between gap-2">
                <span className="text-text-secondary">{isVi ? "Gói nâng cấp" : "Selected Plan"}</span>
                <span className="font-semibold text-foreground">{selectedTierLabel}</span>
              </div>
              <div className="flex flex-wrap items-center justify-between gap-2">
                <span className="text-text-secondary">{isVi ? "Thời hạn sử dụng" : "Duration"}</span>
                <span className="font-medium text-foreground">
                  {selectedDurationLabel} ·{" "}
                  <span className="text-text-secondary">
                    {isVi ? "Thanh toán 1 lần, không tự gia hạn" : "One-time, no auto-renewal"}
                  </span>
                </span>
              </div>
              <div className="flex flex-wrap items-center justify-between gap-2 border-t border-border pt-2">
                <span className="font-semibold text-foreground">
                  {isVi ? "Tổng thanh toán" : "Total Due"}
                </span>
                <span className="font-mono text-base font-bold text-primary">
                  {selectedPriceLabel}
                </span>
              </div>
            </div>
          </div>

          {/* Deduplicated Gateway Selection */}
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
          ) : enabledGateways.length === 1 && activeGateway ? (
            <div className="rounded-xl border border-primary/30 bg-primary-soft/40 p-3.5 text-xs">
              <div className="flex flex-wrap items-center justify-between gap-2">
                <div className="flex items-center gap-2 font-semibold text-foreground">
                  <Building2 className="h-4 w-4 shrink-0 text-primary" />
                  <span>
                    {isVi ? activeGateway.display_name_vi : activeGateway.display_name_en}
                  </span>
                </div>
                <div className="flex flex-wrap items-center gap-1.5">
                  {activeGateway.is_automated ? (
                    <Badge variant="success" className="text-[10px]">
                      <Zap className="mr-0.5 h-2.5 w-2.5" />
                      {isVi ? "Xác nhận tự động" : "Instant Auto-Verify"}
                    </Badge>
                  ) : (
                    <Badge variant="outline" className="text-[10px]">
                      {isVi ? "Đối soát thủ công" : "Manual Reconciliation"}
                    </Badge>
                  )}
                  {activeGateway.settlement_speed_vi || activeGateway.settlement_speed_en ? (
                    <Badge variant="outline" className="text-[10px]">
                      {isVi ? activeGateway.settlement_speed_vi : activeGateway.settlement_speed_en}
                    </Badge>
                  ) : null}
                </div>
              </div>
              <p className="mt-1.5 text-text-secondary">
                {isVi ? activeGateway.description_vi : activeGateway.description_en}
              </p>
            </div>
          ) : (
            <div
              className="space-y-2"
              role="radiogroup"
              aria-label={isVi ? "Chọn cổng thanh toán" : "Select payment gateway"}
            >
              <p className="text-xs font-medium text-text-secondary">
                {isVi ? "Chọn phương thức thanh toán" : "Choose payment method"}
              </p>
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
                      <p className="mt-1 text-[11px] text-text-secondary">
                        {isVi ? gw.description_vi : gw.description_en}
                      </p>
                    </button>
                  );
                })}
              </div>
            </div>
          )}

          {/* Real Security Guarantee */}
          <div className="flex items-start gap-2 rounded-lg border border-border bg-surface px-3 py-2.5 text-[11px] text-text-secondary">
            <ShieldCheck className="mt-0.5 h-4 w-4 shrink-0 text-success" />
            <span>
              {isVi
                ? "Bảo mật thanh toán: Mã đơn hàng và số tiền được khóa phía máy chủ. Gói chỉ kích hoạt sau khi backend xác thực chữ ký HMAC-SHA256 hợp lệ từ cổng thanh toán."
                : "Payment Security: Order code and amount are server-locked. Subscription activates strictly after backend verifies the signed HMAC-SHA256 webhook."}
            </span>
          </div>

          {/* Primary Create Order CTA — mobile safe wrapping */}
          <Button
            type="button"
            size="lg"
            variant={isOrderPayable ? "outline" : "default"}
            className="h-auto min-h-11 w-full whitespace-normal px-4 py-3 text-center leading-snug"
            disabled={checkoutBlocked || createOrderMutation.isPending || !activeGateway}
            onClick={() => createOrderMutation.mutate(selectedTier)}
          >
            {createOrderMutation.isPending ? (
              <>
                <Loader2 className="mr-2 h-4 w-4 shrink-0 animate-spin" />
                {isVi ? "Đang khởi tạo đơn & mã VietQR..." : "Creating order & VietQR..."}
              </>
            ) : isProfessional ? (
              isVi
                ? "Tài khoản đang ở gói Professional (cao nhất)"
                : "You are on Professional (highest tier)"
            ) : checkoutBlocked ? (
              isVi
                ? "Vui lòng chọn gói cao hơn ở Bước 1 để nâng cấp"
                : "Please select a higher tier in Step 1 to upgrade"
            ) : !activeGateway ? (
              isVi ? "Chưa có cổng thanh toán khả dụng" : "No payment gateway available"
            ) : isOrderPayable ? (
              isVi
                ? `Tạo mã đơn mới cho ${selectedTierLabel} (${selectedPriceLabel})`
                : `Create Fresh Order for ${selectedTierLabel} (${selectedPriceLabel})`
            ) : isVi ? (
              `Tạo đơn & Mã VietQR · ${selectedPriceLabel}`
            ) : (
              `Create Order & VietQR · ${selectedPriceLabel}`
            )}
          </Button>
        </CardContent>
      </Card>

      {/* STEP 3: STRICTLY ACTIVE PAYMENT / VERIFICATION PANEL */}
      {isOrderJustPaid && matchingOrder ? (
        <Card className="border-success/40 bg-success/5">
          <CardContent className="flex flex-col items-start gap-3 p-5 sm:flex-row sm:items-center sm:justify-between">
            <div className="flex items-start gap-3">
              <CheckCircle2 className="mt-0.5 h-6 w-6 shrink-0 text-success" />
              <div className="space-y-1">
                <p className="text-sm font-bold text-foreground">
                  {isVi
                    ? `Bước 3 hoàn tất — Đơn ${matchingOrder.order_code} đã kích hoạt!`
                    : `Step 3 Complete — Order ${matchingOrder.order_code} Activated!`}
                </p>
                <p className="text-xs text-text-secondary">
                  {isVi
                    ? "Thanh toán đã được xác thực thành công. Toàn bộ quyền lợi gói mới đã mở khóa ngay lập tức."
                    : "Payment verified successfully. All features of your new plan are unlocked immediately."}
                </p>
              </div>
            </div>
            <Badge variant="success">{isVi ? "Đã kích hoạt" : "Activated"}</Badge>
          </CardContent>
        </Card>
      ) : isLocallyExpired && matchingOrder ? (
        <Card className="border-warning/40 bg-warning/5">
          <CardContent className="flex flex-col gap-3 p-5 sm:flex-row sm:items-center sm:justify-between">
            <div className="flex items-start gap-2.5 text-xs">
              <Lock className="mt-0.5 h-4 w-4 shrink-0 text-warning" />
              <div className="space-y-1">
                <p className="font-semibold text-foreground">
                  {isVi
                    ? `Đơn ${matchingOrder.order_code} đã hết hiệu lực thanh toán`
                    : `Order ${matchingOrder.order_code} has expired`}
                </p>
                <p className="text-text-secondary">
                  {isVi
                    ? "Mã VietQR và liên kết thanh toán cũ đã tự động khóa để tránh chuyển nhầm. Vui lòng tạo đơn mới ở Bước 2."
                    : "The old VietQR code and payment link have been locked to prevent misdirected transfers. Please create a fresh order in Step 2."}
                </p>
              </div>
            </div>
            <Button
              type="button"
              size="sm"
              disabled={createOrderMutation.isPending}
              onClick={() => createOrderMutation.mutate(selectedTier)}
            >
              {isVi ? "Tạo đơn mới" : "Create New Order"}
            </Button>
          </CardContent>
        </Card>
      ) : isOrderPayable && matchingOrder && matchingOrder.bank_instruction ? (
        <Card className="border-primary/40 shadow-sm">
          <CardHeader className="border-b border-border pb-3">
            <div className="flex flex-wrap items-center justify-between gap-2">
              <div className="flex items-center gap-2">
                <span className="flex h-6 w-6 shrink-0 items-center justify-center rounded-full bg-primary text-xs font-bold text-white">
                  3
                </span>
                <div>
                  <CardTitle className="flex items-center gap-1.5 text-base">
                    <QrCode className="h-4 w-4 text-primary" />
                    {isVi
                      ? "Bước 3: Quét mã VietQR & Chờ kích hoạt tự động"
                      : "Step 3: Scan VietQR & Auto-Activation"}
                  </CardTitle>
                  <p className="font-mono text-xs text-text-secondary">
                    {matchingOrder.order_code} · {selectedTierLabel}
                  </p>
                </div>
              </div>
              <div className="flex flex-wrap items-center gap-2">
                {remainingSeconds !== null ? (
                  <Badge variant="warning" className="gap-1 font-mono">
                    <Clock className="h-3 w-3" />
                    {isVi ? "Còn" : "Expires in"} {formatCountdown(remainingSeconds)}
                  </Badge>
                ) : null}
                <Button
                  type="button"
                  size="sm"
                  variant="outline"
                  disabled={checkStatusMutation.isPending || cancelOrderMutation.isPending}
                  onClick={() => checkStatusMutation.mutate(matchingOrder.id)}
                >
                  <RefreshCw
                    className={`mr-1.5 h-3.5 w-3.5 ${
                      checkStatusMutation.isPending ? "animate-spin" : ""
                    }`}
                  />
                  {isVi ? "Kiểm tra ngay" : "Check Now"}
                </Button>
                <Button
                  type="button"
                  size="sm"
                  variant="ghost"
                  className="text-error hover:bg-error/10 hover:text-error"
                  disabled={cancelOrderMutation.isPending || checkStatusMutation.isPending}
                  onClick={() => cancelOrderMutation.mutate(matchingOrder.id)}
                >
                  <XCircle className="mr-1 h-3.5 w-3.5" />
                  {isVi ? "Hủy đơn" : "Cancel"}
                </Button>
              </div>
            </div>
          </CardHeader>

          <CardContent className="space-y-4 pt-4">
            {/* Live Auto-Polling Indicator */}
            <div className="flex flex-wrap items-center justify-between gap-2 rounded-lg border border-primary/20 bg-primary-soft/30 px-3 py-2 text-xs">
              <span className="flex items-center gap-2 font-medium text-foreground">
                <span className="h-2 w-2 animate-pulse rounded-full bg-primary" />
                {isVi
                  ? "Đang chờ thanh toán — hệ thống tự động kiểm tra trạng thái mỗi 5 giây."
                  : "Awaiting payment — automatically checking status every 5 seconds."}
              </span>
              <span className="text-[11px] text-text-secondary">
                {isVi ? "Không cần gửi ảnh biên lai" : "No receipt screenshot needed"}
              </span>
            </div>

            {!matchingOrder.bank_instruction.bank_config_ready ? (
              <div className="flex items-start gap-2 rounded-lg border border-warning/40 bg-warning/10 p-3 text-xs text-foreground">
                <AlertTriangle className="mt-0.5 h-4 w-4 shrink-0 text-warning" />
                <span>
                  {isVi
                    ? matchingOrder.bank_instruction.config_warning_vi
                    : matchingOrder.bank_instruction.config_warning_en}
                </span>
              </div>
            ) : null}

            <div className="grid gap-4 md:grid-cols-[1fr_220px]">
              {/* Bank Transfer Details */}
              <div className="min-w-0 space-y-2 text-xs">
                <div className="flex flex-wrap items-center justify-between gap-2 rounded-lg border border-border px-3 py-2">
                  <span className="text-text-secondary">{isVi ? "Ngân hàng" : "Bank"}</span>
                  <span className="font-semibold text-foreground">{bankDisplayName}</span>
                </div>

                {matchingOrder.bank_instruction.account_number ? (
                  <div className="flex flex-wrap items-center justify-between gap-2 rounded-lg border border-border px-3 py-2">
                    <span className="text-text-secondary">
                      {isVi ? "Số tài khoản" : "Account Number"}
                    </span>
                    <div className="flex items-center gap-2">
                      <span className="break-all font-mono font-semibold text-foreground">
                        {matchingOrder.bank_instruction.account_number}
                      </span>
                      <button
                        type="button"
                        onClick={() =>
                          copyValue("acct", matchingOrder.bank_instruction?.account_number ?? "")
                        }
                        className="shrink-0 text-primary hover:underline"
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

                {matchingOrder.bank_instruction.account_name ? (
                  <div className="flex flex-wrap items-center justify-between gap-2 rounded-lg border border-border px-3 py-2">
                    <span className="text-text-secondary">
                      {isVi ? "Người thụ hưởng" : "Beneficiary"}
                    </span>
                    <span className="text-right font-semibold text-foreground">
                      {matchingOrder.bank_instruction.account_name}
                    </span>
                  </div>
                ) : null}

                <div className="flex flex-wrap items-center justify-between gap-2 rounded-lg border border-border px-3 py-2">
                  <span className="text-text-secondary">
                    {isVi ? "Số tiền chính xác" : "Exact Amount"}
                  </span>
                  <div className="flex items-center gap-2">
                    <span className="font-mono font-bold text-primary">
                      {matchingOrder.amount_vnd.toLocaleString(dateLocale)} VNĐ
                    </span>
                    <button
                      type="button"
                      onClick={() => copyValue("amt", String(matchingOrder.amount_vnd))}
                      className="shrink-0 text-primary hover:underline"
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

                <div className="flex flex-wrap items-center justify-between gap-2 rounded-lg border border-primary/30 bg-primary-soft/40 px-3 py-2">
                  <span className="font-medium text-foreground">
                    {isVi ? "Nội dung chuyển khoản" : "Transfer Reference"}
                  </span>
                  <div className="flex items-center gap-2">
                    <span className="break-all font-mono text-sm font-bold text-primary">
                      {matchingOrder.payment_reference}
                    </span>
                    <button
                      type="button"
                      onClick={() => copyValue("ref", matchingOrder.payment_reference)}
                      className="shrink-0 text-primary hover:underline"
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

                {matchingOrder.bank_instruction.checkout_url ? (
                  <div className="pt-1.5">
                    <Button
                      size="sm"
                      className="h-auto min-h-9 w-full whitespace-normal py-2 text-center"
                      asChild
                    >
                      <a
                        href={matchingOrder.bank_instruction.checkout_url}
                        target="_blank"
                        rel="noopener noreferrer"
                      >
                        <ExternalLink className="mr-1.5 h-3.5 w-3.5 shrink-0" />
                        {isVi ? "Mở cổng thanh toán payOS VietQR" : "Open payOS VietQR Portal"}
                      </a>
                    </Button>
                  </div>
                ) : null}

                {matchingOrder.expires_at ? (
                  <p className="flex items-center gap-1.5 pt-1 text-[11px] text-text-secondary">
                    <Clock className="h-3.5 w-3.5 shrink-0" />
                    {isVi ? "Hiệu lực đến:" : "Valid until:"}{" "}
                    {new Date(matchingOrder.expires_at).toLocaleString(dateLocale)}
                  </p>
                ) : null}
              </div>

              {/* Dynamic VietQR Column */}
              {matchingOrder.bank_instruction.qr_image_url ? (
                <div className="flex flex-col items-center justify-center rounded-xl border border-border bg-white p-3">
                  {/* eslint-disable-next-line @next/next/no-img-element */}
                  <img
                    src={matchingOrder.bank_instruction.qr_image_url}
                    alt={`VietQR ${bankDisplayName}`}
                    className="h-44 w-44 object-contain"
                  />
                  <span className="mt-1.5 text-center text-[11px] font-semibold text-slate-700">
                    VietQR · {bankDisplayName}
                  </span>
                  <span className="text-center font-mono text-[10px] text-slate-500">
                    {matchingOrder.amount_vnd.toLocaleString(dateLocale)} VNĐ
                  </span>
                </div>
              ) : (
                <div className="flex flex-col items-center justify-center rounded-xl border border-dashed border-border p-3 text-center text-[11px] text-text-secondary">
                  <CheckCircle2 className="mb-1 h-5 w-5 text-primary/60" />
                  {isVi
                    ? "Mã QR tự động xuất hiện khi cấu hình cổng thanh toán hoàn tất"
                    : "VietQR renders automatically once payment gateway secrets are configured"}
                </div>
              )}
            </div>
          </CardContent>
        </Card>
      ) : null}
    </div>
  );
}
