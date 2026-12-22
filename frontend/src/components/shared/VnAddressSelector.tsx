"use client";

import { useQuery } from "@tanstack/react-query";
import { MapPin, Search } from "lucide-react";
import { useMemo, useState } from "react";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { apiRequest } from "@/lib/api-client";

export interface VnProvinceItem {
  code: string;
  name: string;
  short_name: string;
  unit_type: "thanh_pho_tw" | "tinh";
  region: "north" | "central" | "south";
  legacy_names: string[];
  center_lat: number | null;
  center_lng: number | null;
}

export interface VnWardItem {
  code: string;
  province_code: string;
  name: string;
  unit_type: "phuong" | "xa" | "dac_khu";
  legacy_names: string[];
  center_lat: number | null;
  center_lng: number | null;
}

export interface VnIndustrialZoneItem {
  code: string;
  name: string;
  province_code: string;
  ward_code: string | null;
  zone_type: "kcn" | "kcx" | "khu_cnc" | "cum_cn";
  center_lat: number | null;
  center_lng: number | null;
}

export function useVnProvincesQuery() {
  return useQuery({
    queryKey: ["vn-locations", "provinces"],
    queryFn: async () => {
      const res = await apiRequest<VnProvinceItem[]>("/locations/provinces");
      return res.data;
    },
    staleTime: 1000 * 60 * 30,
  });
}

export function useVnWardsQuery(provinceCode: string | null | undefined) {
  return useQuery({
    queryKey: ["vn-locations", "wards", provinceCode ?? ""],
    queryFn: async () => {
      if (!provinceCode) return [] as VnWardItem[];
      const res = await apiRequest<VnWardItem[]>(
        `/locations/wards?province_code=${encodeURIComponent(provinceCode)}`,
      );
      return res.data;
    },
    enabled: Boolean(provinceCode),
    staleTime: 1000 * 60 * 30,
  });
}

export function useVnIndustrialZonesQuery(provinceCode: string | null | undefined) {
  return useQuery({
    queryKey: ["vn-locations", "kcn", provinceCode ?? "all"],
    queryFn: async () => {
      const qs = provinceCode ? `?province_code=${encodeURIComponent(provinceCode)}` : "";
      const res = await apiRequest<VnIndustrialZoneItem[]>(`/locations/industrial-zones${qs}`);
      return res.data;
    },
    staleTime: 1000 * 60 * 30,
  });
}

function normalizeVi(s: string): string {
  return s
    .toLowerCase()
    .normalize("NFD")
    .replace(/[\u0300-\u036f]/g, "")
    .replace(/đ/g, "d");
}

interface VnAddressSelectorProps {
  idPrefix: string;
  title: string;
  subtitle?: string;
  provinceCode: string | null | undefined;
  wardCode: string | null | undefined;
  street: string | null | undefined;
  streetLabel?: string;
  streetPlaceholder?: string;
  disabled?: boolean;
  isVi?: boolean;
  onChange: (patch: {
    province_code: string | null;
    ward_code: string | null;
    street: string | null;
  }) => void;
}

export function VnAddressSelector({
  idPrefix,
  title,
  subtitle,
  provinceCode,
  wardCode,
  street,
  streetLabel,
  streetPlaceholder,
  disabled = false,
  isVi = true,
  onChange,
}: VnAddressSelectorProps) {
  const [search, setSearch] = useState("");
  const { data: provinces = [] } = useVnProvincesQuery();
  const { data: wards = [] } = useVnWardsQuery(provinceCode);

  const filteredProvinces = useMemo(() => {
    const q = normalizeVi(search.trim());
    if (!q) return provinces;
    return provinces.filter((p) => {
      const hay = normalizeVi([p.name, p.short_name, ...p.legacy_names].join(" "));
      return hay.includes(q);
    });
  }, [provinces, search]);

  const selectedProvince = provinces.find((p) => p.code === provinceCode);

  return (
    <div className="space-y-3 rounded-lg border border-border bg-surface/60 p-3.5">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <div>
          <p className="flex items-center gap-1.5 text-xs font-semibold text-foreground">
            <MapPin className="h-3.5 w-3.5 text-primary" />
            {title}
          </p>
          {subtitle ? <p className="mt-0.5 text-[11px] text-text-secondary">{subtitle}</p> : null}
        </div>
        {selectedProvince && selectedProvince.legacy_names.length > 1 ? (
          <span className="rounded bg-primary/10 px-2 py-0.5 text-[10px] font-medium text-primary">
            {isVi ? "Gồm: " : "Includes: "}
            {selectedProvince.legacy_names.slice(0, 3).join(", ")}
          </span>
        ) : null}
      </div>

      {!disabled ? (
        <div className="relative">
          <Search className="pointer-events-none absolute top-1/2 left-2.5 h-3.5 w-3.5 -translate-y-1/2 text-text-muted" />
          <Input
            id={`${idPrefix}-search`}
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            placeholder={
              isVi
                ? "Tìm nhanh Tỉnh/Thành mới hoặc tên tỉnh cũ (VD: Bình Dương, Long An, Bắc Giang)..."
                : "Quick search new or former province name..."
            }
            className="h-8 pl-8 text-xs"
          />
        </div>
      ) : null}

      <div className="grid gap-3 sm:grid-cols-2">
        <div className="min-w-0 space-y-1">
          <Label htmlFor={`${idPrefix}-province`} className="text-xs">
            {isVi ? "Tỉnh / Thành phố (34 mới)" : "Province / Municipality (34)"}
          </Label>
          <select
            id={`${idPrefix}-province`}
            disabled={disabled}
            value={provinceCode ?? ""}
            onChange={(e) =>
              onChange({
                province_code: e.target.value || null,
                ward_code: null,
                street: street ?? null,
              })
            }
            className="flex h-10 w-full rounded-md border border-border bg-background px-3 py-2 text-sm text-foreground disabled:opacity-60"
          >
            <option value="">
              {isVi ? "-- Chọn Tỉnh / Thành phố --" : "-- Select Province / City --"}
            </option>
            {filteredProvinces.map((p) => (
              <option key={p.code} value={p.code}>
                {p.name}
                {p.legacy_names.length > 1
                  ? ` (${p.legacy_names.filter((n) => n !== p.short_name).slice(0, 2).join(", ")})`
                  : ""}
              </option>
            ))}
          </select>
        </div>

        <div className="min-w-0 space-y-1">
          <Label htmlFor={`${idPrefix}-ward`} className="text-xs">
            {isVi ? "Xã / Phường / Đặc khu (2 cấp)" : "Ward / Commune / Special Zone"}
          </Label>
          <select
            id={`${idPrefix}-ward`}
            disabled={disabled || !provinceCode}
            value={wardCode ?? ""}
            onChange={(e) =>
              onChange({
                province_code: provinceCode ?? null,
                ward_code: e.target.value || null,
                street: street ?? null,
              })
            }
            className="flex h-10 w-full rounded-md border border-border bg-background px-3 py-2 text-sm text-foreground disabled:opacity-60"
          >
            <option value="">
              {!provinceCode
                ? isVi
                  ? "-- Chọn Tỉnh/Thành trước --"
                  : "-- Select Province first --"
                : wards.length === 0
                  ? isVi
                    ? "-- Nhập chi tiết bên dưới (đang mở rộng danh mục xã) --"
                    : "-- Enter details below --"
                  : isVi
                    ? "-- Chọn Xã / Phường / Đặc khu --"
                    : "-- Select Ward / Commune --"}
            </option>
            {wards.map((w) => (
              <option key={w.code} value={w.code}>
                {w.name}
                {w.legacy_names.length > 0 ? ` (${w.legacy_names.slice(0, 2).join(", ")})` : ""}
              </option>
            ))}
          </select>
        </div>

        <div className="min-w-0 space-y-1 sm:col-span-2">
          <Label htmlFor={`${idPrefix}-street`} className="text-xs">
            {streetLabel ??
              (isVi
                ? "Số nhà, Đường, Thôn / Ấp / Khu phố (Ẩn với Nhà tuyển dụng)"
                : "Street / Hamlet (Hidden from Recruiters)")}
          </Label>
          <Input
            id={`${idPrefix}-street`}
            disabled={disabled}
            value={street ?? ""}
            onChange={(e) =>
              onChange({
                province_code: provinceCode ?? null,
                ward_code: wardCode ?? null,
                street: e.target.value || null,
              })
            }
            placeholder={
              streetPlaceholder ??
              (isVi
                ? "VD: Tổ 3, Ấp Lai Uyên (chỉ dùng in Sơ yếu lý lịch, tuyệt đối ẩn khi lọc ứng viên)"
                : "e.g., 123 Nguyen Hue St (private, never shown in recruiter search)")
            }
          />
        </div>
      </div>
    </div>
  );
}
