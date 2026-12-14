"use client";

import { AlertTriangle, CheckCircle2, Clock, Cpu, DollarSign, Users } from "lucide-react";
import { Alert } from "@/components/ui/alert";
import { Badge } from "@/components/ui/badge";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Skeleton } from "@/components/ui/skeleton";
import { getAdminDict, useI18n } from "@/lib/i18n";
import { useAdminDashboardQuery } from "../hooks";

export function AdminDashboardView() {
  const { locale, isVi } = useI18n();
  const t = getAdminDict(locale).dashboard;
  const query = useAdminDashboardQuery(true);

  if (query.isLoading) {
    return (
      <div className="space-y-4">
        <Skeleton className="h-16 w-full" />
        <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
          <Skeleton className="h-24 w-full" />
          <Skeleton className="h-24 w-full" />
          <Skeleton className="h-24 w-full" />
          <Skeleton className="h-24 w-full" />
        </div>
      </div>
    );
  }

  if (query.isError || !query.data) {
    return <Alert variant="error">{t.noData}</Alert>;
  }

  const d = query.data;
  const kpis = [
    { label: t.kpiUsers, value: d.total_users.toLocaleString(), icon: Users },
    { label: t.kpiActive30d, value: d.active_users_30d.toLocaleString(), icon: Users },
    {
      label: t.kpiRevenue,
      value: `${d.net_revenue_vnd.toLocaleString("vi-VN")} ₫`,
      icon: DollarSign,
    },
    { label: t.kpiPendingPayments, value: String(d.pending_payments_count), icon: Clock },
    { label: t.kpiAiCost, value: `$${d.ai_cost_month_usd.toFixed(4)}`, icon: Cpu },
    { label: t.kpiAiRequests, value: d.ai_requests_month.toLocaleString(), icon: Cpu },
    { label: t.kpiErrors24h, value: String(d.system_errors_24h), icon: AlertTriangle },
  ];

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-foreground">{t.title}</h1>
        <p className="mt-1 text-sm text-text-secondary">{t.subtitle}</p>
      </div>

      <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
        {kpis.map((item) => {
          const Icon = item.icon;
          return (
            <Card key={item.label}>
              <CardContent className="flex items-start justify-between gap-2 p-4">
                <div className="min-w-0">
                  <p className="text-xs font-medium text-text-secondary">{item.label}</p>
                  <p className="mt-1.5 font-mono text-xl font-bold text-foreground">{item.value}</p>
                </div>
                <span className="flex h-8 w-8 shrink-0 items-center justify-center rounded-lg bg-primary-soft text-primary">
                  <Icon className="h-4 w-4" />
                </span>
              </CardContent>
            </Card>
          );
        })}
      </div>

      <div className="grid gap-5 lg:grid-cols-2">
        <Card>
          <CardHeader>
            <CardTitle className="text-base">{t.tiersTitle}</CardTitle>
          </CardHeader>
          <CardContent className="flex flex-wrap gap-2">
            {Object.keys(d.subscriptions_by_tier).length === 0 ? (
              <p className="text-sm text-text-secondary">{t.noData}</p>
            ) : (
              Object.entries(d.subscriptions_by_tier).map(([tier, count]) => (
                <Badge key={tier} variant="outline" className="gap-2 px-3 py-1.5 font-mono text-xs">
                  <span>{tier}</span>
                  <span className="font-bold text-primary">{count}</span>
                </Badge>
              ))
            )}
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <CardTitle className="text-base">{t.alertsTitle}</CardTitle>
          </CardHeader>
          <CardContent className="space-y-2.5">
            {d.operational_alerts.length === 0 ? (
              <div className="flex items-center gap-2 text-sm text-success">
                <CheckCircle2 className="h-4 w-4 shrink-0" />
                <span>{t.noAlerts}</span>
              </div>
            ) : (
              d.operational_alerts.map((alert) => (
                <Alert
                  key={alert.code}
                  variant={alert.severity === "critical" ? "error" : "warning"}
                >
                  {isVi ? alert.message_vi : alert.message_en}
                </Alert>
              ))
            )}
          </CardContent>
        </Card>
      </div>
    </div>
  );
}
