"use client";

import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import {
  CheckCircle2,
  Cloud,
  Cpu,
  HardDrive,
  Loader2,
  Plus,
  RefreshCw,
  Save,
  Server,
  WifiOff,
} from "lucide-react";
import { useState } from "react";
import { toast } from "sonner";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { apiRequest } from "@/lib/api-client";
import { useI18n } from "@/lib/i18n";

interface AIModelOption {
  id: string;
  name: string;
  context_window?: number;
  recommended_tier?: string;
}

interface AIProviderRow {
  id: string;
  code: string;
  name: string;
  provider_type: "local" | "cloud";
  protocol: string;
  default_base_url: string;
  requires_api_key: boolean;
  auth_header_hint: string | null;
  docs_url: string | null;
  models_json: AIModelOption[];
  is_enabled: boolean;
  sort_order: number;
}

interface AIFeatureRouteRow {
  id: string;
  feature_code: string;
  display_name_vi: string;
  display_name_en: string;
  routing_tier: "local_first" | "cloud_deep";
  local_model: string;
  cloud_provider_code: string;
  cloud_model: string;
  fallback_provider_code: string;
  fallback_model: string;
  timeout_seconds: number;
  is_enabled: boolean;
}

interface AdminAiRoutingOverview {
  ollama_status: {
    reachable: boolean;
    base_url: string;
    installed_models: string[];
    error: string | null;
  };
  providers: AIProviderRow[];
  feature_routes: AIFeatureRouteRow[];
}

export function AdminAiRoutingPanel({ canWrite }: { canWrite: boolean }) {
  const { isVi } = useI18n();
  const queryClient = useQueryClient();

  const overviewQuery = useQuery<AdminAiRoutingOverview>({
    queryKey: ["admin", "ai-routing", "overview"],
    queryFn: async () => {
      const res = await apiRequest<AdminAiRoutingOverview>("/admin/ai-routing/overview");
      return res.data;
    },
  });

  const [editingFeature, setEditingFeature] = useState<string | null>(null);
  const [draftTier, setDraftTier] = useState<"local_first" | "cloud_deep">("local_first");
  const [draftLocalModel, setDraftLocalModel] = useState("qwen2.5:7b");
  const [draftCloudProvider, setDraftCloudProvider] = useState("google");
  const [draftCloudModel, setDraftCloudModel] = useState("gemini-2.5-flash");
  const [draftFallbackProvider, setDraftFallbackProvider] = useState("anthropic");
  const [draftFallbackModel, setDraftFallbackModel] = useState("claude-sonnet-4-20250514");
  const [reason, setReason] = useState("");

  // Quick Add Provider form state
  const [addProviderOpen, setAddProviderOpen] = useState(false);
  const [newCode, setNewCode] = useState("");
  const [newName, setNewName] = useState("");
  const [newType, setNewType] = useState<"local" | "cloud">("cloud");
  const [newProtocol, setNewProtocol] = useState("openai_compatible");
  const [newBaseUrl, setNewBaseUrl] = useState("https://api.example.com/v1");
  const [newModelId, setNewModelId] = useState("");
  const [newProviderReason, setNewProviderReason] = useState("");

  const updateRouteMutation = useMutation({
    mutationFn: async (featureCode: string) => {
      const res = await apiRequest<AIFeatureRouteRow>(
        `/admin/ai-routing/features/${featureCode}`,
        {
          method: "PATCH",
          body: {
            routing_tier: draftTier,
            local_model: draftLocalModel.trim(),
            cloud_provider_code: draftCloudProvider,
            cloud_model: draftCloudModel.trim(),
            fallback_provider_code: draftFallbackProvider,
            fallback_model: draftFallbackModel.trim(),
            timeout_seconds: 60.0,
            is_enabled: true,
            reason: reason.trim(),
          },
        },
      );
      return res.data;
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["admin", "ai-routing", "overview"] });
      setEditingFeature(null);
      setReason("");
      toast.success(
        isVi
          ? "Đã cập nhật luật điều phối AI và ghi Audit Log."
          : "AI feature routing updated and audited.",
      );
    },
    onError: (err) => toast.error(err instanceof Error ? err.message : "Update failed"),
  });

  const upsertProviderMutation = useMutation({
    mutationFn: async (payload: {
      code: string;
      name: string;
      provider_type: "local" | "cloud";
      protocol: string;
      default_base_url: string;
      requires_api_key: boolean;
      models_json: AIModelOption[];
      is_enabled: boolean;
      sort_order: number;
      reason: string;
    }) => {
      const res = await apiRequest("/admin/ai-routing/providers", {
        method: "POST",
        body: payload,
      });
      return res.data;
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["admin", "ai-routing", "overview"] });
      queryClient.invalidateQueries({ queryKey: ["ai-config", "catalog"] });
      setAddProviderOpen(false);
      setNewCode("");
      setNewName("");
      setNewModelId("");
      setNewProviderReason("");
      toast.success(
        isVi
          ? "Đã cập nhật Danh mục AI Provider động vào cơ sở dữ liệu."
          : "Dynamic AI provider catalog updated.",
      );
    },
    onError: (err) => toast.error(err instanceof Error ? err.message : "Save failed"),
  });

  const data = overviewQuery.data;
  const providers = data?.providers ?? [];
  const routes = data?.feature_routes ?? [];
  const ollama = data?.ollama_status;
  const ollamaProvider = providers.find((p) => p.code === "ollama");
  const localModelChoices = Array.from(
    new Set([
      ...(ollama?.installed_models ?? []),
      ...(ollamaProvider?.models_json.map((m) => m.id) ?? []),
    ]),
  );

  function startEditRoute(r: AIFeatureRouteRow) {
    setEditingFeature(r.feature_code);
    setDraftTier(r.routing_tier);
    setDraftLocalModel(r.local_model);
    setDraftCloudProvider(r.cloud_provider_code);
    setDraftCloudModel(r.cloud_model);
    setDraftFallbackProvider(r.fallback_provider_code);
    setDraftFallbackModel(r.fallback_model);
    setReason("");
  }

  return (
    <div className="space-y-5">
      {/* Live Ollama Local Status Banner */}
      <Card className={ollama?.reachable ? "border-success/40 bg-success/5" : "border-warning/40 bg-warning/5"}>
        <CardContent className="flex flex-wrap items-center justify-between gap-3 p-4">
          <div className="space-y-1">
            <div className="flex flex-wrap items-center gap-2">
              {ollama?.reachable ? (
                <CheckCircle2 className="h-4 w-4 text-success" />
              ) : (
                <WifiOff className="h-4 w-4 text-warning" />
              )}
              <span className="text-sm font-semibold text-foreground">
                {isVi ? "Trạng thái Ollama Local AI (0 VNĐ/token)" : "Local Ollama AI Status (0 Cost)"}
              </span>
              <Badge variant={ollama?.reachable ? "success" : "warning"}>
                {ollama?.reachable
                  ? isVi
                    ? "Đang kết nối"
                    : "Online"
                  : isVi
                    ? "Chưa chạy / Không kết nối"
                    : "Offline"}
              </Badge>
            </div>
            <p className="font-mono text-xs text-text-secondary">
              Endpoint: {ollama?.base_url ?? "http://localhost:11434"}
              {ollama?.reachable && ollama.installed_models.length > 0
                ? ` · ${ollama.installed_models.length} models: ${ollama.installed_models.slice(0, 5).join(", ")}`
                : isVi
                  ? " · Khi Ollama tắt, hệ thống tự động chuyển sang BYOK người dùng → AI Hệ thống."
                  : " · When Ollama is offline, gateway seamlessly falls back to User BYOK → System Cloud."}
            </p>
          </div>
          <Button
            type="button"
            size="sm"
            variant="outline"
            disabled={overviewQuery.isFetching}
            onClick={() => void overviewQuery.refetch()}
          >
            <RefreshCw className={`mr-1.5 h-3.5 w-3.5 ${overviewQuery.isFetching ? "animate-spin" : ""}`} />
            {isVi ? "Quét lại Ollama" : "Probe Ollama"}
          </Button>
        </CardContent>
      </Card>

      {/* Feature Routing Matrix */}
      <Card>
        <CardHeader className="pb-3">
          <CardTitle className="flex items-center gap-2 text-base">
            <Cpu className="h-4 w-4 text-primary" />
            {isVi
              ? "Ma trận điều phối 14 tác vụ AI (Local Ollama vs Cloud chuyên sâu)"
              : "14-Feature Hybrid AI Routing Matrix (Local First vs Deep Cloud)"}
          </CardTitle>
          <p className="text-xs text-text-secondary">
            {isVi
              ? "local_first: Ưu tiên 1. Ollama Local (0 VNĐ) → 2. AI người dùng (BYOK) → 3. AI Hệ thống. cloud_deep: Ưu tiên 1. BYOK Cloud → 2. AI trả phí Hệ thống."
              : "local_first: 1. Local Ollama (0 cost) → 2. User BYOK → 3. System Cloud. cloud_deep: 1. User BYOK Cloud → 2. System Paid Cloud."}
          </p>
        </CardHeader>
        <CardContent>
          <div className="overflow-x-auto">
            <table className="w-full min-w-[740px] border-collapse text-left text-xs">
              <thead>
                <tr className="border-b border-border text-text-secondary">
                  <th className="py-2 pr-3 font-semibold">{isVi ? "Tác vụ AI" : "AI Feature"}</th>
                  <th className="py-2 pr-3 font-semibold">{isVi ? "Tầng ưu tiên" : "Routing Tier"}</th>
                  <th className="py-2 pr-3 font-semibold">{isVi ? "Model Ollama Local" : "Local Model"}</th>
                  <th className="py-2 pr-3 font-semibold">{isVi ? "Cloud Chính" : "Primary Cloud"}</th>
                  <th className="py-2 text-right font-semibold">{isVi ? "Thao tác" : "Action"}</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-border">
                {routes.map((row) => {
                  const isEditing = editingFeature === row.feature_code;
                  return (
                    <tr key={row.feature_code} className="align-top hover:bg-surface-muted/40">
                      <td className="py-2.5 pr-3">
                        <p className="font-semibold text-foreground">
                          {isVi ? row.display_name_vi : row.display_name_en}
                        </p>
                        <p className="font-mono text-[11px] text-text-muted">{row.feature_code}</p>
                      </td>
                      <td className="py-2.5 pr-3">
                        {isEditing ? (
                          <select
                            value={draftTier}
                            onChange={(e) =>
                              setDraftTier(e.target.value as "local_first" | "cloud_deep")
                            }
                            className="h-8 rounded border border-border bg-surface px-2 text-xs"
                          >
                            <option value="local_first">local_first (Ollama 0đ)</option>
                            <option value="cloud_deep">cloud_deep (Chuyên sâu)</option>
                          </select>
                        ) : row.routing_tier === "local_first" ? (
                          <Badge variant="success" className="gap-1 text-[10px]">
                            <HardDrive className="h-3 w-3" />
                            Ollama Local 0đ
                          </Badge>
                        ) : (
                          <Badge variant="ai" className="gap-1 text-[10px]">
                            <Cloud className="h-3 w-3" />
                            Cloud Chuyên sâu
                          </Badge>
                        )}
                      </td>
                      <td className="py-2.5 pr-3 font-mono text-[11px]">
                        {isEditing ? (
                          <select
                            value={draftLocalModel}
                            onChange={(e) => setDraftLocalModel(e.target.value)}
                            className="h-8 rounded border border-border bg-surface px-2 text-xs"
                          >
                            {localModelChoices.map((m) => (
                              <option key={m} value={m}>
                                {m}
                              </option>
                            ))}
                          </select>
                        ) : (
                          row.local_model
                        )}
                      </td>
                      <td className="py-2.5 pr-3 font-mono text-[11px]">
                        {isEditing ? (
                          <div className="space-y-1.5">
                            <div className="flex gap-1.5">
                              <select
                                value={draftCloudProvider}
                                onChange={(e) => setDraftCloudProvider(e.target.value)}
                                className="h-8 rounded border border-border bg-surface px-2 text-xs"
                              >
                                {providers
                                  .filter((p) => p.provider_type === "cloud")
                                  .map((p) => (
                                    <option key={p.code} value={p.code}>
                                      {p.code}
                                    </option>
                                  ))}
                              </select>
                              <Input
                                value={draftCloudModel}
                                onChange={(e) => setDraftCloudModel(e.target.value)}
                                className="h-8 text-xs"
                              />
                            </div>
                            <Input
                              value={reason}
                              onChange={(e) => setReason(e.target.value)}
                              placeholder={
                                isVi
                                  ? "Lý do thay đổi (Audit Log, >= 5 ký tự)..."
                                  : "Audit reason (>= 5 chars)..."
                              }
                              className="h-8 text-xs"
                            />
                          </div>
                        ) : (
                          <span>
                            {row.cloud_provider_code} / {row.cloud_model}
                          </span>
                        )}
                      </td>
                      <td className="py-2.5 text-right">
                        {canWrite ? (
                          isEditing ? (
                            <div className="inline-flex gap-1">
                              <Button
                                type="button"
                                size="sm"
                                className="h-7 px-2 text-[11px]"
                                disabled={
                                  updateRouteMutation.isPending || reason.trim().length < 5
                                }
                                onClick={() => updateRouteMutation.mutate(row.feature_code)}
                              >
                                {updateRouteMutation.isPending ? (
                                  <Loader2 className="h-3 w-3 animate-spin" />
                                ) : (
                                  <Save className="mr-1 h-3 w-3" />
                                )}
                                {isVi ? "Lưu" : "Save"}
                              </Button>
                              <Button
                                type="button"
                                size="sm"
                                variant="ghost"
                                className="h-7 px-2 text-[11px]"
                                onClick={() => setEditingFeature(null)}
                              >
                                {isVi ? "Hủy" : "Cancel"}
                              </Button>
                            </div>
                          ) : (
                            <Button
                              type="button"
                              size="sm"
                              variant="outline"
                              className="h-7 px-2.5 text-[11px]"
                              onClick={() => startEditRoute(row)}
                            >
                              {isVi ? "Cấu hình" : "Edit"}
                            </Button>
                          )
                        ) : null}
                      </td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </div>
        </CardContent>
      </Card>

      {/* Dynamic AI Provider Catalog (Database-Backed) */}
      <Card>
        <CardHeader className="flex flex-row flex-wrap items-center justify-between gap-2 pb-3">
          <div>
            <CardTitle className="flex items-center gap-2 text-base">
              <Server className="h-4 w-4 text-primary" />
              {isVi
                ? `Danh mục AI Providers & Models động trong DB (${providers.length})`
                : `Dynamic Database AI Provider Catalog (${providers.length})`}
            </CardTitle>
            <p className="text-xs text-text-secondary">
              {isVi
                ? "Dữ liệu này được đồng bộ trực tiếp sang trang Cấu hình AI cá nhân (BYOK) của người dùng — không hardcode tĩnh trên giao diện."
                : "Synced directly to the User BYOK AI Configuration screen — zero static UI hardcoding."}
            </p>
          </div>
          {canWrite ? (
            <Button
              type="button"
              size="sm"
              variant="outline"
              onClick={() => setAddProviderOpen((v) => !v)}
            >
              <Plus className="mr-1.5 h-3.5 w-3.5" />
              {isVi ? "Thêm AI Provider" : "Add AI Provider"}
            </Button>
          ) : null}
        </CardHeader>
        <CardContent className="space-y-4">
          {addProviderOpen ? (
            <div className="space-y-3 rounded-xl border border-primary/30 bg-primary-soft/20 p-4">
              <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-3">
                <Input
                  value={newCode}
                  onChange={(e) => setNewCode(e.target.value)}
                  placeholder="code (vd: together_ai)"
                />
                <Input
                  value={newName}
                  onChange={(e) => setNewName(e.target.value)}
                  placeholder="Tên hiển thị (vd: Together AI)"
                />
                <select
                  value={newType}
                  onChange={(e) => setNewType(e.target.value as "local" | "cloud")}
                  className="h-10 rounded-md border border-border bg-surface px-3 text-sm"
                >
                  <option value="cloud">Cloud API</option>
                  <option value="local">Local Server</option>
                </select>
                <select
                  value={newProtocol}
                  onChange={(e) => setNewProtocol(e.target.value)}
                  className="h-10 rounded-md border border-border bg-surface px-3 text-sm"
                >
                  <option value="openai_compatible">openai_compatible</option>
                  <option value="ollama_native">ollama_native</option>
                  <option value="google_gemini">google_gemini</option>
                  <option value="anthropic_messages">anthropic_messages</option>
                </select>
                <Input
                  value={newBaseUrl}
                  onChange={(e) => setNewBaseUrl(e.target.value)}
                  placeholder="Base URL (https://...)"
                />
                <Input
                  value={newModelId}
                  onChange={(e) => setNewModelId(e.target.value)}
                  placeholder="Model mặc định (vd: meta-llama/Llama-3.3-70B)"
                />
              </div>
              <div className="flex flex-wrap items-center gap-2">
                <Input
                  value={newProviderReason}
                  onChange={(e) => setNewProviderReason(e.target.value)}
                  placeholder={isVi ? "Lý do thêm vào danh mục (Audit Log)..." : "Audit reason..."}
                  className="flex-1"
                />
                <Button
                  type="button"
                  size="sm"
                  disabled={
                    upsertProviderMutation.isPending ||
                    newCode.trim().length < 2 ||
                    newName.trim().length < 2 ||
                    newProviderReason.trim().length < 5
                  }
                  onClick={() =>
                    upsertProviderMutation.mutate({
                      code: newCode.trim().toLowerCase(),
                      name: newName.trim(),
                      provider_type: newType,
                      protocol: newProtocol,
                      default_base_url: newBaseUrl.trim(),
                      requires_api_key: newType === "cloud",
                      models_json: newModelId.trim()
                        ? [
                            {
                              id: newModelId.trim(),
                              name: newModelId.trim(),
                              context_window: 128000,
                              recommended_tier: newType === "local" ? "local_first" : "cloud_deep",
                            },
                          ]
                        : [],
                      is_enabled: true,
                      sort_order: 50,
                      reason: newProviderReason.trim(),
                    })
                  }
                >
                  {isVi ? "Lưu vào DB" : "Save to DB"}
                </Button>
              </div>
            </div>
          ) : null}

          <div className="grid gap-3 md:grid-cols-2">
            {providers.map((p) => (
              <div
                key={p.code}
                className="flex flex-col justify-between gap-2 rounded-xl border border-border p-3.5 text-xs"
              >
                <div className="space-y-1">
                  <div className="flex flex-wrap items-center justify-between gap-2">
                    <span className="font-semibold text-foreground">{p.name}</span>
                    <div className="flex items-center gap-1.5">
                      <Badge variant={p.provider_type === "local" ? "success" : "outline"} className="text-[10px]">
                        {p.provider_type} · {p.protocol}
                      </Badge>
                      <Badge variant={p.is_enabled ? "default" : "outline"} className="text-[10px]">
                        {p.is_enabled ? (isVi ? "Bật" : "On") : isVi ? "Tắt" : "Off"}
                      </Badge>
                    </div>
                  </div>
                  <p className="truncate font-mono text-[11px] text-text-muted">{p.default_base_url}</p>
                  <div className="flex flex-wrap gap-1 pt-1">
                    {p.models_json.slice(0, 4).map((m) => (
                      <Badge key={m.id} variant="outline" className="font-mono text-[10px]">
                        {m.id}
                      </Badge>
                    ))}
                  </div>
                </div>
                {canWrite ? (
                  <div className="flex justify-end pt-1">
                    <Button
                      type="button"
                      size="sm"
                      variant="ghost"
                      className="h-7 px-2 text-[11px]"
                      disabled={upsertProviderMutation.isPending}
                      onClick={() =>
                        upsertProviderMutation.mutate({
                          code: p.code,
                          name: p.name,
                          provider_type: p.provider_type,
                          protocol: p.protocol,
                          default_base_url: p.default_base_url,
                          requires_api_key: p.requires_api_key,
                          models_json: p.models_json,
                          is_enabled: !p.is_enabled,
                          sort_order: p.sort_order,
                          reason: `${p.is_enabled ? "Disable" : "Enable"} AI provider ${p.code} via Control Panel`,
                        })
                      }
                    >
                      {p.is_enabled
                        ? isVi
                          ? "Tạm tắt"
                          : "Disable"
                        : isVi
                          ? "Bật lại"
                          : "Enable"}
                    </Button>
                  </div>
                ) : null}
              </div>
            ))}
          </div>
        </CardContent>
      </Card>
    </div>
  );
}
