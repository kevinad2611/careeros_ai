"use client";

import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import {
  Activity,
  AlertTriangle,
  ArrowRight,
  CheckCircle2,
  Cpu,
  Download,
  HardDrive,
  KeyRound,
  Loader2,
  RefreshCw,
  Save,
  ShieldCheck,
  Terminal,
  Trash2,
  WifiOff,
  Zap,
} from "lucide-react";
import Link from "next/link";
import { useEffect, useState } from "react";
import { toast } from "sonner";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Skeleton } from "@/components/ui/skeleton";
import { apiRequest } from "@/lib/api-client";
import { useI18n } from "@/lib/i18n";

interface InstalledOllamaModel {
  name: string;
  size_gb: number;
  parameter_size: string;
  quantization: string;
  family: string;
  modified_at: string | null;
}

interface RunningOllamaModel {
  name: string;
  size_vram_gb: number;
  expires_at: string | null;
}

interface OllamaTelemetry {
  reachable: boolean;
  version: string | null;
  installed_models: InstalledOllamaModel[];
  running_models: RunningOllamaModel[];
  error: string | null;
}

interface OllamaAdminConfigResponse {
  is_enabled: boolean;
  base_url: string;
  default_local_model: string;
  timeout_seconds: number;
  has_auth_token: boolean;
  masked_token_preview: string | null;
  config_version: number;
  local_first_features_count: number;
  catalog_models: Array<{ id: string; name: string }>;
  telemetry: OllamaTelemetry;
  security_policy: {
    ssrf_guard: string;
    token_storage: string;
  };
}

interface OllamaTestResult {
  ok: boolean;
  model: string;
  latency_ms: number;
  message: string;
}

interface OllamaSyncResult {
  added_models: string[];
  total_catalog_models: number;
}

export function AdminOllamaConfigView() {
  const { locale } = useI18n();
  const isVi = locale === "vi";
  const queryClient = useQueryClient();

  const [isEnabled, setIsEnabled] = useState(true);
  const [baseUrl, setBaseUrl] = useState("http://localhost:11434");
  const [defaultModel, setDefaultModel] = useState("qwen2.5:3b");
  const [timeoutSeconds, setTimeoutSeconds] = useState("60");
  const [authToken, setAuthToken] = useState("");
  const [clearAuthToken, setClearAuthToken] = useState(false);
  const [applyToAllLocal, setApplyToAllLocal] = useState(false);
  const [reason, setReason] = useState("");
  const [lastTest, setLastTest] = useState<OllamaTestResult | null>(null);

  const configQuery = useQuery({
    queryKey: ["admin", "ollama", "config"],
    queryFn: async () => {
      const res = await apiRequest<OllamaAdminConfigResponse>(
        "/admin/ollama/config",
      );
      return res.data;
    },
  });

  useEffect(() => {
    const data = configQuery.data;
    if (!data) return;
    setIsEnabled(data.is_enabled);
    setBaseUrl(data.base_url);
    setDefaultModel(data.default_local_model);
    setTimeoutSeconds(String(data.timeout_seconds));
  }, [configQuery.data]);

  const saveMutation = useMutation({
    mutationFn: async () => {
      const res = await apiRequest<OllamaAdminConfigResponse>(
        "/admin/ollama/config",
        {
          method: "PUT",
          body: {
            is_enabled: isEnabled,
            base_url: baseUrl.trim(),
            default_local_model: defaultModel.trim(),
            timeout_seconds: Number(timeoutSeconds) || 60,
            auth_token: authToken.trim() || null,
            clear_auth_token: clearAuthToken,
            apply_model_to_all_local_features: applyToAllLocal,
            reason: reason.trim(),
          },
        },
      );
      return res.data;
    },
    onSuccess: (updated) => {
      queryClient.setQueryData(["admin", "ollama", "config"], updated);
      setAuthToken("");
      setClearAuthToken(false);
      setApplyToAllLocal(false);
      setReason("");
      toast.success(
        isVi
          ? `Đã lưu cấu hình Ollama (v${updated.config_version}) & ghi Audit Log.`
          : `Saved Ollama config (v${updated.config_version}) & recorded Audit Log.`,
      );
    },
    onError: (err: Error) => {
      toast.error(err.message || (isVi ? "Không thể lưu cấu hình Ollama." : "Failed to save Ollama config."));
    },
  });

  const testMutation = useMutation({
    mutationFn: async () => {
      const res = await apiRequest<OllamaTestResult>("/admin/ollama/test", {
        method: "POST",
        body: { model: defaultModel.trim() || null },
      });
      return res.data;
    },
    onSuccess: (res) => {
      setLastTest(res);
      if (res.ok) {
        const testedModel = res.model || defaultModel;
        toast.success(
          isVi
            ? `Ollama phản hồi JSON hợp lệ (${res.latency_ms}ms · ${testedModel}).`
            : `Ollama returned valid JSON (${res.latency_ms}ms · ${testedModel}).`,
        );
      } else {
        toast.error(res.message);
      }
      queryClient.invalidateQueries({ queryKey: ["admin", "ollama", "config"] });
    },
    onError: (err: Error) => {
      toast.error(err.message || (isVi ? "Kiểm tra kết nối thất bại." : "Connection test failed."));
    },
  });

  const syncMutation = useMutation({
    mutationFn: async () => {
      const res = await apiRequest<OllamaSyncResult>(
        "/admin/ollama/sync-models",
        { method: "POST" },
      );
      return res.data;
    },
    onSuccess: (res) => {
      queryClient.invalidateQueries({ queryKey: ["admin", "ollama", "config"] });
      toast.success(
        isVi
          ? res.added_models.length > 0
            ? `Đã đồng bộ thêm ${res.added_models.length} model (${res.added_models.join(", ")}) vào DB Catalog.`
            : `DB Catalog đã khớp toàn bộ ${res.total_catalog_models} model hiện có.`
          : res.added_models.length > 0
            ? `Synced ${res.added_models.length} new models into DB Catalog.`
            : `DB Catalog is already up to date (${res.total_catalog_models} models).`,
      );
    },
    onError: (err: Error) => {
      toast.error(err.message || (isVi ? "Đồng bộ model thất bại." : "Model sync failed."));
    },
  });

  if (configQuery.isLoading) {
    return (
      <div className="space-y-4">
        <Skeleton className="h-12 w-full" />
        <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
          <Skeleton className="h-24 w-full" />
          <Skeleton className="h-24 w-full" />
          <Skeleton className="h-24 w-full" />
          <Skeleton className="h-24 w-full" />
        </div>
        <Skeleton className="h-96 w-full" />
      </div>
    );
  }

  if (configQuery.isError || !configQuery.data) {
    return (
      <Card className="border-error/30">
        <CardContent className="flex flex-col items-center gap-3 p-8 text-center">
          <AlertTriangle className="h-8 w-8 text-error" />
          <p className="text-sm font-medium text-foreground">
            {isVi
              ? "Không thể tải cấu hình Ollama Local AI. Kiểm tra quyền ai_governance:read."
              : "Failed to load Ollama Local AI configuration. Check ai_governance:read permission."}
          </p>
          <Button variant="outline" size="sm" onClick={() => configQuery.refetch()}>
            <RefreshCw className="mr-1.5 h-4 w-4" />
            {isVi ? "Thử lại" : "Retry"}
          </Button>
        </CardContent>
      </Card>
    );
  }

  const data = configQuery.data;
  const { telemetry } = data;
  const totalDiskGb = telemetry.installed_models.reduce((acc, m) => acc + m.size_gb, 0);
  const totalVramGb = telemetry.running_models.reduce((acc, m) => acc + m.size_vram_gb, 0);

  const modelChoices = Array.from(
    new Set([
      ...telemetry.installed_models.map((m) => m.name),
      ...data.catalog_models.map((m) => m.id),
      defaultModel,
    ].filter(Boolean)),
  );

  const canSave =
    baseUrl.trim().length >= 8 &&
    defaultModel.trim().length >= 2 &&
    reason.trim().length >= 5 &&
    !saveMutation.isPending;

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
        <div>
          <div className="flex flex-wrap items-center gap-2">
            <h1 className="text-xl font-bold tracking-tight text-foreground sm:text-2xl">
              {isVi ? "Cấu hình Ollama Local AI" : "Ollama Local AI Configuration"}
            </h1>
            {telemetry.reachable ? (
              <Badge variant="success" className="gap-1">
                <CheckCircle2 className="h-3 w-3" />
                {isVi ? "Đang kết nối" : "Online"}
                {telemetry.version ? ` · v${telemetry.version}` : ""}
              </Badge>
            ) : (
              <Badge variant="error" className="gap-1">
                <WifiOff className="h-3 w-3" />
                {isVi ? "Ngoại tuyến" : "Offline"}
              </Badge>
            )}
            <Badge variant="outline" className="font-mono text-xs">
              v{data.config_version}
            </Badge>
          </div>
          <p className="mt-1 text-sm text-text-secondary">
            {isVi
              ? "Quản trị máy chủ suy luận AI cục bộ (0 VNĐ), bảo vệ SSRF nghiêm ngặt và mã hóa khóa kết nối AES-256-GCM."
              : "Manage local zero-cost AI inference server with strict SSRF protection and AES-256-GCM token vault."}
          </p>
        </div>

        <div className="flex flex-wrap items-center gap-2">
          <Button
            type="button"
            variant="outline"
            size="sm"
            onClick={() => configQuery.refetch()}
            disabled={configQuery.isFetching}
          >
            <RefreshCw className={`mr-1.5 h-3.5 w-3.5 ${configQuery.isFetching ? "animate-spin" : ""}`} />
            {isVi ? "Làm mới" : "Refresh"}
          </Button>
          <Button type="button" variant="outline" size="sm" asChild>
            <Link href="/admin/ai-ops">
              {isVi ? "Ma trận Điều phối AI" : "AI Routing Matrix"}
              <ArrowRight className="ml-1.5 h-3.5 w-3.5" />
            </Link>
          </Button>
        </div>
      </div>

      {/* KPI Telemetry Cards */}
      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
        <Card>
          <CardContent className="p-4">
            <div className="flex items-center justify-between text-xs font-medium text-text-muted">
              <span>{isVi ? "Trạng thái Daemon" : "Daemon Status"}</span>
              <Activity className="h-4 w-4 text-primary" />
            </div>
            <p className="mt-2 text-lg font-bold text-foreground">
              {telemetry.reachable
                ? isVi
                  ? "Sẵn sàng phục vụ"
                  : "Ready"
                : isVi
                  ? "Không phản hồi"
                  : "Unreachable"}
            </p>
            <p className="mt-0.5 truncate font-mono text-xs text-text-secondary" title={data.base_url}>
              {data.base_url}
            </p>
          </CardContent>
        </Card>

        <Card>
          <CardContent className="p-4">
            <div className="flex items-center justify-between text-xs font-medium text-text-muted">
              <span>{isVi ? "Model đã tải (Disk)" : "Installed Models"}</span>
              <HardDrive className="h-4 w-4 text-primary" />
            </div>
            <p className="mt-2 text-lg font-bold text-foreground">
              {telemetry.installed_models.length} {isVi ? "mô hình" : "models"}
            </p>
            <p className="mt-0.5 text-xs text-text-secondary">
              {isVi ? `Tổng dung lượng: ${totalDiskGb.toFixed(2)} GB` : `Total disk: ${totalDiskGb.toFixed(2)} GB`}
            </p>
          </CardContent>
        </Card>

        <Card>
          <CardContent className="p-4">
            <div className="flex items-center justify-between text-xs font-medium text-text-muted">
              <span>{isVi ? "Đang nạp RAM / VRAM" : "Loaded in RAM / VRAM"}</span>
              <Cpu className="h-4 w-4 text-primary" />
            </div>
            <p className="mt-2 text-lg font-bold text-foreground">
              {telemetry.running_models.length} {isVi ? "đang chạy" : "active"}
            </p>
            <p className="mt-0.5 text-xs text-text-secondary">
              {totalVramGb > 0
                ? `VRAM: ${totalVramGb.toFixed(2)} GB`
                : isVi
                  ? "Chờ request đầu tiên (Lazy load)"
                  : "Idle (Lazy load on demand)"}
            </p>
          </CardContent>
        </Card>

        <Card>
          <CardContent className="p-4">
            <div className="flex items-center justify-between text-xs font-medium text-text-muted">
              <span>{isVi ? "Tác vụ ưu tiên Local (0đ)" : "Local-First Features"}</span>
              <Zap className="h-4 w-4 text-success" />
            </div>
            <p className="mt-2 text-lg font-bold text-foreground">
              {data.local_first_features_count} {isVi ? "nghiệp vụ" : "features"}
            </p>
            <p className="mt-0.5 text-xs text-text-secondary">
              {data.is_enabled
                ? isVi
                  ? "Tầng Local đang BẬT · Không trừ quota"
                  : "Local tier ENABLED · Zero quota burn"
                : isVi
                  ? "Tầng Local đang TẮT · Fallback BYOK/Cloud"
                  : "Local tier PAUSED · Fallback BYOK/Cloud"}
            </p>
          </CardContent>
        </Card>
      </div>

      {/* Main 2-Column Layout */}
      <div className="grid gap-6 lg:grid-cols-12">
        {/* Left: Hardened Configuration Form */}
        <Card className="lg:col-span-7">
          <CardHeader className="pb-3">
            <CardTitle className="flex items-center gap-2 text-base">
              <Terminal className="h-4 w-4 text-primary" />
              {isVi ? "Thiết lập Kết nối & Bảo mật Ollama" : "Ollama Connection & Security Settings"}
            </CardTitle>
          </CardHeader>
          <CardContent className="space-y-4">
            {/* Enable Toggle */}
            <div className="flex items-center justify-between rounded-lg border border-border bg-surface/60 p-3">
              <div>
                <p className="text-sm font-semibold text-foreground">
                  {isVi ? "Kích hoạt tầng suy luận Ollama Local (0 VNĐ)" : "Enable Ollama Local Inference Tier ($0)"}
                </p>
                <p className="text-xs text-text-secondary">
                  {isVi
                    ? "Khi bật, các tác vụ local_first (phân tích CV, tạo CV, dịch...) tự động ưu tiên gọi Ollama trước."
                    : "When enabled, local_first tasks route to Ollama before BYOK or System Cloud."}
                </p>
              </div>
              <label className="relative inline-flex cursor-pointer items-center">
                <input
                  type="checkbox"
                  checked={isEnabled}
                  onChange={(e) => setIsEnabled(e.target.checked)}
                  className="peer sr-only"
                  aria-label={isVi ? "Kích hoạt tầng Ollama Local" : "Enable Ollama Local tier"}
                />
                <div className="h-6 w-11 rounded-full bg-border transition-colors peer-checked:bg-primary after:absolute after:top-0.5 after:left-0.5 after:h-5 after:w-5 after:rounded-full after:bg-white after:transition-transform peer-checked:after:translate-x-5" />
              </label>
            </div>

            {/* Base URL */}
            <div className="space-y-1.5">
              <label htmlFor="ollama-base-url" className="text-xs font-semibold text-foreground">
                Ollama Base URL *
              </label>
              <Input
                id="ollama-base-url"
                value={baseUrl}
                onChange={(e) => setBaseUrl(e.target.value)}
                placeholder="http://localhost:11434"
                className="font-mono text-sm"
              />
              <p className="text-[11px] text-text-muted">
                {isVi
                  ? "Chỉ cho phép http:// với localhost / host.docker.internal / mạng nội bộ RFC1918, hoặc bắt buộc https:// cho máy chủ từ xa. Tự động chặn IP metadata (169.254.169.254) và HTTP redirect."
                  : "Plain http:// is restricted to localhost / host.docker.internal / RFC1918 LAN; remote endpoints require https://. Blocks cloud metadata IPs and HTTP redirects."}
              </p>
            </div>

            {/* Default Model + Timeout */}
            <div className="grid gap-4 sm:grid-cols-3">
              <div className="space-y-1.5 sm:col-span-2">
                <label htmlFor="ollama-default-model" className="text-xs font-semibold text-foreground">
                  {isVi ? "Model cục bộ mặc định *" : "Default Local Model *"}
                </label>
                <select
                  id="ollama-default-model"
                  value={defaultModel}
                  onChange={(e) => setDefaultModel(e.target.value)}
                  className="flex h-10 w-full rounded-lg border border-border bg-background px-3 py-2 font-mono text-sm text-foreground focus:border-primary focus:outline-none"
                >
                  {modelChoices.map((m) => (
                    <option key={m} value={m}>
                      {m}
                    </option>
                  ))}
                </select>
              </div>
              <div className="space-y-1.5">
                <label htmlFor="ollama-timeout" className="text-xs font-semibold text-foreground">
                  {isVi ? "Timeout (giây)" : "Timeout (sec)"}
                </label>
                <Input
                  id="ollama-timeout"
                  type="number"
                  min={5}
                  max={180}
                  value={timeoutSeconds}
                  onChange={(e) => setTimeoutSeconds(e.target.value)}
                />
              </div>
            </div>

            {/* Apply to all local_first checkbox */}
            <label className="flex items-start gap-2.5 rounded-lg border border-border/80 bg-surface/40 p-3 text-xs text-foreground">
              <input
                type="checkbox"
                checked={applyToAllLocal}
                onChange={(e) => setApplyToAllLocal(e.target.checked)}
                className="mt-0.5 h-4 w-4 rounded border-border accent-primary"
              />
              <span>
                {isVi
                  ? `Cập nhật đồng loạt model "${defaultModel}" và timeout ${timeoutSeconds}s cho toàn bộ ${data.local_first_features_count} nghiệp vụ Local-First trong bảng ai_feature_routes.`
                  : `Apply "${defaultModel}" and ${timeoutSeconds}s timeout to all ${data.local_first_features_count} local_first routes in ai_feature_routes.`}
              </span>
            </label>

            {/* Encrypted Reverse Proxy Auth Token */}
            <div className="space-y-2 rounded-lg border border-primary/20 bg-primary-soft/20 p-3.5">
              <div className="flex flex-wrap items-center justify-between gap-2">
                <label htmlFor="ollama-auth-token" className="flex items-center gap-1.5 text-xs font-semibold text-foreground">
                  <KeyRound className="h-3.5 w-3.5 text-primary" />
                  {isVi ? "Bearer Token cho Reverse Proxy (Tùy chọn)" : "Reverse Proxy Bearer Token (Optional)"}
                </label>
                {data.has_auth_token ? (
                  <Badge variant="success" className="font-mono text-[10px]">
                    {data.masked_token_preview || "AES-256-GCM"}
                  </Badge>
                ) : (
                  <Badge variant="outline" className="text-[10px]">
                    {isVi ? "Chưa thiết lập (Local không cần)" : "Not set (Not required for localhost)"}
                  </Badge>
                )}
              </div>
              <Input
                id="ollama-auth-token"
                type="password"
                autoComplete="new-password"
                value={authToken}
                onChange={(e) => {
                  setAuthToken(e.target.value);
                  if (e.target.value) setClearAuthToken(false);
                }}
                placeholder={
                  data.has_auth_token
                    ? isVi
                      ? "Để trống để giữ nguyên token đã mã hóa, hoặc nhập token mới để thay thế..."
                      : "Leave blank to keep existing encrypted token, or enter new token..."
                    : isVi
                      ? "Nhập Bearer Token nếu Ollama đứng sau Nginx / Cloudflare Access..."
                      : "Enter Bearer Token if Ollama is behind Nginx / Cloudflare Access..."
                }
              />
              {data.has_auth_token ? (
                <label className="flex items-center gap-2 text-xs text-error">
                  <input
                    type="checkbox"
                    checked={clearAuthToken}
                    onChange={(e) => {
                      setClearAuthToken(e.target.checked);
                      if (e.target.checked) setAuthToken("");
                    }}
                    className="h-3.5 w-3.5 accent-error"
                  />
                  <Trash2 className="h-3.5 w-3.5" />
                  {isVi ? "Xóa vĩnh viễn Bearer Token khỏi Server Vault" : "Permanently delete Bearer Token from Server Vault"}
                </label>
              ) : null}
            </div>

            {/* Mandatory Audit Reason */}
            <div className="space-y-1.5">
              <label htmlFor="ollama-reason" className="text-xs font-semibold text-foreground">
                {isVi ? "Lý do thay đổi (Bắt buộc · tối thiểu 5 ký tự) *" : "Change Reason (Required · min 5 chars) *"}
              </label>
              <Input
                id="ollama-reason"
                value={reason}
                onChange={(e) => setReason(e.target.value)}
                placeholder={
                  isVi
                    ? "VD: Chuyển model mặc định sang qwen2.5:3b để tối ưu RAM máy chủ"
                    : "e.g., Switch default local model to qwen2.5:3b to optimize server RAM"
                }
              />
            </div>

            {/* Actions */}
            <div className="flex flex-wrap items-center gap-2.5 pt-1">
              <Button type="button" onClick={() => saveMutation.mutate()} disabled={!canSave}>
                {saveMutation.isPending ? (
                  <Loader2 className="mr-1.5 h-4 w-4 animate-spin" />
                ) : (
                  <Save className="mr-1.5 h-4 w-4" />
                )}
                {isVi ? "Lưu cấu hình & Ghi Audit" : "Save Config & Audit"}
              </Button>
              <Button
                type="button"
                variant="outline"
                onClick={() => testMutation.mutate()}
                disabled={testMutation.isPending}
              >
                {testMutation.isPending ? (
                  <Loader2 className="mr-1.5 h-4 w-4 animate-spin" />
                ) : (
                  <Activity className="mr-1.5 h-4 w-4" />
                )}
                {isVi ? "Kiểm tra suy luận JSON Live" : "Test Live JSON Inference"}
              </Button>
            </div>

            {lastTest ? (
              <div
                className={`rounded-lg border p-3 text-xs ${
                  lastTest.ok
                    ? "border-success/40 bg-success/5 text-foreground"
                    : "border-error/40 bg-error/5 text-error"
                }`}
              >
                <div className="flex items-center justify-between font-semibold">
                  <span>
                    {lastTest.ok
                      ? isVi
                        ? "Kiểm tra JSON Live thành công"
                        : "Live JSON Inference Passed"
                      : isVi
                        ? "Kiểm tra kết nối thất bại"
                        : "Connection Test Failed"}
                  </span>
                  <span className="font-mono">
                    {lastTest.model || defaultModel} · {lastTest.latency_ms}ms
                  </span>
                </div>
                <p className="mt-1 text-text-secondary">{lastTest.message}</p>
              </div>
            ) : null}
          </CardContent>
        </Card>

        {/* Right: Security Guardrails + Live Models Inventory */}
        <div className="space-y-6 lg:col-span-5">
          {/* Security Policy Card */}
          <Card className="border-primary/25">
            <CardHeader className="pb-3">
              <CardTitle className="flex items-center gap-2 text-base">
                <ShieldCheck className="h-4 w-4 text-primary" />
                {isVi ? "Chính sách Bảo mật Bắt buộc" : "Enforced Security Invariants"}
              </CardTitle>
            </CardHeader>
            <CardContent className="space-y-2.5 text-xs">
              <div className="rounded-lg border border-border bg-surface/50 p-2.5">
                <p className="font-semibold text-foreground">SSRF & Redirect Guard</p>
                <p className="mt-0.5 text-text-secondary">{data.security_policy.ssrf_guard}</p>
              </div>
              <div className="rounded-lg border border-border bg-surface/50 p-2.5">
                <p className="font-semibold text-foreground">
                  {isVi ? "Lưu trữ khóa xác thực" : "Credential Vaulting"}
                </p>
                <p className="mt-0.5 text-text-secondary">{data.security_policy.token_storage}</p>
              </div>
              <div className="rounded-lg border border-border bg-surface/50 p-2.5">
                <p className="font-semibold text-foreground">RBAC & Audit Trail</p>
                <p className="mt-0.5 text-text-secondary">
                  {isVi
                    ? "Bắt buộc quyền ai_governance:write, phiên bản hóa config_versions và lưu nhật ký bất biến admin_audit_events."
                    : "Requires ai_governance:write, versioned in config_versions, and logged to immutable admin_audit_events."}
                </p>
              </div>
            </CardContent>
          </Card>

          {/* Installed Models from /api/tags */}
          <Card>
            <CardHeader className="flex flex-row items-center justify-between gap-2 pb-3">
              <CardTitle className="flex items-center gap-2 text-base">
                <HardDrive className="h-4 w-4 text-primary" />
                {isVi ? "Model trên máy chủ (/api/tags)" : "Installed Models (/api/tags)"}
              </CardTitle>
              <Button
                type="button"
                size="sm"
                variant="outline"
                onClick={() => syncMutation.mutate()}
                disabled={!telemetry.reachable || syncMutation.isPending}
              >
                {syncMutation.isPending ? (
                  <Loader2 className="mr-1.5 h-3.5 w-3.5 animate-spin" />
                ) : (
                  <Download className="mr-1.5 h-3.5 w-3.5" />
                )}
                {isVi ? "Đồng bộ DB" : "Sync DB"}
              </Button>
            </CardHeader>
            <CardContent className="space-y-2">
              {telemetry.installed_models.length === 0 ? (
                <p className="rounded-lg border border-dashed border-border p-4 text-center text-xs text-text-secondary">
                  {telemetry.reachable
                    ? isVi
                      ? "Ollama đang chạy nhưng chưa cài model nào. Chạy `ollama pull qwen2.5:3b` trên máy chủ."
                      : "Ollama is online but has no models pulled. Run `ollama pull qwen2.5:3b` on the host."
                    : isVi
                      ? `Không thể kết nối tới ${data.base_url} (${telemetry.error || "Offline"}).`
                      : `Cannot reach ${data.base_url} (${telemetry.error || "Offline"}).`}
                </p>
              ) : (
                telemetry.installed_models.map((m) => {
                  const isCurrentDefault = m.name === defaultModel;
                  return (
                    <div
                      key={m.name}
                      className="flex items-center justify-between gap-2 rounded-lg border border-border bg-surface/50 p-2.5"
                    >
                      <div className="min-w-0">
                        <div className="flex items-center gap-1.5">
                          <span className="truncate font-mono text-xs font-bold text-foreground">
                            {m.name}
                          </span>
                          {isCurrentDefault ? (
                            <Badge variant="ai" className="text-[10px]">
                              {isVi ? "Mặc định" : "Default"}
                            </Badge>
                          ) : null}
                        </div>
                        <p className="mt-0.5 text-[11px] text-text-secondary">
                          {m.size_gb} GB
                          {m.parameter_size ? ` · ${m.parameter_size}` : ""}
                          {m.quantization ? ` · ${m.quantization}` : ""}
                        </p>
                      </div>
                      {!isCurrentDefault ? (
                        <Button
                          type="button"
                          size="sm"
                          variant="ghost"
                          className="h-7 shrink-0 text-xs"
                          onClick={() => setDefaultModel(m.name)}
                        >
                          {isVi ? "Chọn" : "Select"}
                        </Button>
                      ) : null}
                    </div>
                  );
                })
              )}
            </CardContent>
          </Card>

          {/* Running Models from /api/ps */}
          <Card>
            <CardHeader className="pb-3">
              <CardTitle className="flex items-center gap-2 text-base">
                <Cpu className="h-4 w-4 text-primary" />
                {isVi ? "Đang nạp trong RAM / VRAM (/api/ps)" : "Active in RAM / VRAM (/api/ps)"}
              </CardTitle>
            </CardHeader>
            <CardContent>
              {telemetry.running_models.length === 0 ? (
                <p className="text-xs text-text-secondary">
                  {isVi
                    ? "Chưa có model nào giữ trên RAM/VRAM. Ollama sẽ tự nạp khi nhận tác vụ hoặc khi bạn bấm Kiểm tra suy luận JSON Live."
                    : "No model currently resident in RAM/VRAM. Ollama loads on demand during inference or Live JSON Test."}
                </p>
              ) : (
                <div className="space-y-2">
                  {telemetry.running_models.map((rm) => (
                    <div
                      key={rm.name}
                      className="flex items-center justify-between rounded-lg border border-success/30 bg-success/5 p-2.5 text-xs"
                    >
                      <span className="font-mono font-semibold text-foreground">{rm.name}</span>
                      <Badge variant="success" className="font-mono text-[10px]">
                        VRAM {rm.size_vram_gb} GB
                      </Badge>
                    </div>
                  ))}
                </div>
              )}
            </CardContent>
          </Card>
        </div>
      </div>
    </div>
  );
}
