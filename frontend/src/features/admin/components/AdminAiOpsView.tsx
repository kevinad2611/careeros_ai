"use client";

import { AlertTriangle, CheckCircle2, Cpu, Gauge, RefreshCw, ShieldAlert } from "lucide-react";
import { useState } from "react";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Skeleton } from "@/components/ui/skeleton";
import { useI18n } from "@/lib/i18n";
import { useAdminAiOpsQuery, useAdminPermissionsQuery } from "../hooks";
import { AdminAiRoutingPanel } from "./AdminAiRoutingPanel";

function currentMonthIso(): string {
  const now = new Date();
  return `${now.getUTCFullYear()}-${String(now.getUTCMonth() + 1).padStart(2, "0")}`;
}

export function AdminAiOpsView() {
  const { locale } = useI18n();
  const isVi = locale === "vi";
  const [month, setMonth] = useState<string>(currentMonthIso());
  const [activeTab, setActiveTab] = useState<"routing" | "finops">("routing");
  const permsQuery = useAdminPermissionsQuery();
  const canRead = Boolean(permsQuery.data?.permissions.includes("ai_governance:read"));
  const canWrite = Boolean(permsQuery.data?.permissions.includes("ai_governance:write"));
  const aiOpsQuery = useAdminAiOpsQuery(canRead, month);

  if (!canRead) {
    return (
      <Card>
        <CardContent className="p-6 text-sm text-text-secondary">
          {isVi
            ? "Tài khoản của bạn chưa có quyền ai_governance:read để xem AI FinOps."
            : "Your account does not have ai_governance:read permission."}
        </CardContent>
      </Card>
    );
  }

  const data = aiOpsQuery.data;

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h1 className="flex items-center gap-2 text-2xl font-bold text-foreground">
            <Cpu className="h-6 w-6 text-primary" />
            {isVi ? "Vận hành AI & FinOps" : "AI Operations & FinOps"}
          </h1>
          <p className="text-sm text-text-secondary">
            {isVi
              ? "Theo dõi lượt gọi AI, token, chi phí theo mô hình/tính năng, độ trễ, tỉ lệ lỗi/fallback và cảnh báo 20% / 25% doanh thu."
              : "Track AI requests, tokens, cost by model/feature, latency, error/fallback rates, and 20% / 25% revenue alerts."}
          </p>
        </div>
        <div className="flex items-center gap-2">
          <Input
            type="month"
            aria-label={isVi ? "Chọn tháng đối soát" : "Select billing month"}
            value={month}
            onChange={(e) => setMonth(e.target.value)}
            className="w-40"
          />
          <Button
            size="sm"
            variant="outline"
            onClick={() => void aiOpsQuery.refetch()}
            disabled={aiOpsQuery.isFetching}
          >
            <RefreshCw className="mr-1.5 h-3.5 w-3.5" />
            {isVi ? "Làm mới" : "Refresh"}
          </Button>
        </div>
      </div>

      <div className="flex flex-wrap items-center gap-2 border-b border-border pb-2">
        <Button
          type="button"
          size="sm"
          variant={activeTab === "routing" ? "default" : "outline"}
          onClick={() => setActiveTab("routing")}
        >
          {isVi ? "Điều phối Ollama Local & Danh mục AI" : "Hybrid Ollama Routing & Catalog"}
        </Button>
        <Button
          type="button"
          size="sm"
          variant={activeTab === "finops" ? "default" : "outline"}
          onClick={() => setActiveTab("finops")}
        >
          {isVi ? "Giám sát Chi phí (FinOps)" : "Cost & Latency (FinOps)"}
        </Button>
      </div>

      {activeTab === "routing" ? (
        <AdminAiRoutingPanel canWrite={canWrite} />
      ) : aiOpsQuery.isLoading ? (
        <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
          <Skeleton className="h-28" />
          <Skeleton className="h-28" />
          <Skeleton className="h-28" />
          <Skeleton className="h-28" />
        </div>
      ) : data ? (
        <>
          {/* E3: AI Cost Alerts (20% warning / 25% escalation — never auto-changes price or cuts entitlements) */}
          <div className="space-y-2">
            {data.cost_alerts.map((alert) => {
              const style =
                alert.level === "escalation"
                  ? "border-error/40 bg-error/10 text-error"
                  : alert.level === "warning"
                    ? "border-warning/40 bg-warning/10 text-warning"
                    : "border-success/40 bg-success/10 text-success";
              const Icon =
                alert.level === "escalation"
                  ? ShieldAlert
                  : alert.level === "warning"
                    ? AlertTriangle
                    : CheckCircle2;
              return (
                <div
                  key={`${alert.level}-${alert.threshold_pct}`}
                  role="status"
                  className={`flex items-start gap-2.5 rounded-lg border px-4 py-3 text-sm ${style}`}
                >
                  <Icon className="mt-0.5 h-4 w-4 shrink-0" />
                  <div className="space-y-1">
                    <p className="font-medium">{isVi ? alert.message_vi : alert.message_en}</p>
                    <p className="text-xs opacity-80">
                      {isVi
                        ? `Chi phí AI: ${data.total_cost_vnd.toLocaleString("vi-VN")} VNĐ (~$${data.total_cost_usd.toFixed(4)}) / Doanh thu xác nhận: ${data.confirmed_revenue_vnd.toLocaleString("vi-VN")} VNĐ (${data.cost_to_revenue_pct.toFixed(2)}%)`
                        : `AI Cost: ${data.total_cost_vnd.toLocaleString("en-US")} VND (~$${data.total_cost_usd.toFixed(4)}) / Confirmed Revenue: ${data.confirmed_revenue_vnd.toLocaleString("en-US")} VND (${data.cost_to_revenue_pct.toFixed(2)}%)`}
                    </p>
                  </div>
                </div>
              );
            })}
          </div>

          {/* KPI Grid */}
          <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
            <Card>
              <CardHeader className="pb-2">
                <CardTitle className="text-xs font-medium text-text-secondary">
                  {isVi ? "Tổng lượt gọi AI" : "Total AI Requests"}
                </CardTitle>
              </CardHeader>
              <CardContent>
                <div className="text-2xl font-bold text-foreground">
                  {data.total_requests.toLocaleString()}
                </div>
                <p className="mt-1 text-xs text-text-secondary">
                  {isVi
                    ? `Thành công: ${data.succeeded_requests} · Lỗi: ${data.failed_requests}`
                    : `Succeeded: ${data.succeeded_requests} · Failed: ${data.failed_requests}`}
                </p>
              </CardContent>
            </Card>

            <Card>
              <CardHeader className="pb-2">
                <CardTitle className="text-xs font-medium text-text-secondary">
                  {isVi ? "Tổng Token & Chi phí" : "Total Tokens & Cost"}
                </CardTitle>
              </CardHeader>
              <CardContent>
                <div className="text-2xl font-bold text-foreground">
                  ${data.total_cost_usd.toFixed(4)}
                </div>
                <p className="mt-1 text-xs text-text-secondary">
                  {data.total_tokens.toLocaleString()} tokens ·{" "}
                  {data.total_cost_vnd.toLocaleString()} VNĐ
                </p>
              </CardContent>
            </Card>

            <Card>
              <CardHeader className="pb-2">
                <CardTitle className="text-xs font-medium text-text-secondary">
                  {isVi ? "Chi phí / Request & User" : "Cost / Request & User"}
                </CardTitle>
              </CardHeader>
              <CardContent>
                <div className="text-2xl font-bold text-foreground">
                  ${data.cost_per_request_usd.toFixed(5)}
                </div>
                <p className="mt-1 text-xs text-text-secondary">
                  {isVi
                    ? `$${data.cost_per_user_usd.toFixed(4)} / user (${data.active_ai_users} user)`
                    : `$${data.cost_per_user_usd.toFixed(4)} / user (${data.active_ai_users} users)`}
                </p>
              </CardContent>
            </Card>

            <Card>
              <CardHeader className="pb-2">
                <CardTitle className="flex items-center gap-1.5 text-xs font-medium text-text-secondary">
                  <Gauge className="h-3.5 w-3.5" />
                  {isVi ? "Độ trễ, Lỗi & Fallback" : "Latency, Error & Fallback"}
                </CardTitle>
              </CardHeader>
              <CardContent>
                <div className="text-2xl font-bold text-foreground">
                  {data.avg_latency_ms}ms{" "}
                  <span className="text-sm font-normal text-text-secondary">
                    (p95: {data.p95_latency_ms}ms)
                  </span>
                </div>
                <p className="mt-1 text-xs text-text-secondary">
                  {isVi
                    ? `Lỗi: ${data.error_rate_pct}% · Fallback: ${data.fallback_rate_pct}%`
                    : `Error: ${data.error_rate_pct}% · Fallback: ${data.fallback_rate_pct}%`}
                </p>
              </CardContent>
            </Card>
          </div>

          {/* Breakdown by Model */}
          <Card>
            <CardHeader>
              <CardTitle className="text-base">
                {isVi ? "Phân bổ theo Mô hình (Model)" : "Breakdown by Model"}
              </CardTitle>
            </CardHeader>
            <CardContent className="overflow-x-auto">
              {data.by_model.length === 0 ? (
                <p className="text-sm text-text-secondary">
                  {isVi
                    ? "Chưa có dữ liệu gọi AI trong tháng này."
                    : "No AI usage records for this billing month."}
                </p>
              ) : (
                <table className="w-full text-left text-sm">
                  <thead>
                    <tr className="border-b border-border text-xs text-text-secondary">
                      <th className="py-2 pr-4">{isVi ? "Nhà cung cấp / Mô hình" : "Provider / Model"}</th>
                      <th className="py-2 pr-4">Requests</th>
                      <th className="py-2 pr-4">Tokens</th>
                      <th className="py-2 pr-4">{isVi ? "Chi phí (USD)" : "Cost (USD)"}</th>
                      <th className="py-2 pr-4">{isVi ? "Độ trễ TB" : "Avg Latency"}</th>
                      <th className="py-2 pr-4">{isVi ? "Tỉ lệ lỗi" : "Error Rate"}</th>
                      <th className="py-2">{isVi ? "Fallback" : "Fallback"}</th>
                    </tr>
                  </thead>
                  <tbody>
                    {data.by_model.map((m) => (
                      <tr key={`${m.provider}-${m.model}`} className="border-b border-border/60">
                        <td className="py-2.5 pr-4 font-mono text-xs">
                          <Badge variant="outline" className="mr-1.5">
                            {m.provider}
                          </Badge>
                          {m.model}
                        </td>
                        <td className="py-2.5 pr-4">{m.requests.toLocaleString()}</td>
                        <td className="py-2.5 pr-4">{m.tokens.toLocaleString()}</td>
                        <td className="py-2.5 pr-4 font-medium">${m.cost_usd.toFixed(5)}</td>
                        <td className="py-2.5 pr-4">{m.avg_latency_ms}ms</td>
                        <td className="py-2.5 pr-4">{m.error_rate_pct}%</td>
                        <td className="py-2.5">{m.fallback_rate_pct}%</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              )}
            </CardContent>
          </Card>

          {/* Breakdown by Feature */}
          <Card>
            <CardHeader>
              <CardTitle className="text-base">
                {isVi ? "Phân bổ theo Tính năng (Feature)" : "Breakdown by Feature"}
              </CardTitle>
            </CardHeader>
            <CardContent className="overflow-x-auto">
              {data.by_feature.length === 0 ? (
                <p className="text-sm text-text-secondary">
                  {isVi
                    ? "Chưa có dữ liệu tính năng AI trong tháng này."
                    : "No AI feature breakdown for this billing month."}
                </p>
              ) : (
                <table className="w-full text-left text-sm">
                  <thead>
                    <tr className="border-b border-border text-xs text-text-secondary">
                      <th className="py-2 pr-4">{isVi ? "Tính năng" : "Feature"}</th>
                      <th className="py-2 pr-4">Requests</th>
                      <th className="py-2 pr-4">Tokens</th>
                      <th className="py-2 pr-4">{isVi ? "Tổng chi phí" : "Total Cost"}</th>
                      <th className="py-2 pr-4">{isVi ? "Chi phí / Request" : "Cost / Req"}</th>
                      <th className="py-2 pr-4">{isVi ? "Độ trễ TB" : "Avg Latency"}</th>
                      <th className="py-2">{isVi ? "Tỉ lệ lỗi" : "Error Rate"}</th>
                    </tr>
                  </thead>
                  <tbody>
                    {data.by_feature.map((f) => (
                      <tr key={f.feature} className="border-b border-border/60">
                        <td className="py-2.5 pr-4 font-mono text-xs">{f.feature}</td>
                        <td className="py-2.5 pr-4">{f.requests.toLocaleString()}</td>
                        <td className="py-2.5 pr-4">{f.tokens.toLocaleString()}</td>
                        <td className="py-2.5 pr-4 font-medium">${f.cost_usd.toFixed(5)}</td>
                        <td className="py-2.5 pr-4">${f.cost_per_request_usd.toFixed(5)}</td>
                        <td className="py-2.5 pr-4">{f.avg_latency_ms}ms</td>
                        <td className="py-2.5">{f.error_rate_pct}%</td>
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
