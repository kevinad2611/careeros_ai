"use client";

import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { Building2, Factory, Loader2, MapPin, Plus, RefreshCw, Upload } from "lucide-react";
import { useState } from "react";
import { toast } from "sonner";
import {
  useVnIndustrialZonesQuery,
  useVnProvincesQuery,
  useVnWardsQuery,
} from "@/components/shared/VnAddressSelector";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Skeleton } from "@/components/ui/skeleton";
import { apiRequest } from "@/lib/api-client";
import { useI18n } from "@/lib/i18n";

interface LocationAdminSummary {
  provinces_count: number;
  wards_count: number;
  industrial_zones_count: number;
  policy_effective_date: string;
  resolution: string;
}

export function AdminLocationsView() {
  const { locale } = useI18n();
  const isVi = locale === "vi";
  const queryClient = useQueryClient();

  const [selectedProvince, setSelectedProvince] = useState("79");
  const [wardCode, setWardCode] = useState("");
  const [wardName, setWardName] = useState("");
  const [wardType, setWardType] = useState<"phuong" | "xa" | "dac_khu">("phuong");
  const [wardLegacy, setWardLegacy] = useState("");

  const [kcnCode, setKcnCode] = useState("");
  const [kcnName, setKcnName] = useState("");
  const [kcnType, setKcnType] = useState<"kcn" | "kcx" | "khu_cnc" | "cum_cn">("kcn");

  const summaryQuery = useQuery({
    queryKey: ["admin", "locations", "summary"],
    queryFn: async () => {
      const res = await apiRequest<LocationAdminSummary>("/locations/admin/summary");
      return res.data;
    },
  });
  const provincesQuery = useVnProvincesQuery();
  const wardsQuery = useVnWardsQuery(selectedProvince);
  const zonesQuery = useVnIndustrialZonesQuery(selectedProvince);

  const addWardMutation = useMutation({
    mutationFn: async () => {
      const res = await apiRequest("/locations/admin/wards", {
        method: "POST",
        body: {
          code: wardCode.trim(),
          province_code: selectedProvince,
          name: wardName.trim(),
          unit_type: wardType,
          legacy_names: wardLegacy
            .split(",")
            .map((s) => s.trim())
            .filter(Boolean),
        },
      });
      return res.data;
    },
    onSuccess: () => {
      setWardCode("");
      setWardName("");
      setWardLegacy("");
      queryClient.invalidateQueries({ queryKey: ["vn-locations"] });
      queryClient.invalidateQueries({ queryKey: ["admin", "locations", "summary"] });
      toast.success(isVi ? "Đã thêm/cập nhật Xã/Phường/Đặc khu." : "Ward saved.");
    },
    onError: (err: Error) => toast.error(err.message),
  });

  const addKcnMutation = useMutation({
    mutationFn: async () => {
      const res = await apiRequest("/locations/admin/industrial-zones", {
        method: "POST",
        body: {
          code: kcnCode.trim(),
          name: kcnName.trim(),
          province_code: selectedProvince,
          zone_type: kcnType,
        },
      });
      return res.data;
    },
    onSuccess: () => {
      setKcnCode("");
      setKcnName("");
      queryClient.invalidateQueries({ queryKey: ["vn-locations"] });
      queryClient.invalidateQueries({ queryKey: ["admin", "locations", "summary"] });
      toast.success(isVi ? "Đã thêm/cập nhật Khu công nghiệp." : "Industrial zone saved.");
    },
    onError: (err: Error) => toast.error(err.message),
  });

  if (summaryQuery.isLoading) {
    return (
      <div className="space-y-4">
        <Skeleton className="h-12 w-full" />
        <Skeleton className="h-72 w-full" />
      </div>
    );
  }

  const summary = summaryQuery.data;
  const provinces = provincesQuery.data ?? [];
  const wards = wardsQuery.data ?? [];
  const zones = zonesQuery.data ?? [];

  return (
    <div className="space-y-6">
      <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
        <div>
          <div className="flex flex-wrap items-center gap-2">
            <h1 className="text-xl font-bold tracking-tight text-foreground sm:text-2xl">
              {isVi ? "Địa giới Hành chính 2 cấp & KCN" : "Vietnam 2-Tier Locations & KCN"}
            </h1>
            <Badge variant="ai">01/07/2025 · NQ 202/2025/QH15</Badge>
          </div>
          <p className="mt-1 text-sm text-text-secondary">
            {summary?.resolution ??
              "Quản trị Master Data 34 Tỉnh/Thành mới → Xã/Phường/Đặc khu & Khu công nghiệp trọng điểm."}
          </p>
        </div>
        <Button
          type="button"
          size="sm"
          variant="outline"
          onClick={() => {
            summaryQuery.refetch();
            provincesQuery.refetch();
            wardsQuery.refetch();
            zonesQuery.refetch();
          }}
        >
          <RefreshCw className="mr-1.5 h-3.5 w-3.5" />
          {isVi ? "Làm mới" : "Refresh"}
        </Button>
      </div>

      {/* KPIs */}
      <div className="grid gap-4 sm:grid-cols-3">
        <Card>
          <CardContent className="p-4">
            <div className="flex items-center justify-between text-xs text-text-muted">
              <span>{isVi ? "Tỉnh / Thành phố (Cấp 1)" : "Provinces / Cities"}</span>
              <MapPin className="h-4 w-4 text-primary" />
            </div>
            <p className="mt-2 text-2xl font-bold text-foreground">
              {summary?.provinces_count ?? 34}
            </p>
            <p className="text-xs text-text-secondary">
              {isVi ? "6 TP trực thuộc TW · 28 Tỉnh" : "6 Municipalities · 28 Provinces"}
            </p>
          </CardContent>
        </Card>

        <Card>
          <CardContent className="p-4">
            <div className="flex items-center justify-between text-xs text-text-muted">
              <span>{isVi ? "Xã / Phường / Đặc khu (Cấp 2)" : "Wards / Communes"}</span>
              <Building2 className="h-4 w-4 text-primary" />
            </div>
            <p className="mt-2 text-2xl font-bold text-foreground">
              {summary?.wards_count ?? 0}
            </p>
            <p className="text-xs text-text-secondary">
              {isVi ? "Hỗ trợ Bulk Import JSON đủ 3.321 đơn vị" : "Supports Bulk JSON Import up to 3,321 units"}
            </p>
          </CardContent>
        </Card>

        <Card>
          <CardContent className="p-4">
            <div className="flex items-center justify-between text-xs text-text-muted">
              <span>{isVi ? "Khu công nghiệp / KCX / KCNC" : "Industrial Zones"}</span>
              <Factory className="h-4 w-4 text-primary" />
            </div>
            <p className="mt-2 text-2xl font-bold text-foreground">
              {summary?.industrial_zones_count ?? 0}
            </p>
            <p className="text-xs text-text-secondary">
              {isVi ? "Phục vụ lọc ứng viên quanh nhà máy" : "Used for local factory radius matching"}
            </p>
          </CardContent>
        </Card>
      </div>

      {/* Province filter + 2-column management */}
      <Card>
        <CardHeader className="flex flex-col gap-3 pb-3 sm:flex-row sm:items-center sm:justify-between">
          <CardTitle className="text-base">
            {isVi ? "Tra cứu & Bổ sung theo Tỉnh / Thành phố" : "Manage by Province"}
          </CardTitle>
          <select
            value={selectedProvince}
            onChange={(e) => setSelectedProvince(e.target.value)}
            className="h-9 rounded-md border border-border bg-background px-3 text-sm text-foreground"
            aria-label={isVi ? "Chọn Tỉnh/Thành phố" : "Select Province"}
          >
            {provinces.map((p) => (
              <option key={p.code} value={p.code}>
                [{p.code}] {p.name}
                {p.legacy_names.length > 1 ? ` · (${p.legacy_names.join(", ")})` : ""}
              </option>
            ))}
          </select>
        </CardHeader>
        <CardContent className="grid gap-6 lg:grid-cols-2">
          {/* Wards */}
          <div className="space-y-3">
            <h2 className="text-sm font-semibold text-foreground">
              {isVi ? `Xã / Phường / Đặc khu (${wards.length})` : `Wards / Communes (${wards.length})`}
            </h2>
            <div className="grid gap-2 rounded-lg border border-border bg-surface/50 p-3 sm:grid-cols-2">
              <Input
                placeholder="Mã xã (VD: 79-benthanh)"
                value={wardCode}
                onChange={(e) => setWardCode(e.target.value)}
                className="h-9 text-xs"
              />
              <Input
                placeholder="Tên mới (VD: Phường Bến Thành)"
                value={wardName}
                onChange={(e) => setWardName(e.target.value)}
                className="h-9 text-xs"
              />
              <select
                value={wardType}
                onChange={(e) => setWardType(e.target.value as "phuong" | "xa" | "dac_khu")}
                className="h-9 rounded-md border border-border bg-background px-2 text-xs text-foreground"
              >
                <option value="phuong">Phường</option>
                <option value="xa">Xã</option>
                <option value="dac_khu">Đặc khu</option>
              </select>
              <Input
                placeholder="Tên cũ (cách nhau dấu phẩy)"
                value={wardLegacy}
                onChange={(e) => setWardLegacy(e.target.value)}
                className="h-9 text-xs"
              />
              <Button
                type="button"
                size="sm"
                className="sm:col-span-2"
                disabled={!wardCode.trim() || !wardName.trim() || addWardMutation.isPending}
                onClick={() => addWardMutation.mutate()}
              >
                {addWardMutation.isPending ? (
                  <Loader2 className="mr-1.5 h-3.5 w-3.5 animate-spin" />
                ) : (
                  <Plus className="mr-1.5 h-3.5 w-3.5" />
                )}
                {isVi ? "Lưu Xã / Phường / Đặc khu" : "Save Ward"}
              </Button>
            </div>
            <div className="max-h-72 space-y-1.5 overflow-y-auto pr-1">
              {wards.map((w) => (
                <div
                  key={w.code}
                  className="flex items-center justify-between rounded-md border border-border/80 bg-surface px-3 py-2 text-xs"
                >
                  <div className="min-w-0">
                    <p className="font-semibold text-foreground">{w.name}</p>
                    {w.legacy_names.length > 0 ? (
                      <p className="truncate text-[11px] text-text-secondary">
                        {isVi ? "Trước sáp nhập: " : "Legacy: "}
                        {w.legacy_names.join(", ")}
                      </p>
                    ) : null}
                  </div>
                  <Badge variant="outline" className="shrink-0 font-mono text-[10px]">
                    {w.unit_type}
                  </Badge>
                </div>
              ))}
            </div>
          </div>

          {/* Industrial Zones */}
          <div className="space-y-3">
            <h2 className="text-sm font-semibold text-foreground">
              {isVi ? `Khu công nghiệp / KCX (${zones.length})` : `Industrial Zones (${zones.length})`}
            </h2>
            <div className="grid gap-2 rounded-lg border border-border bg-surface/50 p-3 sm:grid-cols-2">
              <Input
                placeholder="Mã KCN (VD: kcn-bau-bang-mr)"
                value={kcnCode}
                onChange={(e) => setKcnCode(e.target.value)}
                className="h-9 text-xs"
              />
              <Input
                placeholder="Tên KCN (VD: KCN Bàu Bàng Mở Rộng)"
                value={kcnName}
                onChange={(e) => setKcnName(e.target.value)}
                className="h-9 text-xs"
              />
              <select
                value={kcnType}
                onChange={(e) =>
                  setKcnType(e.target.value as "kcn" | "kcx" | "khu_cnc" | "cum_cn")
                }
                className="h-9 rounded-md border border-border bg-background px-2 text-xs text-foreground sm:col-span-2"
              >
                <option value="kcn">Khu công nghiệp (KCN)</option>
                <option value="kcx">Khu chế xuất (KCX)</option>
                <option value="khu_cnc">Khu Công nghệ cao</option>
                <option value="cum_cn">Cụm công nghiệp</option>
              </select>
              <Button
                type="button"
                size="sm"
                className="sm:col-span-2"
                disabled={!kcnCode.trim() || !kcnName.trim() || addKcnMutation.isPending}
                onClick={() => addKcnMutation.mutate()}
              >
                {addKcnMutation.isPending ? (
                  <Loader2 className="mr-1.5 h-3.5 w-3.5 animate-spin" />
                ) : (
                  <Upload className="mr-1.5 h-3.5 w-3.5" />
                )}
                {isVi ? "Lưu Khu công nghiệp" : "Save Industrial Zone"}
              </Button>
            </div>
            <div className="max-h-72 space-y-1.5 overflow-y-auto pr-1">
              {zones.map((z) => (
                <div
                  key={z.code}
                  className="flex items-center justify-between rounded-md border border-border/80 bg-surface px-3 py-2 text-xs"
                >
                  <div className="min-w-0">
                    <p className="font-semibold text-foreground">{z.name}</p>
                    <p className="font-mono text-[11px] text-text-secondary">{z.code}</p>
                  </div>
                  <Badge variant="ai" className="shrink-0 uppercase text-[10px]">
                    {z.zone_type}
                  </Badge>
                </div>
              ))}
            </div>
          </div>
        </CardContent>
      </Card>
    </div>
  );
}
