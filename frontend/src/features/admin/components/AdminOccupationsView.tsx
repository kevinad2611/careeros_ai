"use client";

import { Briefcase, Plus, RefreshCw, Search, ShieldCheck } from "lucide-react";
import { useCallback, useEffect, useState } from "react";
import { toast } from "sonner";
import { z } from "zod";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Skeleton } from "@/components/ui/skeleton";
import { apiRequest, ApiClientError } from "@/lib/api-client";
import { useI18n } from "@/lib/i18n";
import { useAdminPermissionsQuery } from "../hooks";

const occupationSchema = z.object({
  id: z.string().nullable().optional(),
  code: z.string(),
  name_vi: z.string(),
  name_en: z.string(),
  summary_vi: z.string().nullable().optional(),
  summary_en: z.string().nullable().optional(),
  status: z.string(),
  verification_status: z.string(),
  version: z.number(),
  is_regulated: z.boolean(),
  profile_config_json: z.record(z.any()).optional(),
  rubric_config_json: z.record(z.any()).optional(),
});

const occupationListSchema = z.object({
  items: z.array(occupationSchema),
  total: z.number(),
  page: z.number(),
  page_size: z.number(),
});

type OccupationItem = z.infer<typeof occupationSchema>;

export function AdminOccupationsView() {
  const { locale } = useI18n();
  const isVi = locale === "vi";
  const permsQuery = useAdminPermissionsQuery();
  const canRead = Boolean(permsQuery.data?.permissions.includes("master_data:read"));
  const canWrite = Boolean(permsQuery.data?.permissions.includes("master_data:write"));

  const [search, setSearch] = useState("");
  const [statusFilter, setStatusFilter] = useState("");
  const [items, setItems] = useState<OccupationItem[]>([]);
  const [total, setTotal] = useState(0);
  const [loading, setLoading] = useState(true);

  const [showCreate, setShowCreate] = useState(false);
  const [code, setCode] = useState("");
  const [nameVi, setNameVi] = useState("");
  const [nameEn, setNameEn] = useState("");
  const [isRegulated, setIsRegulated] = useState(false);
  const [reason, setReason] = useState("");
  const [submitting, setSubmitting] = useState(false);

  const loadOccupations = useCallback(async () => {
    if (!canRead) return;
    setLoading(true);
    try {
      const qs = new URLSearchParams();
      if (search.trim()) qs.set("search", search.trim());
      if (statusFilter) qs.set("status", statusFilter);
      const res = await apiRequest(`/admin/occupations?${qs.toString()}`, {
        method: "GET",
        schema: occupationListSchema,
      });
      setItems(res.data.items);
      setTotal(res.data.total);
    } catch (err) {
      toast.error(
        err instanceof ApiClientError
          ? err.message
          : isVi
            ? "Không thể tải danh mục nghề L4."
            : "Failed to load L4 occupations."
      );
    } finally {
      setLoading(false);
    }
  }, [canRead, isVi, search, statusFilter]);

  useEffect(() => {
    void loadOccupations();
  }, [loadOccupations]);

  const handleCreateDraft = async () => {
    if (!code.trim() || !nameVi.trim() || !nameEn.trim() || reason.trim().length < 5) {
      toast.error(
        isVi
          ? "Vui lòng điền mã nghề, tên VI/EN và lý do tối thiểu 5 ký tự."
          : "Please enter code, VI/EN names, and a reason (min 5 chars)."
      );
      return;
    }
    setSubmitting(true);
    try {
      await apiRequest("/admin/occupations", {
        method: "POST",
        body: {
          code: code.trim().toLowerCase(),
          name_vi: nameVi.trim(),
          name_en: nameEn.trim(),
          is_regulated: isRegulated,
          profile_config_json: {
            show_github: false,
            show_linkedin: false,
            require_university: false,
          },
          reason: reason.trim(),
        },
        schema: occupationSchema,
      });
      toast.success(
        isVi ? "Đã tạo bản nháp nghề nghiệp L4 (chờ thẩm định)." : "Created L4 occupation draft."
      );
      setShowCreate(false);
      setCode("");
      setNameVi("");
      setNameEn("");
      setReason("");
      await loadOccupations();
    } catch (err) {
      toast.error(err instanceof ApiClientError ? err.message : "Failed to create draft.");
    } finally {
      setSubmitting(false);
    }
  };

  if (!canRead) {
    return (
      <Card>
        <CardContent className="p-6 text-sm text-text-secondary">
          {isVi
            ? "Tài khoản chưa có quyền master_data:read để xem Nghề nghiệp L4."
            : "Your account lacks master_data:read permission."}
        </CardContent>
      </Card>
    );
  }

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h1 className="flex items-center gap-2 text-2xl font-bold text-foreground">
            <Briefcase className="h-6 w-6 text-primary" />
            {isVi ? "Quản trị Nghề nghiệp L4 (Đa ngành)" : "L4 Occupation Management (Cross-Industry)"}
          </h1>
          <p className="text-sm text-text-secondary">
            {isVi
              ? "Cấu hình trường hồ sơ, tiêu chí đánh giá và điều kiện hành nghề theo từng nghề. Bản đã Published không thể sửa trực tiếp."
              : "Configure profile fields, evaluation rubrics, and licensing flags per occupation. Published records are immutable."}
          </p>
        </div>
        <div className="flex items-center gap-2">
          <Button size="sm" variant="outline" onClick={() => void loadOccupations()}>
            <RefreshCw className="mr-1.5 h-3.5 w-3.5" />
            {isVi ? "Làm mới" : "Refresh"}
          </Button>
          {canWrite ? (
            <Button size="sm" onClick={() => setShowCreate((v) => !v)}>
              <Plus className="mr-1.5 h-3.5 w-3.5" />
              {isVi ? "Tạo bản nháp L4" : "New L4 Draft"}
            </Button>
          ) : null}
        </div>
      </div>

      {showCreate && canWrite ? (
        <Card className="border-primary/30">
          <CardHeader>
            <CardTitle className="text-base">
              {isVi ? "Tạo bản nháp Nghề nghiệp L4 mới" : "Create New L4 Occupation Draft"}
            </CardTitle>
          </CardHeader>
          <CardContent className="grid gap-4 sm:grid-cols-2">
            <div className="space-y-1.5">
              <Label htmlFor="occ-code">{isVi ? "Mã nghề (slug)" : "Occupation Code"}</Label>
              <Input
                id="occ-code"
                placeholder="registered-nurse"
                value={code}
                onChange={(e) => setCode(e.target.value)}
                className="font-mono"
              />
            </div>
            <div className="space-y-1.5">
              <Label htmlFor="occ-vi">{isVi ? "Tên tiếng Việt" : "Vietnamese Name"}</Label>
              <Input
                id="occ-vi"
                placeholder="Điều dưỡng viên"
                value={nameVi}
                onChange={(e) => setNameVi(e.target.value)}
              />
            </div>
            <div className="space-y-1.5">
              <Label htmlFor="occ-en">{isVi ? "Tên tiếng Anh" : "English Name"}</Label>
              <Input
                id="occ-en"
                placeholder="Registered Nurse"
                value={nameEn}
                onChange={(e) => setNameEn(e.target.value)}
              />
            </div>
            <div className="space-y-1.5">
              <Label htmlFor="occ-reason">{isVi ? "Lý do tạo (Audit)" : "Audit Reason"}</Label>
              <Input
                id="occ-reason"
                placeholder={isVi ? "Bổ sung nghề L4 theo chuẩn VSCO" : "Add L4 draft per VSCO"}
                value={reason}
                onChange={(e) => setReason(e.target.value)}
              />
            </div>
            <div className="flex items-center gap-2 sm:col-span-2">
              <input
                id="occ-reg"
                type="checkbox"
                checked={isRegulated}
                onChange={(e) => setIsRegulated(e.target.checked)}
                className="h-4 w-4 rounded border-border"
              />
              <Label htmlFor="occ-reg" className="text-xs font-normal">
                {isVi
                  ? "Nghề có điều kiện hành nghề / yêu cầu chứng chỉ pháp lý"
                  : "Regulated occupation requiring verified professional license"}
              </Label>
            </div>
            <div className="flex justify-end gap-2 sm:col-span-2">
              <Button variant="outline" size="sm" onClick={() => setShowCreate(false)}>
                {isVi ? "Hủy" : "Cancel"}
              </Button>
              <Button size="sm" onClick={() => void handleCreateDraft()} disabled={submitting}>
                {isVi ? "Lưu bản nháp (Draft)" : "Save Draft"}
              </Button>
            </div>
          </CardContent>
        </Card>
      ) : null}

      <div className="flex flex-wrap items-center gap-3">
        <div className="relative flex-1 min-w-[220px]">
          <Search className="pointer-events-none absolute left-3 top-2.5 h-4 w-4 text-text-muted" />
          <Input
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            placeholder={isVi ? "Tìm mã hoặc tên nghề L4..." : "Search L4 occupation code or name..."}
            className="pl-9"
          />
        </div>
        <select
          aria-label={isVi ? "Lọc trạng thái" : "Filter by status"}
          value={statusFilter}
          onChange={(e) => setStatusFilter(e.target.value)}
          className="h-10 rounded-md border border-border bg-surface px-3 text-sm text-foreground"
        >
          <option value="">{isVi ? "Tất cả trạng thái" : "All statuses"}</option>
          <option value="draft">Draft</option>
          <option value="in_review">In Review</option>
          <option value="published">Published</option>
          <option value="archived">Archived</option>
        </select>
        <Badge variant="outline">
          {total} {isVi ? "nghề L4" : "occupations"}
        </Badge>
      </div>

      <Card>
        <CardContent className="overflow-x-auto p-0">
          {loading ? (
            <div className="space-y-3 p-6">
              <Skeleton className="h-10 w-full" />
              <Skeleton className="h-10 w-full" />
              <Skeleton className="h-10 w-full" />
            </div>
          ) : items.length === 0 ? (
            <p className="p-6 text-sm text-text-secondary">
              {isVi ? "Không tìm thấy nghề nghiệp L4 phù hợp." : "No matching L4 occupations."}
            </p>
          ) : (
            <table className="w-full text-left text-sm">
              <thead>
                <tr className="border-b border-border bg-surface-muted/50 text-xs text-text-secondary">
                  <th className="px-4 py-3">{isVi ? "Mã nghề" : "Code"}</th>
                  <th className="px-4 py-3">{isVi ? "Tên nghề (VI / EN)" : "Name (VI / EN)"}</th>
                  <th className="px-4 py-3">{isVi ? "Trạng thái" : "Status"}</th>
                  <th className="px-4 py-3">{isVi ? "Thẩm định" : "Verification"}</th>
                  <th className="px-4 py-3">{isVi ? "Hành nghề" : "Regulated"}</th>
                  <th className="px-4 py-3">Ver</th>
                </tr>
              </thead>
              <tbody>
                {items.map((occ) => (
                  <tr key={occ.code} className="border-b border-border/60">
                    <td className="px-4 py-3 font-mono text-xs">{occ.code}</td>
                    <td className="px-4 py-3">
                      <div className="font-medium text-foreground">{occ.name_vi}</div>
                      <div className="text-xs text-text-secondary">{occ.name_en}</div>
                    </td>
                    <td className="px-4 py-3">
                      <Badge variant={occ.status === "published" ? "success" : "outline"}>
                        {occ.status}
                      </Badge>
                    </td>
                    <td className="px-4 py-3">
                      <Badge variant={occ.verification_status === "verified" ? "success" : "warning"}>
                        {occ.verification_status}
                      </Badge>
                    </td>
                    <td className="px-4 py-3">
                      {occ.is_regulated ? (
                        <span className="inline-flex items-center gap-1 text-xs font-medium text-warning">
                          <ShieldCheck className="h-3.5 w-3.5" />
                          {isVi ? "Có điều kiện" : "Regulated"}
                        </span>
                      ) : (
                        <span className="text-xs text-text-muted">—</span>
                      )}
                    </td>
                    <td className="px-4 py-3 font-mono text-xs">v{occ.version}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          )}
        </CardContent>
      </Card>
    </div>
  );
}
