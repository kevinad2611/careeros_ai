"use client";

import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import {
  AlertTriangle,
  ChevronDown,
  ChevronRight,
  Eye,
  EyeOff,
  FolderTree,
  Loader2,
  Plus,
  Save,
  Search,
  Tag,
  Trash2,
} from "lucide-react";
import { useMemo, useState } from "react";
import { toast } from "sonner";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Skeleton } from "@/components/ui/skeleton";
import { Textarea } from "@/components/ui/textarea";
import { apiRequest } from "@/lib/api-client";
import { useI18n } from "@/lib/i18n";
import { cn } from "@/lib/utils";
import { useAdminPermissionsQuery } from "../hooks";

interface TaxonomyAliasItem {
  id: string;
  old_code: string;
  canonical_code: string;
  alias_vi: string | null;
  alias_en: string | null;
  reason: string | null;
  created_at: string;
}

interface TaxonomyNodeItem {
  id: string;
  code: string;
  level: 1 | 2 | 3;
  parent_code: string | null;
  name_vi: string;
  name_en: string;
  description_vi: string | null;
  description_en: string | null;
  legacy_user_class: string;
  sort_order: number;
  is_active: boolean;
  version: number;
  profile_usage_count: number;
  aliases: TaxonomyAliasItem[];
}

interface TaxonomyAdminSummary {
  total_groups: number;
  total_sectors: number;
  total_specializations: number;
  active_nodes: number;
  inactive_nodes: number;
  total_aliases: number;
  nodes: TaxonomyNodeItem[];
}

const LEGACY_CLASSES = [
  "engineer",
  "it_support",
  "ot_engineer",
  "data_analyst",
  "it_manager",
] as const;

export function AdminTaxonomyView() {
  const { isVi } = useI18n();
  const queryClient = useQueryClient();
  const permsQuery = useAdminPermissionsQuery();
  const canWrite = new Set(permsQuery.data?.permissions ?? []).has("master_data:write");

  const [search, setSearch] = useState("");
  const [statusFilter, setStatusFilter] = useState<"all" | "active" | "inactive">("all");
  const [expanded, setExpanded] = useState<Record<string, boolean>>({});
  const [selectedId, setSelectedId] = useState<string | null>(null);
  const [creatingMode, setCreatingMode] = useState<{
    level: 1 | 2 | 3;
    parentCode: string | null;
  } | null>(null);

  // Create / Edit form state
  const [formCode, setFormCode] = useState("");
  const [formNameVi, setFormNameVi] = useState("");
  const [formNameEn, setFormNameEn] = useState("");
  const [formDescVi, setFormDescVi] = useState("");
  const [formDescEn, setFormDescEn] = useState("");
  const [formLegacyClass, setFormLegacyClass] = useState("engineer");
  const [formSortOrder, setFormSortOrder] = useState("0");
  const [formActive, setFormActive] = useState(true);
  const [formReason, setFormReason] = useState("");

  // Alias form state
  const [aliasCode, setAliasCode] = useState("");
  const [aliasVi, setAliasVi] = useState("");
  const [aliasEn, setAliasEn] = useState("");

  const summaryQuery = useQuery<TaxonomyAdminSummary>({
    queryKey: ["admin", "taxonomy"],
    queryFn: async () => {
      const res = await apiRequest<TaxonomyAdminSummary>("/admin/taxonomy", { method: "GET" });
      return res.data;
    },
  });

  const nodes = useMemo(() => summaryQuery.data?.nodes ?? [], [summaryQuery.data?.nodes]);
  const selectedNode = useMemo(
    () => nodes.find((n) => n.id === selectedId) ?? null,
    [nodes, selectedId],
  );

  function selectNode(node: TaxonomyNodeItem) {
    setCreatingMode(null);
    setSelectedId(node.id);
    setFormCode(node.code);
    setFormNameVi(node.name_vi);
    setFormNameEn(node.name_en);
    setFormDescVi(node.description_vi ?? "");
    setFormDescEn(node.description_en ?? "");
    setFormLegacyClass(node.legacy_user_class);
    setFormSortOrder(String(node.sort_order));
    setFormActive(node.is_active);
    setFormReason("");
  }

  function startCreate(level: 1 | 2 | 3, parentCode: string | null) {
    setSelectedId(null);
    setCreatingMode({ level, parentCode });
    setFormCode("");
    setFormNameVi("");
    setFormNameEn("");
    setFormDescVi("");
    setFormDescEn("");
    setFormLegacyClass("engineer");
    setFormSortOrder("0");
    setFormActive(true);
    setFormReason("");
  }

  const createMutation = useMutation({
    mutationFn: async () => {
      if (!creatingMode) throw new Error("Missing create context");
      const res = await apiRequest<TaxonomyNodeItem>("/admin/taxonomy/nodes", {
        method: "POST",
        body: {
          code: formCode.trim().toLowerCase(),
          level: creatingMode.level,
          parent_code: creatingMode.parentCode,
          name_vi: formNameVi.trim(),
          name_en: formNameEn.trim(),
          description_vi: formDescVi.trim() || null,
          description_en: formDescEn.trim() || null,
          legacy_user_class: formLegacyClass,
          sort_order: Number(formSortOrder || 0),
          is_active: formActive,
        },
      });
      return res.data;
    },
    onSuccess: (created) => {
      queryClient.invalidateQueries({ queryKey: ["admin", "taxonomy"] });
      queryClient.invalidateQueries({ queryKey: ["users", "career-taxonomy"] });
      selectNode(created);
      toast.success(
        isVi
          ? `Đã tạo thành công mã ngành "${created.code}" và ghi nhật ký quản trị.`
          : `Created taxonomy node "${created.code}" and logged audit event.`,
      );
    },
    onError: (err) => toast.error(err instanceof Error ? err.message : "Create failed"),
  });

  const updateMutation = useMutation({
    mutationFn: async () => {
      if (!selectedNode) throw new Error("No node selected");
      const res = await apiRequest<TaxonomyNodeItem>(`/admin/taxonomy/nodes/${selectedNode.id}`, {
        method: "PATCH",
        body: {
          name_vi: formNameVi.trim(),
          name_en: formNameEn.trim(),
          description_vi: formDescVi.trim() || null,
          description_en: formDescEn.trim() || null,
          legacy_user_class: formLegacyClass,
          sort_order: Number(formSortOrder || 0),
          is_active: formActive,
          reason: formReason.trim() || undefined,
        },
      });
      return res.data;
    },
    onSuccess: (updated) => {
      queryClient.invalidateQueries({ queryKey: ["admin", "taxonomy"] });
      queryClient.invalidateQueries({ queryKey: ["users", "career-taxonomy"] });
      setFormReason("");
      toast.success(
        isVi
          ? `Đã cập nhật "${updated.code}" (v${updated.version}).`
          : `Updated "${updated.code}" (v${updated.version}).`,
      );
    },
    onError: (err) => toast.error(err instanceof Error ? err.message : "Update failed"),
  });

  const deleteMutation = useMutation({
    mutationFn: async (nodeId: string) => {
      await apiRequest(`/admin/taxonomy/nodes/${nodeId}`, { method: "DELETE" });
    },
    onSuccess: () => {
      setSelectedId(null);
      queryClient.invalidateQueries({ queryKey: ["admin", "taxonomy"] });
      queryClient.invalidateQueries({ queryKey: ["users", "career-taxonomy"] });
      toast.success(isVi ? "Đã xóa mềm node ngành nghề." : "Taxonomy node soft-deleted.");
    },
    onError: (err) => toast.error(err instanceof Error ? err.message : "Delete failed"),
  });

  const addAliasMutation = useMutation({
    mutationFn: async () => {
      if (!selectedNode) throw new Error("No node selected");
      await apiRequest("/admin/taxonomy/aliases", {
        method: "POST",
        body: {
          old_code: aliasCode.trim().toLowerCase(),
          canonical_code: selectedNode.code,
          alias_vi: aliasVi.trim() || null,
          alias_en: aliasEn.trim() || null,
        },
      });
    },
    onSuccess: () => {
      setAliasCode("");
      setAliasVi("");
      setAliasEn("");
      queryClient.invalidateQueries({ queryKey: ["admin", "taxonomy"] });
      queryClient.invalidateQueries({ queryKey: ["users", "career-taxonomy"] });
      toast.success(isVi ? "Đã thêm alias tìm kiếm & ánh xạ mã." : "Alias added.");
    },
    onError: (err) => toast.error(err instanceof Error ? err.message : "Failed to add alias"),
  });

  const deleteAliasMutation = useMutation({
    mutationFn: async (aliasId: string) => {
      await apiRequest(`/admin/taxonomy/aliases/${aliasId}`, { method: "DELETE" });
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["admin", "taxonomy"] });
      queryClient.invalidateQueries({ queryKey: ["users", "career-taxonomy"] });
      toast.success(isVi ? "Đã xóa alias." : "Alias removed.");
    },
    onError: (err) => toast.error(err instanceof Error ? err.message : "Failed to delete alias"),
  });

  const filteredNodes = useMemo(() => {
    const q = search.trim().toLowerCase();
    return nodes.filter((n) => {
      if (statusFilter === "active" && !n.is_active) return false;
      if (statusFilter === "inactive" && n.is_active) return false;
      if (!q) return true;
      const hay = [
        n.code,
        n.name_vi,
        n.name_en,
        ...n.aliases.flatMap((a) => [a.old_code, a.alias_vi ?? "", a.alias_en ?? ""]),
      ]
        .join(" ")
        .toLowerCase();
      return hay.includes(q);
    });
  }, [nodes, search, statusFilter]);

  const l1Nodes = useMemo(() => nodes.filter((n) => n.level === 1), [nodes]);
  const childrenMap = useMemo(() => {
    const map: Record<string, TaxonomyNodeItem[]> = {};
    for (const n of nodes) {
      if (n.parent_code) {
        const bucket = map[n.parent_code] ?? [];
        bucket.push(n);
        map[n.parent_code] = bucket;
      }
    }
    return map;
  }, [nodes]);

  const visibleIdSet = useMemo(() => new Set(filteredNodes.map((n) => n.id)), [filteredNodes]);

  const summary = summaryQuery.data;

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-start justify-between gap-3">
        <div>
          <h1 className="flex items-center gap-2 text-2xl font-bold tracking-tight text-foreground">
            <FolderTree className="h-6 w-6 text-primary" />
            {isVi
              ? "Quản trị Master Data Ngành nghề (3 Cấp độ)"
              : "Career Taxonomy Master Data (3 Levels)"}
          </h1>
          <p className="mt-1 text-sm text-text-secondary">
            {isVi
              ? "CRUD an toàn theo CR-CP-001/TAX: thêm/sửa nhãn VI-EN, quản lý alias tìm kiếm, ẩn mà không phá dữ liệu hồ sơ lịch sử."
              : "Safe CRUD under CR-CP-001/TAX: manage VI/EN labels, search aliases, and visibility without breaking historical profiles."}
          </p>
        </div>
        {canWrite ? (
          <Button type="button" onClick={() => startCreate(1, null)}>
            <Plus className="mr-1.5 h-4 w-4" />
            {isVi ? "Thêm Nhóm ngành (Cấp 1)" : "Add Group (L1)"}
          </Button>
        ) : null}
      </div>

      {summary ? (
        <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-4">
          <Card>
            <CardContent className="p-4">
              <p className="text-xs text-text-secondary">{isVi ? "Cấu trúc chuẩn" : "Hierarchy"}</p>
              <p className="mt-1 font-mono text-lg font-bold text-foreground">
                {summary.total_groups} / {summary.total_sectors} / {summary.total_specializations}
              </p>
            </CardContent>
          </Card>
          <Card>
            <CardContent className="p-4">
              <p className="text-xs text-text-secondary">{isVi ? "Đang hiển thị" : "Active Nodes"}</p>
              <p className="mt-1 font-mono text-lg font-bold text-success">{summary.active_nodes}</p>
            </CardContent>
          </Card>
          <Card>
            <CardContent className="p-4">
              <p className="text-xs text-text-secondary">{isVi ? "Đã ẩn (Lưu trữ)" : "Inactive"}</p>
              <p className="mt-1 font-mono text-lg font-bold text-warning">
                {summary.inactive_nodes}
              </p>
            </CardContent>
          </Card>
          <Card>
            <CardContent className="p-4">
              <p className="text-xs text-text-secondary">{isVi ? "Alias & Mã cũ" : "Aliases"}</p>
              <p className="mt-1 font-mono text-lg font-bold text-primary">
                {summary.total_aliases}
              </p>
            </CardContent>
          </Card>
        </div>
      ) : null}

      {summaryQuery.isLoading ? (
        <Skeleton className="h-96 w-full" />
      ) : (
        <div className="grid gap-5 lg:grid-cols-[1.1fr_1fr]">
          {/* Left column: Collapsible 3-level tree */}
          <Card className="min-w-0">
            <CardHeader className="space-y-3 pb-3">
              <div className="relative">
                <Search className="pointer-events-none absolute left-3 top-2.5 h-4 w-4 text-text-muted" />
                <Input
                  value={search}
                  onChange={(e) => setSearch(e.target.value)}
                  placeholder={
                    isVi
                      ? "Tìm theo mã, tên tiếng Việt/Anh hoặc alias..."
                      : "Search by code, VI/EN name, or alias..."
                  }
                  className="pl-9 text-sm"
                />
              </div>
              <div className="flex flex-wrap gap-1.5">
                {(["all", "active", "inactive"] as const).map((st) => (
                  <Button
                    key={st}
                    type="button"
                    size="sm"
                    variant={statusFilter === st ? "default" : "outline"}
                    onClick={() => setStatusFilter(st)}
                  >
                    {st === "all"
                      ? isVi
                        ? "Tất cả"
                        : "All"
                      : st === "active"
                        ? isVi
                          ? "Đang hiển thị"
                          : "Active"
                        : isVi
                          ? "Đã ẩn"
                          : "Inactive"}
                  </Button>
                ))}
              </div>
            </CardHeader>
            <CardContent className="max-h-[640px] space-y-2 overflow-y-auto pr-2">
              {search.trim() || statusFilter !== "all" ? (
                filteredNodes.length === 0 ? (
                  <p className="py-6 text-center text-xs text-text-secondary">
                    {isVi ? "Không tìm thấy mục nào." : "No matching nodes."}
                  </p>
                ) : (
                  filteredNodes.map((n) => (
                    <button
                      key={n.id}
                      type="button"
                      onClick={() => selectNode(n)}
                      className={cn(
                        "flex w-full items-center justify-between gap-2 rounded-lg border px-3 py-2 text-left text-xs transition-colors",
                        selectedId === n.id
                          ? "border-primary bg-primary-soft"
                          : "border-border hover:border-primary/40",
                      )}
                    >
                      <div className="min-w-0">
                        <div className="flex items-center gap-1.5">
                          <Badge variant="outline" className="text-[10px]">
                            L{n.level}
                          </Badge>
                          <span className="truncate font-semibold text-foreground">
                            {isVi ? n.name_vi : n.name_en}
                          </span>
                        </div>
                        <p className="truncate font-mono text-[11px] text-text-secondary">
                          {n.code}
                        </p>
                      </div>
                      <div className="flex shrink-0 items-center gap-1.5">
                        {!n.is_active ? (
                          <Badge variant="warning" className="text-[10px]">
                            {isVi ? "Ẩn" : "Hidden"}
                          </Badge>
                        ) : null}
                        {n.profile_usage_count > 0 ? (
                          <Badge variant="ai" className="text-[10px]">
                            {n.profile_usage_count} {isVi ? "hồ sơ" : "profiles"}
                          </Badge>
                        ) : null}
                      </div>
                    </button>
                  ))
                )
              ) : (
                l1Nodes.map((g) => {
                  const sectors = childrenMap[g.code] ?? [];
                  const isGroupOpen = expanded[g.code] ?? true;
                  return (
                    <div key={g.id} className="rounded-lg border border-border bg-surface p-2">
                      <div className="flex items-center justify-between gap-1">
                        <button
                          type="button"
                          onClick={() =>
                            setExpanded((prev) => ({ ...prev, [g.code]: !isGroupOpen }))
                          }
                          className="p-1 text-text-secondary hover:text-foreground"
                          aria-label="Toggle group"
                        >
                          {isGroupOpen ? (
                            <ChevronDown className="h-4 w-4" />
                          ) : (
                            <ChevronRight className="h-4 w-4" />
                          )}
                        </button>
                        <button
                          type="button"
                          onClick={() => selectNode(g)}
                          className={cn(
                            "flex flex-1 items-center justify-between gap-2 rounded-md px-2 py-1 text-left text-xs font-semibold",
                            selectedId === g.id ? "bg-primary-soft text-primary" : "hover:bg-surface-muted",
                          )}
                        >
                          <span>{isVi ? g.name_vi : g.name_en}</span>
                          <Badge variant="outline" className="text-[10px]">
                            L1 · {sectors.length}
                          </Badge>
                        </button>
                        {canWrite ? (
                          <Button
                            type="button"
                            size="sm"
                            variant="ghost"
                            className="h-7 px-2 text-[11px]"
                            onClick={() => startCreate(2, g.code)}
                          >
                            + L2
                          </Button>
                        ) : null}
                      </div>

                      {isGroupOpen ? (
                        <div className="mt-1.5 space-y-1.5 pl-5">
                          {sectors.map((s) => {
                            const specs = childrenMap[s.code] ?? [];
                            const isSecOpen = expanded[s.code] ?? false;
                            return (
                              <div key={s.id} className="rounded-md border border-border/70 p-1.5">
                                <div className="flex items-center justify-between gap-1">
                                  <button
                                    type="button"
                                    onClick={() =>
                                      setExpanded((prev) => ({ ...prev, [s.code]: !isSecOpen }))
                                    }
                                    className="p-0.5 text-text-secondary hover:text-foreground"
                                    aria-label="Toggle sector"
                                  >
                                    {isSecOpen ? (
                                      <ChevronDown className="h-3.5 w-3.5" />
                                    ) : (
                                      <ChevronRight className="h-3.5 w-3.5" />
                                    )}
                                  </button>
                                  <button
                                    type="button"
                                    onClick={() => selectNode(s)}
                                    className={cn(
                                      "flex flex-1 items-center justify-between gap-2 rounded px-2 py-1 text-left text-xs font-medium",
                                      selectedId === s.id
                                        ? "bg-primary-soft text-primary"
                                        : "hover:bg-surface-muted",
                                    )}
                                  >
                                    <span className="truncate">
                                      {isVi ? s.name_vi : s.name_en}
                                    </span>
                                    <span className="shrink-0 font-mono text-[10px] text-text-secondary">
                                      {specs.length}
                                    </span>
                                  </button>
                                  {canWrite ? (
                                    <Button
                                      type="button"
                                      size="sm"
                                      variant="ghost"
                                      className="h-6 px-1.5 text-[10px]"
                                      onClick={() => startCreate(3, s.code)}
                                    >
                                      + L3
                                    </Button>
                                  ) : null}
                                </div>

                                {isSecOpen ? (
                                  <div className="mt-1 space-y-1 pl-5">
                                    {specs
                                      .filter((sp) => visibleIdSet.has(sp.id))
                                      .map((sp) => (
                                        <button
                                          key={sp.id}
                                          type="button"
                                          onClick={() => selectNode(sp)}
                                          className={cn(
                                            "flex w-full items-center justify-between gap-2 rounded px-2 py-1 text-left text-xs",
                                            selectedId === sp.id
                                              ? "bg-primary-soft font-semibold text-primary"
                                              : "text-text-secondary hover:bg-surface-muted hover:text-foreground",
                                          )}
                                        >
                                          <span className="truncate">
                                            {isVi ? sp.name_vi : sp.name_en}
                                          </span>
                                          <div className="flex shrink-0 items-center gap-1">
                                            {!sp.is_active ? (
                                              <EyeOff className="h-3 w-3 text-warning" />
                                            ) : null}
                                            {sp.profile_usage_count > 0 ? (
                                              <Badge variant="ai" className="text-[10px]">
                                                {sp.profile_usage_count}
                                              </Badge>
                                            ) : null}
                                          </div>
                                        </button>
                                      ))}
                                  </div>
                                ) : null}
                              </div>
                            );
                          })}
                        </div>
                      ) : null}
                    </div>
                  );
                })
              )}
            </CardContent>
          </Card>

          {/* Right column: Inspector & CRUD form */}
          <Card className="min-w-0">
            <CardHeader className="pb-3">
              <CardTitle className="text-base">
                {creatingMode
                  ? isVi
                    ? `Tạo mới mục Cấp ${creatingMode.level}`
                    : `Create Level ${creatingMode.level} Node`
                  : selectedNode
                    ? `${isVi ? "Chi tiết" : "Inspector"} · ${selectedNode.code}`
                    : isVi
                      ? "Chọn một mục bên trái để xem hoặc chỉnh sửa"
                      : "Select a node on the left to inspect or edit"}
              </CardTitle>
            </CardHeader>
            <CardContent className="space-y-4">
              {!creatingMode && !selectedNode ? (
                <p className="py-12 text-center text-sm text-text-secondary">
                  {isVi
                    ? "Bấm vào bất kỳ Nhóm ngành (L1), Ngành nghề (L2) hoặc Chuyên ngành (L3) để chỉnh sửa song ngữ VI/EN, quản lý alias hoặc bật/tắt hiển thị."
                    : "Click any Group (L1), Sector (L2), or Specialization (L3) to edit VI/EN labels, manage aliases, or toggle visibility."}
                </p>
              ) : (
                <>
                  {selectedNode && selectedNode.profile_usage_count > 0 ? (
                    <div className="flex items-start gap-2 rounded-lg border border-warning/40 bg-warning/10 p-3 text-xs text-foreground">
                      <AlertTriangle className="mt-0.5 h-4 w-4 shrink-0 text-warning" />
                      <span>
                        {isVi
                          ? `Đang có ${selectedNode.profile_usage_count} hồ sơ người dùng tham chiếu mã này. Hệ thống khóa mã code và chặn xóa cứng; bạn chỉ có thể ẩn khỏi danh sách chọn mới.`
                          : `${selectedNode.profile_usage_count} user profile(s) reference this code. Code is immutable and hard-delete is blocked; deactivate to hide from new selections.`}
                      </span>
                    </div>
                  ) : null}

                  <div className="grid gap-3 sm:grid-cols-2">
                    <div className="space-y-1">
                      <Label className="text-xs">
                        {isVi ? "Mã định danh (slug)" : "Code (slug)"}
                      </Label>
                      <Input
                        value={formCode}
                        disabled={!creatingMode}
                        onChange={(e) => setFormCode(e.target.value)}
                        placeholder="cloud-devops-sre"
                        className="font-mono text-xs"
                      />
                    </div>
                    <div className="space-y-1">
                      <Label className="text-xs">
                        {isVi ? "Ánh xạ Legacy User Class" : "Legacy User Class"}
                      </Label>
                      <select
                        value={formLegacyClass}
                        disabled={!canWrite}
                        onChange={(e) => setFormLegacyClass(e.target.value)}
                        className="flex h-10 w-full rounded-md border border-border bg-surface px-3 py-2 text-xs text-foreground"
                      >
                        {LEGACY_CLASSES.map((cls) => (
                          <option key={cls} value={cls}>
                            {cls}
                          </option>
                        ))}
                      </select>
                    </div>
                  </div>

                  <div className="grid gap-3 sm:grid-cols-2">
                    <div className="space-y-1">
                      <Label className="text-xs">{isVi ? "Tên tiếng Việt *" : "Vietnamese Name *"}</Label>
                      <Input
                        value={formNameVi}
                        disabled={!canWrite}
                        onChange={(e) => setFormNameVi(e.target.value)}
                      />
                    </div>
                    <div className="space-y-1">
                      <Label className="text-xs">{isVi ? "Tên tiếng Anh *" : "English Name *"}</Label>
                      <Input
                        value={formNameEn}
                        disabled={!canWrite}
                        onChange={(e) => setFormNameEn(e.target.value)}
                      />
                    </div>
                  </div>

                  <div className="grid gap-3 sm:grid-cols-2">
                    <div className="space-y-1">
                      <Label className="text-xs">{isVi ? "Mô tả ngắn (VI)" : "Description (VI)"}</Label>
                      <Textarea
                        rows={2}
                        value={formDescVi}
                        disabled={!canWrite}
                        onChange={(e) => setFormDescVi(e.target.value)}
                      />
                    </div>
                    <div className="space-y-1">
                      <Label className="text-xs">{isVi ? "Mô tả ngắn (EN)" : "Description (EN)"}</Label>
                      <Textarea
                        rows={2}
                        value={formDescEn}
                        disabled={!canWrite}
                        onChange={(e) => setFormDescEn(e.target.value)}
                      />
                    </div>
                  </div>

                  <div className="grid gap-3 sm:grid-cols-2">
                    <div className="space-y-1">
                      <Label className="text-xs">{isVi ? "Thứ tự hiển thị" : "Sort Order"}</Label>
                      <Input
                        type="number"
                        value={formSortOrder}
                        disabled={!canWrite}
                        onChange={(e) => setFormSortOrder(e.target.value)}
                      />
                    </div>
                    <div className="flex items-end pb-2">
                      <label className="flex items-center gap-2 text-xs font-medium text-foreground">
                        <input
                          type="checkbox"
                          checked={formActive}
                          disabled={!canWrite}
                          onChange={(e) => setFormActive(e.target.checked)}
                        />
                        {formActive ? (
                          <span className="inline-flex items-center gap-1 text-success">
                            <Eye className="h-3.5 w-3.5" />
                            {isVi ? "Hiển thị cho lựa chọn mới" : "Visible for new selections"}
                          </span>
                        ) : (
                          <span className="inline-flex items-center gap-1 text-warning">
                            <EyeOff className="h-3.5 w-3.5" />
                            {isVi ? "Đang ẩn (giữ dữ liệu lịch sử)" : "Hidden (history preserved)"}
                          </span>
                        )}
                      </label>
                    </div>
                  </div>

                  {selectedNode && canWrite ? (
                    <div className="space-y-1">
                      <Label className="text-xs">
                        {isVi ? "Lý do thay đổi (ghi audit)" : "Change Reason (Audit)"}
                      </Label>
                      <Input
                        value={formReason}
                        onChange={(e) => setFormReason(e.target.value)}
                        placeholder={
                          isVi ? "VD: Chuẩn hóa tên chuyên ngành..." : "e.g. Standardize label..."
                        }
                      />
                    </div>
                  ) : null}

                  {canWrite ? (
                    <div className="flex flex-wrap items-center justify-between gap-2 pt-1">
                      {creatingMode ? (
                        <Button
                          type="button"
                          disabled={
                            createMutation.isPending ||
                            !formCode.trim() ||
                            !formNameVi.trim() ||
                            !formNameEn.trim()
                          }
                          onClick={() => createMutation.mutate()}
                        >
                          {createMutation.isPending ? (
                            <Loader2 className="mr-1.5 h-4 w-4 animate-spin" />
                          ) : (
                            <Plus className="mr-1.5 h-4 w-4" />
                          )}
                          {isVi ? "Tạo mục mới" : "Create Node"}
                        </Button>
                      ) : (
                        <>
                          <Button
                            type="button"
                            disabled={updateMutation.isPending}
                            onClick={() => updateMutation.mutate()}
                          >
                            {updateMutation.isPending ? (
                              <Loader2 className="mr-1.5 h-4 w-4 animate-spin" />
                            ) : (
                              <Save className="mr-1.5 h-4 w-4" />
                            )}
                            {isVi ? "Lưu thay đổi" : "Save Changes"}
                          </Button>
                          {selectedNode ? (
                            <Button
                              type="button"
                              variant="outline"
                              disabled={
                                deleteMutation.isPending || selectedNode.profile_usage_count > 0
                              }
                              onClick={() => {
                                if (
                                  window.confirm(
                                    isVi
                                      ? `Xác nhận xóa mềm "${selectedNode.code}"?`
                                      : `Confirm soft-delete "${selectedNode.code}"?`,
                                  )
                                ) {
                                  deleteMutation.mutate(selectedNode.id);
                                }
                              }}
                            >
                              <Trash2 className="mr-1.5 h-4 w-4 text-error" />
                              {isVi ? "Xóa mềm" : "Soft Delete"}
                            </Button>
                          ) : null}
                        </>
                      )}
                    </div>
                  ) : null}

                  {/* Aliases manager for existing node */}
                  {selectedNode ? (
                    <div className="space-y-2.5 border-t border-border pt-4">
                      <p className="flex items-center gap-1.5 text-xs font-semibold text-foreground">
                        <Tag className="h-3.5 w-3.5 text-primary" />
                        {isVi
                          ? `Alias tìm kiếm & Mã ánh xạ cũ (${selectedNode.aliases.length})`
                          : `Search Aliases & Legacy Code Mappings (${selectedNode.aliases.length})`}
                      </p>
                      {selectedNode.aliases.length > 0 ? (
                        <div className="flex flex-wrap gap-1.5">
                          {selectedNode.aliases.map((a) => (
                            <Badge key={a.id} variant="outline" className="gap-1.5 text-[11px]">
                              <span className="font-mono">{a.old_code}</span>
                              {a.alias_vi ? <span>· {a.alias_vi}</span> : null}
                              {canWrite ? (
                                <button
                                  type="button"
                                  onClick={() => deleteAliasMutation.mutate(a.id)}
                                  className="text-text-secondary hover:text-error"
                                  aria-label="Delete alias"
                                >
                                  ×
                                </button>
                              ) : null}
                            </Badge>
                          ))}
                        </div>
                      ) : (
                        <p className="text-xs text-text-secondary">
                          {isVi ? "Chưa có alias nào." : "No aliases configured."}
                        </p>
                      )}

                      {canWrite ? (
                        <div className="grid gap-2 sm:grid-cols-3">
                          <Input
                            value={aliasCode}
                            onChange={(e) => setAliasCode(e.target.value)}
                            placeholder="slug-alias"
                            className="h-8 font-mono text-xs"
                          />
                          <Input
                            value={aliasVi}
                            onChange={(e) => setAliasVi(e.target.value)}
                            placeholder={isVi ? "Từ khóa VI" : "VI keyword"}
                            className="h-8 text-xs"
                          />
                          <div className="flex gap-1.5">
                            <Input
                              value={aliasEn}
                              onChange={(e) => setAliasEn(e.target.value)}
                              placeholder={isVi ? "Từ khóa EN" : "EN keyword"}
                              className="h-8 text-xs"
                            />
                            <Button
                              type="button"
                              size="sm"
                              className="h-8 shrink-0"
                              disabled={addAliasMutation.isPending || !aliasCode.trim()}
                              onClick={() => addAliasMutation.mutate()}
                            >
                              +
                            </Button>
                          </div>
                        </div>
                      ) : null}
                    </div>
                  ) : null}
                </>
              )}
            </CardContent>
          </Card>
        </div>
      )}
    </div>
  );
}
