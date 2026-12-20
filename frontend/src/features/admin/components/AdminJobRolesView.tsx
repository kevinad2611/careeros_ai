"use client";

import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { BadgeCheck, Edit3, Loader2, Plus, RefreshCw, Search, Trash2, X } from "lucide-react";
import { useState } from "react";
import { toast } from "sonner";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { apiRequest } from "@/lib/api-client";
import { useI18n } from "@/lib/i18n";

interface JobRoleRow {
  id: string;
  code: string;
  name_vi: string;
  name_en: string;
  career_track: string;
  description_vi: string | null;
  description_en: string | null;
  linked_occupation_codes: string[];
}

interface OccupationOption {
  code: string;
  name_vi: string;
  name_en: string;
}

const TRACK_OPTIONS = [
  { value: "ic", vi: "Chuyên gia (IC)", en: "Individual Contributor (IC)" },
  { value: "management", vi: "Quản lý / Lãnh đạo", en: "Management / Leadership" },
  { value: "craft", vi: "Tay nghề / Vận hành", en: "Craft / Operations" },
  { value: "academic", vi: "Giảng dạy / Học thuật", en: "Academic / Education" },
  { value: "entrepreneurial", vi: "Tự doanh / Khởi nghiệp", en: "Entrepreneurial" },
] as const;

function trackLabel(track: string, isVi: boolean): string {
  const found = TRACK_OPTIONS.find((t) => t.value === track);
  if (!found) return track;
  return isVi ? found.vi : found.en;
}

export function AdminJobRolesView() {
  const { isVi } = useI18n();
  const queryClient = useQueryClient();

  const [search, setSearch] = useState("");
  const [trackFilter, setTrackFilter] = useState("");
  const [editorOpen, setEditorOpen] = useState(false);
  const [editingRole, setEditingRole] = useState<JobRoleRow | null>(null);

  const [code, setCode] = useState("");
  const [nameVi, setNameVi] = useState("");
  const [nameEn, setNameEn] = useState("");
  const [careerTrack, setCareerTrack] = useState("ic");
  const [descVi, setDescVi] = useState("");
  const [descEn, setDescEn] = useState("");
  const [selectedOccCodes, setSelectedOccCodes] = useState<string[]>([]);
  const [reason, setReason] = useState("");

  const rolesQuery = useQuery<JobRoleRow[]>({
    queryKey: ["admin", "job-roles", search, trackFilter],
    queryFn: async () => {
      const params = new URLSearchParams();
      if (search.trim()) params.set("search", search.trim());
      if (trackFilter) params.set("career_track", trackFilter);
      const qs = params.toString();
      const res = await apiRequest<JobRoleRow[]>(`/admin/job-roles${qs ? `?${qs}` : ""}`);
      return res.data;
    },
  });

  const occsQuery = useQuery<OccupationOption[]>({
    queryKey: ["admin", "occupations-lite"],
    queryFn: async () => {
      const res = await apiRequest<{ items: OccupationOption[] }>(
        "/admin/occupations?page=1&page_size=100",
      );
      return res.data.items;
    },
    staleTime: 5 * 60_000,
  });

  function openCreate() {
    setEditingRole(null);
    setCode("");
    setNameVi("");
    setNameEn("");
    setCareerTrack("ic");
    setDescVi("");
    setDescEn("");
    setSelectedOccCodes([]);
    setReason("");
    setEditorOpen(true);
  }

  function openEdit(row: JobRoleRow) {
    setEditingRole(row);
    setCode(row.code);
    setNameVi(row.name_vi);
    setNameEn(row.name_en);
    setCareerTrack(row.career_track);
    setDescVi(row.description_vi ?? "");
    setDescEn(row.description_en ?? "");
    setSelectedOccCodes(row.linked_occupation_codes ?? []);
    setReason("");
    setEditorOpen(true);
  }

  function toggleOccCode(occCode: string) {
    setSelectedOccCodes((prev) =>
      prev.includes(occCode) ? prev.filter((c) => c !== occCode) : [...prev, occCode],
    );
  }

  const saveMutation = useMutation({
    mutationFn: async () => {
      if (editingRole) {
        const res = await apiRequest<JobRoleRow>(`/admin/job-roles/${editingRole.id}`, {
          method: "PATCH",
          body: {
            name_vi: nameVi.trim(),
            name_en: nameEn.trim(),
            career_track: careerTrack,
            description_vi: descVi.trim() || null,
            description_en: descEn.trim() || null,
            occupation_codes: selectedOccCodes,
            reason: reason.trim(),
          },
        });
        return res.data;
      }
      const res = await apiRequest<JobRoleRow>("/admin/job-roles", {
        method: "POST",
        body: {
          code: code.trim().toLowerCase(),
          name_vi: nameVi.trim(),
          name_en: nameEn.trim(),
          career_track: careerTrack,
          description_vi: descVi.trim() || null,
          description_en: descEn.trim() || null,
          occupation_codes: selectedOccCodes,
          reason: reason.trim(),
        },
      });
      return res.data;
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["admin", "job-roles"] });
      queryClient.invalidateQueries({ queryKey: ["career-domain", "job-roles"] });
      setEditorOpen(false);
      toast.success(
        editingRole
          ? isVi
            ? "Đã cập nhật Chức danh chuẩn và ghi Audit Log."
            : "Standardized job role updated and audited."
          : isVi
            ? "Đã tạo Chức danh chuẩn mới và đồng bộ toàn hệ thống."
            : "Standardized job role created and synced.",
      );
    },
    onError: (err) => toast.error(err instanceof Error ? err.message : "Save failed"),
  });

  const deleteMutation = useMutation({
    mutationFn: async (row: JobRoleRow) => {
      await apiRequest(`/admin/job-roles/${row.id}?reason=${encodeURIComponent("Deleted via Admin Job Roles manager")}`, {
        method: "DELETE",
      });
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["admin", "job-roles"] });
      queryClient.invalidateQueries({ queryKey: ["career-domain", "job-roles"] });
      toast.success(isVi ? "Đã xóa chức danh chuẩn." : "Job role deleted.");
    },
    onError: (err) => toast.error(err instanceof Error ? err.message : "Delete failed"),
  });

  const roles = rolesQuery.data ?? [];
  const occupations = occsQuery.data ?? [];

  return (
    <div className="space-y-5">
      <div className="flex flex-wrap items-start justify-between gap-3">
        <div>
          <h1 className="flex items-center gap-2 text-xl font-bold text-foreground sm:text-2xl">
            <BadgeCheck className="h-5 w-5 text-primary" />
            {isVi ? "Quản trị Chức danh Chuẩn (Job Roles)" : "Standardized Job Roles Master Data"}
          </h1>
          <p className="mt-1 text-xs text-text-secondary sm:text-sm">
            {isVi
              ? "Chuẩn hóa danh mục Chức danh hiển thị, Vị trí hiện tại và Vị trí mục tiêu dùng chung trên Hồ sơ, CV ATS, Lộ trình AI và Portfolio."
              : "Govern canonical bilingual Job Roles used across Profile, ATS CV, AI Roadmap, and Portfolio."}
          </p>
        </div>
        <div className="flex flex-wrap items-center gap-2">
          <Button
            type="button"
            size="sm"
            variant="outline"
            onClick={() => rolesQuery.refetch()}
            disabled={rolesQuery.isFetching}
          >
            <RefreshCw className={`mr-1.5 h-3.5 w-3.5 ${rolesQuery.isFetching ? "animate-spin" : ""}`} />
            {isVi ? "Làm mới" : "Refresh"}
          </Button>
          <Button type="button" size="sm" onClick={openCreate}>
            <Plus className="mr-1.5 h-3.5 w-3.5" />
            {isVi ? "Thêm Chức danh chuẩn" : "Add Job Role"}
          </Button>
        </div>
      </div>

      {editorOpen ? (
        <Card className="border-primary/40">
          <CardHeader className="flex flex-row items-center justify-between gap-2 pb-3">
            <CardTitle className="text-base">
              {editingRole
                ? isVi
                  ? `Chỉnh sửa chức danh: ${editingRole.code}`
                  : `Edit Role: ${editingRole.code}`
                : isVi
                  ? "Tạo Chức danh Chuẩn mới"
                  : "Create Standardized Job Role"}
            </CardTitle>
            <Button type="button" size="sm" variant="ghost" onClick={() => setEditorOpen(false)}>
              <X className="h-4 w-4" />
            </Button>
          </CardHeader>
          <CardContent className="space-y-4">
            <div className="grid gap-3 sm:grid-cols-2">
              {!editingRole ? (
                <div className="space-y-1">
                  <label className="text-xs font-medium text-foreground">
                    {isVi ? "Mã chức danh (slug) *" : "Role Code (slug) *"}
                  </label>
                  <Input
                    value={code}
                    onChange={(e) => setCode(e.target.value)}
                    placeholder="vd: it-director"
                  />
                </div>
              ) : null}
              <div className="space-y-1">
                <label className="text-xs font-medium text-foreground">
                  {isVi ? "Nhánh phát triển (Career Track) *" : "Career Track *"}
                </label>
                <select
                  value={careerTrack}
                  onChange={(e) => setCareerTrack(e.target.value)}
                  className="h-10 w-full rounded-lg border border-border bg-surface px-3 text-sm text-foreground"
                >
                  {TRACK_OPTIONS.map((opt) => (
                    <option key={opt.value} value={opt.value}>
                      {isVi ? opt.vi : opt.en}
                    </option>
                  ))}
                </select>
              </div>
              <div className="space-y-1">
                <label className="text-xs font-medium text-foreground">
                  {isVi ? "Tên Tiếng Việt chuẩn *" : "Vietnamese Canonical Name *"}
                </label>
                <Input
                  value={nameVi}
                  onChange={(e) => setNameVi(e.target.value)}
                  placeholder="VD: Giám đốc Công nghệ Thông tin (IT Director)"
                />
              </div>
              <div className="space-y-1">
                <label className="text-xs font-medium text-foreground">
                  {isVi ? "Tên Tiếng Anh chuẩn *" : "English Canonical Name *"}
                </label>
                <Input
                  value={nameEn}
                  onChange={(e) => setNameEn(e.target.value)}
                  placeholder="e.g. IT Director"
                />
              </div>
              <div className="space-y-1">
                <label className="text-xs font-medium text-foreground">
                  {isVi ? "Mô tả ngắn (VI)" : "Short Description (VI)"}
                </label>
                <Input value={descVi} onChange={(e) => setDescVi(e.target.value)} />
              </div>
              <div className="space-y-1">
                <label className="text-xs font-medium text-foreground">
                  {isVi ? "Mô tả ngắn (EN)" : "Short Description (EN)"}
                </label>
                <Input value={descEn} onChange={(e) => setDescEn(e.target.value)} />
              </div>
            </div>

            <div className="space-y-2">
              <p className="text-xs font-medium text-foreground">
                {isVi
                  ? "Gắn với Nghề nghiệp L4 (hiển thị ưu tiên khi người dùng chọn nghề tương ứng):"
                  : "Bind to L4 Occupations (prioritized in user selectors):"}
              </p>
              <div className="flex flex-wrap gap-1.5">
                {occupations.map((occ) => {
                  const active = selectedOccCodes.includes(occ.code);
                  return (
                    <button
                      key={occ.code}
                      type="button"
                      onClick={() => toggleOccCode(occ.code)}
                      className={`rounded-lg border px-2.5 py-1 text-xs transition-colors ${
                        active
                          ? "border-primary bg-primary text-white"
                          : "border-border bg-surface text-text-secondary hover:bg-surface-muted"
                      }`}
                    >
                      {isVi ? occ.name_vi : occ.name_en}
                    </button>
                  );
                })}
              </div>
            </div>

            <div className="space-y-1">
              <label className="text-xs font-medium text-foreground">
                {isVi ? "Lý do thay đổi (Audit Log, tối thiểu 5 ký tự) *" : "Change Reason (Audit Log, min 5 chars) *"}
              </label>
              <Input
                value={reason}
                onChange={(e) => setReason(e.target.value)}
                placeholder={
                  isVi
                    ? "VD: Chuẩn hóa chức danh theo khung nghề nghiệp L4"
                    : "e.g. Standardize role title for L4 occupation"
                }
              />
            </div>

            <div className="flex justify-end gap-2">
              <Button type="button" variant="outline" size="sm" onClick={() => setEditorOpen(false)}>
                {isVi ? "Hủy" : "Cancel"}
              </Button>
              <Button
                type="button"
                size="sm"
                disabled={
                  saveMutation.isPending ||
                  (!editingRole && code.trim().length < 2) ||
                  nameVi.trim().length < 2 ||
                  nameEn.trim().length < 2 ||
                  reason.trim().length < 5
                }
                onClick={() => saveMutation.mutate()}
              >
                {saveMutation.isPending ? <Loader2 className="mr-1.5 h-3.5 w-3.5 animate-spin" /> : null}
                {editingRole ? (isVi ? "Lưu cập nhật" : "Save Changes") : isVi ? "Tạo chức danh" : "Create Role"}
              </Button>
            </div>
          </CardContent>
        </Card>
      ) : null}

      <Card>
        <CardHeader className="space-y-3 pb-3">
          <div className="flex flex-col gap-2 sm:flex-row sm:items-center sm:justify-between">
            <div className="relative flex-1">
              <Search className="pointer-events-none absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-text-muted" />
              <Input
                value={search}
                onChange={(e) => setSearch(e.target.value)}
                placeholder={isVi ? "Tìm theo mã, tên VI hoặc tên EN..." : "Search by code, VI or EN title..."}
                className="pl-9"
              />
            </div>
            <select
              value={trackFilter}
              onChange={(e) => setTrackFilter(e.target.value)}
              className="h-10 rounded-lg border border-border bg-surface px-3 text-sm text-foreground sm:w-56"
            >
              <option value="">{isVi ? "Tất cả nhánh phát triển" : "All Career Tracks"}</option>
              {TRACK_OPTIONS.map((opt) => (
                <option key={opt.value} value={opt.value}>
                  {isVi ? opt.vi : opt.en}
                </option>
              ))}
            </select>
          </div>
        </CardHeader>
        <CardContent>
          <div className="mb-2 text-xs text-text-secondary">
            {isVi ? `Đang hiển thị ${roles.length} chức danh chuẩn.` : `Showing ${roles.length} standardized roles.`}
          </div>
          <div className="overflow-x-auto">
            <table className="w-full min-w-[680px] border-collapse text-left text-xs">
              <thead>
                <tr className="border-b border-border text-text-secondary">
                  <th className="py-2 pr-3 font-semibold">{isVi ? "Mã" : "Code"}</th>
                  <th className="py-2 pr-3 font-semibold">{isVi ? "Chức danh chuẩn (VI / EN)" : "Canonical Title (VI / EN)"}</th>
                  <th className="py-2 pr-3 font-semibold">{isVi ? "Nhánh" : "Track"}</th>
                  <th className="py-2 pr-3 font-semibold">{isVi ? "Nghề L4 liên kết" : "Linked L4"}</th>
                  <th className="py-2 text-right font-semibold">{isVi ? "Thao tác" : "Actions"}</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-border">
                {roles.map((row) => (
                  <tr key={row.id ?? row.code} className="hover:bg-surface-muted/40">
                    <td className="py-2.5 pr-3 font-mono text-[11px] text-text-secondary">{row.code}</td>
                    <td className="py-2.5 pr-3">
                      <p className="font-semibold text-foreground">{row.name_vi}</p>
                      <p className="text-[11px] text-text-secondary">{row.name_en}</p>
                    </td>
                    <td className="py-2.5 pr-3">
                      <Badge variant="outline" className="text-[10px]">
                        {trackLabel(row.career_track, isVi)}
                      </Badge>
                    </td>
                    <td className="py-2.5 pr-3">
                      <div className="flex flex-wrap gap-1">
                        {(row.linked_occupation_codes ?? []).length > 0 ? (
                          row.linked_occupation_codes.map((occ) => (
                            <Badge key={occ} variant="default" className="font-mono text-[10px]">
                              {occ}
                            </Badge>
                          ))
                        ) : (
                          <span className="text-text-muted">—</span>
                        )}
                      </div>
                    </td>
                    <td className="py-2.5 text-right">
                      <div className="inline-flex items-center gap-1">
                        <Button type="button" size="sm" variant="ghost" onClick={() => openEdit(row)}>
                          <Edit3 className="h-3.5 w-3.5" />
                        </Button>
                        <Button
                          type="button"
                          size="sm"
                          variant="ghost"
                          className="text-error hover:bg-error/10 hover:text-error"
                          disabled={deleteMutation.isPending}
                          onClick={() => deleteMutation.mutate(row)}
                        >
                          <Trash2 className="h-3.5 w-3.5" />
                        </Button>
                      </div>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </CardContent>
      </Card>
    </div>
  );
}
