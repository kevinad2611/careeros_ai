"use client";

import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import {
  Bot,
  CheckCircle2,
  ExternalLink,
  HardDrive,
  KeyRound,
  Loader2,
  PlugZap,
  ShieldCheck,
  Trash2,
  XCircle,
} from "lucide-react";
import { useEffect, useMemo, useState } from "react";
import { toast } from "sonner";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Skeleton } from "@/components/ui/skeleton";
import { apiRequest } from "@/lib/api-client";
import { useI18n } from "@/lib/i18n";

interface CatalogModel {
  id: string;
  name: string;
  context_window?: number;
  recommended_tier?: string;
}

interface CatalogProvider {
  id: string;
  code: string;
  name: string;
  provider_type: "local" | "cloud";
  protocol: string;
  default_base_url: string;
  requires_api_key: boolean;
  auth_header_hint: string | null;
  docs_url: string | null;
  description_vi: string | null;
  description_en: string | null;
  models_json: CatalogModel[];
}

interface UserAIConfigData {
  configured: boolean;
  provider_code: string | null;
  provider_name: string | null;
  model_code: string | null;
  base_url_override: string | null;
  masked_key_preview: string | null;
  has_api_key: boolean;
  is_enabled: boolean;
  prefer_local_ollama: boolean;
  last_verified_at: string | null;
  last_verify_status: "unverified" | "verified" | "failed";
  storage_security: string;
}

export function UserAiSettingsView() {
  const { isVi } = useI18n();
  const queryClient = useQueryClient();

  const catalogQuery = useQuery<CatalogProvider[]>({
    queryKey: ["ai-config", "catalog"],
    queryFn: async () => {
      const res = await apiRequest<CatalogProvider[]>("/ai-config/catalog");
      return res.data;
    },
    staleTime: 5 * 60_000,
  });

  const configQuery = useQuery<UserAIConfigData>({
    queryKey: ["ai-config", "me"],
    queryFn: async () => {
      const res = await apiRequest<UserAIConfigData>("/ai-config/me");
      return res.data;
    },
  });

  const providers = useMemo(() => catalogQuery.data ?? [], [catalogQuery.data]);
  const [providerCode, setProviderCode] = useState("");
  const [modelCode, setModelCode] = useState("");
  const [apiKey, setApiKey] = useState("");
  const [baseUrlOverride, setBaseUrlOverride] = useState("");
  const [isEnabled, setIsEnabled] = useState(true);
  const [preferLocal, setPreferLocal] = useState(true);

  useEffect(() => {
    const cfg = configQuery.data;
    if (!cfg) return;
    if (cfg.configured && cfg.provider_code) {
      setProviderCode(cfg.provider_code);
      setModelCode(cfg.model_code ?? "");
      setBaseUrlOverride(cfg.base_url_override ?? "");
      setIsEnabled(cfg.is_enabled);
      setPreferLocal(cfg.prefer_local_ollama);
    } else if (providers.length > 0 && !providerCode) {
      const firstCloud = providers.find((p) => p.code === "google") ?? providers[0];
      if (firstCloud) {
        setProviderCode(firstCloud.code);
        setModelCode(firstCloud.models_json[0]?.id ?? "");
      }
    }
  }, [configQuery.data, providers, providerCode]);

  const activeProvider = useMemo(
    () => providers.find((p) => p.code === providerCode) ?? null,
    [providers, providerCode],
  );

  function handleProviderChange(nextCode: string) {
    setProviderCode(nextCode);
    const nextProv = providers.find((p) => p.code === nextCode);
    setModelCode(nextProv?.models_json[0]?.id ?? "");
    setApiKey("");
  }

  const saveMutation = useMutation({
    mutationFn: async () => {
      const res = await apiRequest<UserAIConfigData>("/ai-config/me", {
        method: "PUT",
        body: {
          provider_code: providerCode,
          model_code: modelCode.trim(),
          api_key: apiKey.trim() || null,
          base_url_override: baseUrlOverride.trim() || null,
          is_enabled: isEnabled,
          prefer_local_ollama: preferLocal,
        },
      });
      return res.data;
    },
    onSuccess: () => {
      setApiKey("");
      queryClient.invalidateQueries({ queryKey: ["ai-config", "me"] });
      toast.success(
        isVi
          ? "Đã mã hóa AES-256-GCM và lưu cấu hình AI cá nhân an toàn!"
          : "Personal AI config encrypted (AES-256-GCM) and saved securely!",
      );
    },
    onError: (err) => toast.error(err instanceof Error ? err.message : "Save failed"),
  });

  const testMutation = useMutation({
    mutationFn: async () => {
      const res = await apiRequest<{ ok: boolean; latency_ms: number; message: string }>(
        "/ai-config/me/test",
        { method: "POST" },
      );
      return res.data;
    },
    onSuccess: (res) => {
      queryClient.invalidateQueries({ queryKey: ["ai-config", "me"] });
      if (res.ok) {
        toast.success(
          isVi
            ? `Kết nối thành công (${res.latency_ms}ms)!`
            : `Connection verified (${res.latency_ms}ms)!`,
        );
      } else {
        toast.error(res.message);
      }
    },
    onError: (err) => toast.error(err instanceof Error ? err.message : "Test failed"),
  });

  const deleteMutation = useMutation({
    mutationFn: async () => {
      await apiRequest("/ai-config/me", { method: "DELETE" });
    },
    onSuccess: () => {
      setApiKey("");
      setBaseUrlOverride("");
      queryClient.invalidateQueries({ queryKey: ["ai-config", "me"] });
      toast.info(
        isVi
          ? "Đã hủy khóa mã hóa và quay lại dùng AI của hệ thống."
          : "Encrypted key shredded; reverted to System AI.",
      );
    },
    onError: (err) => toast.error(err instanceof Error ? err.message : "Delete failed"),
  });

  if (catalogQuery.isLoading || configQuery.isLoading) {
    return (
      <div className="space-y-4">
        <Skeleton className="h-28 w-full" />
        <Skeleton className="h-80 w-full" />
      </div>
    );
  }

  const cfg = configQuery.data;

  return (
    <div className="space-y-6">
      <div>
        <h1 className="flex items-center gap-2 text-2xl font-bold tracking-tight text-foreground">
          <Bot className="h-6 w-6 text-primary" />
          {isVi ? "Cấu hình AI Agent cá nhân (BYOK — Tùy chọn)" : "Personal AI Agent (BYOK — Optional)"}
        </h1>
        <p className="mt-1 text-sm text-text-secondary">
          {isVi
            ? "Kết nối mô hình AI của riêng bạn (Ollama, Gemini, OpenAI, Claude, DeepSeek, Groq, OpenRouter...) để sử dụng không giới hạn và không trừ lượt AI hệ thống."
            : "Connect your own AI provider (Ollama, Gemini, OpenAI, Claude, DeepSeek, Groq, OpenRouter...) without consuming system AI quota."}
        </p>
      </div>

      {/* 3-Tier Execution Priority Card */}
      <Card className="border-primary/25 bg-primary-soft/30">
        <CardContent className="grid gap-3 p-4 text-xs sm:grid-cols-3">
          <div className="flex items-start gap-2 rounded-lg border border-border bg-surface p-3">
            <HardDrive className="mt-0.5 h-4 w-4 shrink-0 text-success" />
            <div>
              <p className="font-semibold text-foreground">
                {isVi ? "Ưu tiên 1: AI Local (Ollama)" : "Priority 1: Local Ollama"}
              </p>
              <p className="mt-0.5 text-text-secondary">
                {isVi
                  ? "Tác vụ tạo CV, chấm ATS, Cover Letter chạy cục bộ 0 VNĐ — không trừ lượt."
                  : "CV generation, ATS scoring & Cover Letters run locally at 0 cost."}
              </p>
            </div>
          </div>
          <div className="flex items-start gap-2 rounded-lg border border-border bg-surface p-3">
            <KeyRound className="mt-0.5 h-4 w-4 shrink-0 text-primary" />
            <div>
              <p className="font-semibold text-foreground">
                {isVi ? "Ưu tiên 2: AI Agent của bạn (BYOK)" : "Priority 2: Your BYOK Agent"}
              </p>
              <p className="mt-0.5 text-text-secondary">
                {isVi
                  ? "Dùng cho tác vụ chuyên sâu hoặc khi Ollama tắt — không trừ lượt hệ thống."
                  : "Used for deep tasks or when local Ollama is offline — 0 system quota used."}
              </p>
            </div>
          </div>
          <div className="flex items-start gap-2 rounded-lg border border-border bg-surface p-3">
            <ShieldCheck className="mt-0.5 h-4 w-4 shrink-0 text-ai-accent" />
            <div>
              <p className="font-semibold text-foreground">
                {isVi ? "Ưu tiên 3: AI Hệ thống CareerOS" : "Priority 3: CareerOS System AI"}
              </p>
              <p className="mt-0.5 text-text-secondary">
                {isVi
                  ? "Tự động dự phòng nếu bạn không thiết lập cấu hình riêng."
                  : "Automatic fallback whenever personal config is not set."}
              </p>
            </div>
          </div>
        </CardContent>
      </Card>

      {/* Main Dynamic BYOK Configuration Form */}
      <Card>
        <CardHeader className="flex flex-row flex-wrap items-center justify-between gap-2 pb-3">
          <CardTitle className="text-base">
            {isVi ? "Thiết lập kết nối AI Agent cá nhân" : "Personal AI Agent Connection"}
          </CardTitle>
          <div className="flex flex-wrap items-center gap-2">
            {cfg?.configured ? (
              <Badge
                variant={
                  cfg.last_verify_status === "verified"
                    ? "success"
                    : cfg.last_verify_status === "failed"
                      ? "error"
                      : "warning"
                }
                className="gap-1"
              >
                {cfg.last_verify_status === "verified" ? (
                  <CheckCircle2 className="h-3 w-3" />
                ) : cfg.last_verify_status === "failed" ? (
                  <XCircle className="h-3 w-3" />
                ) : null}
                {cfg.last_verify_status === "verified"
                  ? isVi
                    ? "Đã xác thực kết nối"
                    : "Verified"
                  : cfg.last_verify_status === "failed"
                    ? isVi
                      ? "Kết nối thất bại"
                      : "Failed"
                    : isVi
                      ? "Chưa kiểm tra"
                      : "Unverified"}
              </Badge>
            ) : (
              <Badge variant="outline">
                {isVi ? "Đang dùng AI Hệ thống" : "Using System AI"}
              </Badge>
            )}
          </div>
        </CardHeader>

        <CardContent className="space-y-4">
          <div className="grid gap-4 md:grid-cols-2">
            <div className="space-y-1.5">
              <Label htmlFor="byok-provider">
                {isVi ? "Nhà cung cấp AI Agent (Danh mục động)" : "AI Provider (Dynamic Catalog)"}
              </Label>
              <select
                id="byok-provider"
                value={providerCode}
                onChange={(e) => handleProviderChange(e.target.value)}
                className="h-10 w-full rounded-md border border-border bg-surface px-3 text-sm text-foreground"
              >
                {providers.map((p) => (
                  <option key={p.code} value={p.code}>
                    {p.name}
                  </option>
                ))}
              </select>
              {activeProvider ? (
                <p className="text-[11px] text-text-secondary">
                  {isVi ? activeProvider.description_vi : activeProvider.description_en}
                </p>
              ) : null}
            </div>

            <div className="space-y-1.5">
              <Label htmlFor="byok-model">
                {isVi ? "Mô hình (Model)" : "Model"}
              </Label>
              {activeProvider && activeProvider.models_json.length > 0 ? (
                <select
                  id="byok-model"
                  value={modelCode}
                  onChange={(e) => setModelCode(e.target.value)}
                  className="h-10 w-full rounded-md border border-border bg-surface px-3 text-sm text-foreground"
                >
                  {activeProvider.models_json.map((m) => (
                    <option key={m.id} value={m.id}>
                      {m.name} ({m.id})
                    </option>
                  ))}
                </select>
              ) : (
                <Input
                  id="byok-model"
                  value={modelCode}
                  onChange={(e) => setModelCode(e.target.value)}
                  placeholder="vd: qwen2.5:7b"
                />
              )}
            </div>
          </div>

          {activeProvider?.requires_api_key ? (
            <div className="space-y-1.5">
              <div className="flex flex-wrap items-center justify-between gap-2">
                <Label htmlFor="byok-apikey">
                  {isVi ? "API Key bảo mật" : "Secret API Key"}
                </Label>
                {activeProvider.docs_url ? (
                  <a
                    href={activeProvider.docs_url}
                    target="_blank"
                    rel="noopener noreferrer"
                    className="inline-flex items-center gap-1 text-xs font-medium text-primary hover:underline"
                  >
                    {isVi ? "Lấy API Key chính thức" : "Get official API key"}
                    <ExternalLink className="h-3 w-3" />
                  </a>
                ) : null}
              </div>
              <Input
                id="byok-apikey"
                type="password"
                autoComplete="new-password"
                value={apiKey}
                onChange={(e) => setApiKey(e.target.value)}
                placeholder={
                  cfg?.has_api_key && cfg.provider_code === providerCode
                    ? `${isVi ? "Đã lưu an toàn:" : "Saved securely:"} ${cfg.masked_key_preview} (${isVi ? "nhập mới nếu muốn thay đổi" : "enter new to replace"})`
                    : activeProvider.auth_header_hint ?? "Nhập API Key..."
                }
              />
            </div>
          ) : null}

          <div className="space-y-1.5">
            <Label htmlFor="byok-baseurl">
              {isVi
                ? "Endpoint Base URL tùy chỉnh (không bắt buộc)"
                : "Custom Base URL Override (optional)"}
            </Label>
            <Input
              id="byok-baseurl"
              value={baseUrlOverride}
              onChange={(e) => setBaseUrlOverride(e.target.value)}
              placeholder={activeProvider?.default_base_url ?? "http://localhost:11434"}
            />
          </div>

          <div className="flex flex-wrap items-center gap-5 pt-1 text-xs">
            <label className="flex cursor-pointer items-center gap-2 font-medium text-foreground">
              <input
                type="checkbox"
                checked={isEnabled}
                onChange={(e) => setIsEnabled(e.target.checked)}
                className="h-4 w-4 accent-primary"
              />
              {isVi ? "Kích hoạt sử dụng AI Agent cá nhân" : "Enable personal AI Agent"}
            </label>
            <label className="flex cursor-pointer items-center gap-2 font-medium text-foreground">
              <input
                type="checkbox"
                checked={preferLocal}
                onChange={(e) => setPreferLocal(e.target.checked)}
                className="h-4 w-4 accent-primary"
              />
              {isVi
                ? "Luôn ưu tiên Ollama Local (0 VNĐ) trước khi gọi AI cá nhân"
                : "Always prefer Local Ollama (0 cost) before calling personal AI"}
            </label>
          </div>

          {/* Security Assurance */}
          <div className="flex items-start gap-2 rounded-lg border border-success/30 bg-success/5 p-3 text-xs text-foreground">
            <ShieldCheck className="mt-0.5 h-4 w-4 shrink-0 text-success" />
            <span>
              {isVi
                ? "Bảo mật tuyệt đối: API Key của bạn được mã hóa bằng AES-256-GCM (AAD gắn chặt với user_id) và lưu thành file riêng biệt tách khỏi cơ sở dữ liệu. Hệ thống không bao giờ hiển thị lại khóa gốc hay ghi vào log."
                : "Strict Security: Your API key is encrypted with AES-256-GCM (AAD bound to your user_id) into an isolated per-user vault file. Raw keys are never logged or returned to any client."}
            </span>
          </div>

          <div className="flex flex-wrap items-center justify-between gap-2 pt-2">
            <div className="flex flex-wrap items-center gap-2">
              <Button
                type="button"
                disabled={saveMutation.isPending || !providerCode || !modelCode.trim()}
                onClick={() => saveMutation.mutate()}
              >
                {saveMutation.isPending ? (
                  <Loader2 className="mr-1.5 h-4 w-4 animate-spin" />
                ) : (
                  <KeyRound className="mr-1.5 h-4 w-4" />
                )}
                {isVi ? "Lưu cấu hình bảo mật" : "Save Encrypted Config"}
              </Button>
              {cfg?.configured ? (
                <Button
                  type="button"
                  variant="outline"
                  disabled={testMutation.isPending}
                  onClick={() => testMutation.mutate()}
                >
                  {testMutation.isPending ? (
                    <Loader2 className="mr-1.5 h-4 w-4 animate-spin" />
                  ) : (
                    <PlugZap className="mr-1.5 h-4 w-4" />
                  )}
                  {isVi ? "Kiểm tra kết nối" : "Test Connection"}
                </Button>
              ) : null}
            </div>

            {cfg?.configured ? (
              <Button
                type="button"
                variant="ghost"
                className="text-error hover:bg-error/10 hover:text-error"
                disabled={deleteMutation.isPending}
                onClick={() => deleteMutation.mutate()}
              >
                <Trash2 className="mr-1.5 h-4 w-4" />
                {isVi ? "Xóa cấu hình & Hủy khóa" : "Delete & Shred Key"}
              </Button>
            ) : null}
          </div>
        </CardContent>
      </Card>
    </div>
  );
}
