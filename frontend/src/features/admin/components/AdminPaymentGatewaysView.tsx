"use client";

import {
  AlertTriangle,
  CheckCircle2,
  Copy,
  CreditCard,
  KeyRound,
  RefreshCw,
  ShieldCheck,
  Star,
  Zap,
} from "lucide-react";
import { useCallback, useEffect, useState } from "react";
import { toast } from "sonner";
import { z } from "zod";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Skeleton } from "@/components/ui/skeleton";
import { apiRequest, ApiClientError } from "@/lib/api-client";
import { useI18n } from "@/lib/i18n";
import { useAdminPermissionsQuery } from "../hooks";

const gatewaySchema = z.object({
  gateway_code: z.string(),
  display_name_vi: z.string(),
  display_name_en: z.string(),
  enabled: z.boolean(),
  is_primary: z.boolean(),
  is_automated: z.boolean(),
  priority_rank: z.number(),
  bank_config_ready: z.boolean(),
  cost_tier_vi: z.string(),
  cost_tier_en: z.string(),
  settlement_speed_vi: z.string(),
  settlement_speed_en: z.string(),
  webhook_path: z.string().nullable().optional(),
  required_env_keys: z.array(z.string()),
  missing_env_keys: z.array(z.string()),
  environment: z.string(),
  description_vi: z.string(),
  description_en: z.string(),
});

type AdminGatewayItem = z.infer<typeof gatewaySchema>;

const API_ORIGIN = (
  process.env.NEXT_PUBLIC_API_BASE_URL ?? "http://localhost:8000/api/v1"
).replace(/\/api\/v1\/?$/, "");

export function AdminPaymentGatewaysView() {
  const { locale } = useI18n();
  const isVi = locale === "vi";
  const permsQuery = useAdminPermissionsQuery();
  const canRead = Boolean(permsQuery.data?.permissions.includes("payments:read"));
  const canWrite = Boolean(permsQuery.data?.permissions.includes("feature_flags:write"));

  const [gateways, setGateways] = useState<AdminGatewayItem[]>([]);
  const [loading, setLoading] = useState(true);
  const [reason, setReason] = useState("Cập nhật cấu hình cổng thanh toán theo chính sách vận hành");
  const [savingCode, setSavingCode] = useState<string | null>(null);

  const loadGateways = useCallback(async () => {
    if (!canRead) return;
    setLoading(true);
    try {
      const res = await apiRequest("/admin/payment-gateways", {
        method: "GET",
        schema: z.array(gatewaySchema),
      });
      setGateways(res.data);
    } catch (err) {
      toast.error(
        err instanceof ApiClientError
          ? err.message
          : isVi
            ? "Không thể tải danh sách cổng thanh toán."
            : "Failed to load payment gateways."
      );
    } finally {
      setLoading(false);
    }
  }, [canRead, isVi]);

  useEffect(() => {
    void loadGateways();
  }, [loadGateways]);

  const handleUpdate = async (
    gw: AdminGatewayItem,
    nextEnabled: boolean,
    setAsPrimary: boolean
  ) => {
    if (reason.trim().length < 5) {
      toast.error(
        isVi
          ? "Vui lòng nhập lý do thay đổi tối thiểu 5 ký tự (Audit Trail)."
          : "Please enter an audit reason (min 5 characters)."
      );
      return;
    }
    if (gw.is_primary && !nextEnabled) {
      const ok = window.confirm(
        isVi
          ? `Cảnh báo: Bạn đang TẮT cổng thanh toán mặc định (${gw.display_name_vi}). Người dùng sẽ không thể thanh toán qua cổng này ngay lập tức. Xác nhận?`
          : `Warning: You are disabling the primary gateway (${gw.display_name_en}). Confirm?`
      );
      if (!ok) return;
    }
    setSavingCode(gw.gateway_code);
    try {
      await apiRequest(`/admin/payment-gateways/${gw.gateway_code}`, {
        method: "PATCH",
        body: {
          enabled: nextEnabled,
          set_as_primary: setAsPrimary,
          reason: reason.trim(),
        },
        schema: gatewaySchema,
      });
      toast.success(
        isVi
          ? `Đã cập nhật cổng ${gw.display_name_vi} — áp dụng tức thì trên trang /billing.`
          : `Updated ${gw.display_name_en} — applied immediately on /billing.`
      );
      await loadGateways();
    } catch (err) {
      toast.error(err instanceof ApiClientError ? err.message : "Failed to update gateway.");
    } finally {
      setSavingCode(null);
    }
  };

  const copyWebhook = (path: string) => {
    const fullUrl = `${API_ORIGIN}${path}`;
    if (typeof navigator !== "undefined") {
      void navigator.clipboard.writeText(fullUrl);
      toast.success(isVi ? "Đã sao chép Webhook URL!" : "Copied Webhook URL!");
    }
  };

  if (!canRead) {
    return (
      <Card>
        <CardContent className="p-6 text-sm text-text-secondary">
          {isVi
            ? "Tài khoản chưa có quyền payments:read để quản lý Cổng thanh toán."
            : "Your account lacks payments:read permission."}
        </CardContent>
      </Card>
    );
  }

  const currentEnv = gateways[0]?.environment ?? "development";

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h1 className="flex items-center gap-2 text-2xl font-bold text-foreground">
            <CreditCard className="h-6 w-6 text-primary" />
            {isVi ? "Điều khiển Cổng Thanh toán (Dynamic Billing)" : "Payment Gateway Control Center"}
          </h1>
          <p className="text-sm text-text-secondary">
            {isVi
              ? "Bật/tắt phương thức thanh toán và chọn cổng mặc định. Thay đổi áp dụng ngay lập tức cho người dùng tại trang /billing."
              : "Enable/disable payment methods and choose the default primary gateway. Changes apply immediately on /billing."}
          </p>
        </div>
        <div className="flex items-center gap-2">
          <Badge variant={currentEnv === "production" ? "success" : "warning"} className="uppercase">
            {currentEnv === "production"
              ? isVi
                ? "Production Live"
                : "Production Live"
              : isVi
                ? "Sandbox / Dev Mode"
                : "Sandbox / Dev Mode"}
          </Badge>
          <Button size="sm" variant="outline" onClick={() => void loadGateways()}>
            <RefreshCw className="mr-1.5 h-3.5 w-3.5" />
            {isVi ? "Làm mới" : "Refresh"}
          </Button>
        </div>
      </div>

      {/* Security zero-plaintext notice + Audit reason input */}
      <Card className="border-primary/25 bg-primary-soft/30">
        <CardContent className="space-y-3 p-4">
          <div className="flex items-start gap-2 text-xs text-foreground">
            <KeyRound className="mt-0.5 h-4 w-4 shrink-0 text-primary" />
            <span>
              {isVi
                ? "Bảo mật Zero-Plaintext: Khóa bí mật (API Key, Checksum Key) KHÔNG lưu trong cơ sở dữ liệu mà đọc trực tiếp từ biến môi trường (.env / Secrets Manager). Mọi thao tác bật/tắt đều ghi nhật ký kiểm toán."
                : "Zero-Plaintext Security: Secret keys are never stored in the database and are read strictly from environment secrets. Every toggle is recorded in admin audit logs."}
            </span>
          </div>
          {canWrite ? (
            <div className="flex flex-wrap items-center gap-2">
              <span className="text-xs font-medium text-text-secondary">
                {isVi ? "Lý do thay đổi (Audit):" : "Audit Reason:"}
              </span>
              <Input
                value={reason}
                onChange={(e) => setReason(e.target.value)}
                className="max-w-lg bg-surface text-xs"
              />
            </div>
          ) : null}
        </CardContent>
      </Card>

      {loading ? (
        <div className="grid gap-4 md:grid-cols-2">
          <Skeleton className="h-52" />
          <Skeleton className="h-52" />
        </div>
      ) : (
        <div className="grid gap-4 md:grid-cols-2">
          {gateways.map((gw) => {
            const busy = savingCode === gw.gateway_code;
            return (
              <Card
                key={gw.gateway_code}
                className={gw.enabled ? "border-primary/40 shadow-sm" : "opacity-85"}
              >
                <CardHeader className="pb-2">
                  <div className="flex flex-wrap items-start justify-between gap-2">
                    <div className="space-y-1">
                      <CardTitle className="flex items-center gap-2 text-base">
                        <span className="font-mono text-xs text-text-muted">
                          #{gw.priority_rank}
                        </span>
                        {isVi ? gw.display_name_vi : gw.display_name_en}
                      </CardTitle>
                      <div className="flex flex-wrap items-center gap-1.5">
                        <Badge variant={gw.enabled ? "success" : "outline"}>
                          {gw.enabled
                            ? isVi
                              ? "Đang bật cho người dùng"
                              : "Accepting Payments"
                            : isVi
                              ? "Đang tắt"
                              : "Disabled"}
                        </Badge>
                        {gw.is_primary ? (
                          <Badge variant="ai">
                            <Star className="mr-1 h-3 w-3" />
                            {isVi ? "Mặc định (Primary)" : "Primary"}
                          </Badge>
                        ) : null}
                        {gw.is_automated ? (
                          <Badge variant="outline" className="text-primary">
                            <Zap className="mr-1 h-3 w-3" />
                            {isVi ? "Tự động Webhook" : "Auto Webhook"}
                          </Badge>
                        ) : null}
                      </div>
                    </div>
                  </div>
                </CardHeader>
                <CardContent className="space-y-3 text-xs">
                  <p className="text-text-secondary">
                    {isVi ? gw.description_vi : gw.description_en}
                  </p>

                  <div className="grid grid-cols-1 gap-1.5 rounded-lg bg-surface-muted/60 p-2.5">
                    <div>
                      <span className="font-medium text-foreground">
                        {isVi ? "Chi phí:" : "Cost:"}
                      </span>{" "}
                      <span className="text-text-secondary">
                        {isVi ? gw.cost_tier_vi : gw.cost_tier_en}
                      </span>
                    </div>
                    <div>
                      <span className="font-medium text-foreground">
                        {isVi ? "Đối soát:" : "Settlement:"}
                      </span>{" "}
                      <span className="text-text-secondary">
                        {isVi ? gw.settlement_speed_vi : gw.settlement_speed_en}
                      </span>
                    </div>
                  </div>

                  {/* ENV Secret Readiness */}
                  <div className="flex items-start gap-2 rounded-lg border border-border px-3 py-2">
                    {gw.bank_config_ready ? (
                      <>
                        <CheckCircle2 className="mt-0.5 h-4 w-4 shrink-0 text-success" />
                        <span className="text-success">
                          {isVi
                            ? "Biến môi trường bí mật đã sẵn sàng."
                            : "Environment credentials configured."}
                        </span>
                      </>
                    ) : (
                      <>
                        <AlertTriangle className="mt-0.5 h-4 w-4 shrink-0 text-warning" />
                        <span className="text-warning">
                          {gw.missing_env_keys.length > 0
                            ? `${isVi ? "Thiếu biến ENV:" : "Missing ENV:"} ${gw.missing_env_keys.join(", ")}`
                            : isVi
                              ? "Cổng đang chờ hợp đồng merchant & cấu hình Production."
                              : "Pending merchant onboarding & production credentials."}
                        </span>
                      </>
                    )}
                  </div>

                  {/* Webhook URL 1-click copy */}
                  {gw.webhook_path ? (
                    <div className="flex items-center justify-between gap-2 rounded-md border border-border bg-surface px-2.5 py-1.5">
                      <code className="truncate font-mono text-[11px] text-foreground">
                        {API_ORIGIN}
                        {gw.webhook_path}
                      </code>
                      <Button
                        size="sm"
                        variant="ghost"
                        className="h-7 px-2"
                        onClick={() => copyWebhook(gw.webhook_path!)}
                      >
                        <Copy className="h-3.5 w-3.5" />
                      </Button>
                    </div>
                  ) : null}

                  {/* Control Actions */}
                  {canWrite ? (
                    <div className="flex flex-wrap items-center gap-2 pt-1">
                      <Button
                        size="sm"
                        variant={gw.enabled ? "outline" : "default"}
                        disabled={busy}
                        onClick={() => void handleUpdate(gw, !gw.enabled, false)}
                      >
                        {gw.enabled
                          ? isVi
                            ? "Tắt cổng này"
                            : "Disable"
                          : isVi
                            ? "Bật cho người dùng"
                            : "Enable Gateway"}
                      </Button>
                      {gw.enabled && !gw.is_primary ? (
                        <Button
                          size="sm"
                          variant="outline"
                          disabled={busy}
                          onClick={() => void handleUpdate(gw, true, true)}
                        >
                          <ShieldCheck className="mr-1 h-3.5 w-3.5" />
                          {isVi ? "Đặt làm Mặc định" : "Set as Primary"}
                        </Button>
                      ) : null}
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
