"use client";

import { GitBranch, Network, RefreshCw, ShieldAlert, Table2 } from "lucide-react";
import { useCallback, useEffect, useState } from "react";
import { toast } from "sonner";
import { z } from "zod";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Skeleton } from "@/components/ui/skeleton";
import { apiRequest, ApiClientError } from "@/lib/api-client";
import { useI18n } from "@/lib/i18n";
import { useAdminPermissionsQuery } from "../hooks";

const pathNodeSchema = z.object({
  id: z.string(),
  label_vi: z.string(),
  label_en: z.string(),
  track_type: z.string(),
  pos_x: z.number(),
  pos_y: z.number(),
});

const pathEdgeSchema = z.object({
  id: z.string(),
  from_node_id: z.string(),
  to_node_id: z.string(),
  edge_type: z.enum(["promotion", "lateral", "pivot"]),
  min_months: z.number(),
  required_skills: z.array(z.string()),
  required_evidence: z.array(z.string()),
  notes_vi: z.string().nullable().optional(),
  notes_en: z.string().nullable().optional(),
});

const regRuleSchema = z.object({
  id: z.string().nullable().optional(),
  jurisdiction: z.string(),
  license_name_vi: z.string(),
  license_name_en: z.string(),
  issuing_authority: z.string().nullable().optional(),
  verification_status: z.string(),
  source_url: z.string().nullable().optional(),
});

const pathGraphSchema = z.object({
  occupation_code: z.string(),
  path_version_id: z.string().nullable().optional(),
  version: z.number(),
  status: z.string(),
  nodes: z.array(pathNodeSchema),
  edges: z.array(pathEdgeSchema),
  regulatory_rules: z.array(regRuleSchema),
});

type PathGraphData = z.infer<typeof pathGraphSchema>;

const OCCUPATION_CHOICES = [
  { code: "ot-technician", label_vi: "Kỹ thuật viên OT (IC & Quản lý)", label_en: "OT Technician (IC & Management)" },
  { code: "registered-nurse", label_vi: "Điều dưỡng viên (Có điều kiện hành nghề)", label_en: "Registered Nurse (Regulated)" },
  { code: "general-laborer", label_vi: "Lao động phổ thông", label_en: "General Laborer" },
  { code: "sales-executive", label_vi: "Nhân viên Kinh doanh", label_en: "Sales Executive" },
  { code: "school-teacher", label_vi: "Giáo viên", label_en: "Teacher" },
  { code: "culinary-chef", label_vi: "Đầu bếp", label_en: "Chef" },
  { code: "student-entry", label_vi: "Sinh viên / Mới tốt nghiệp", label_en: "Student / Fresh Graduate" },
];

export function AdminCareerPathsView() {
  const { locale } = useI18n();
  const isVi = locale === "vi";
  const permsQuery = useAdminPermissionsQuery();
  const canRead = Boolean(permsQuery.data?.permissions.includes("master_data:read"));

  const [selectedCode, setSelectedCode] = useState("ot-technician");
  const [viewMode, setViewMode] = useState<"graph" | "table">("graph");
  const [data, setData] = useState<PathGraphData | null>(null);
  const [loading, setLoading] = useState(true);

  const loadGraph = useCallback(async () => {
    if (!canRead) return;
    setLoading(true);
    try {
      const res = await apiRequest(`/career-domain/occupations/${selectedCode}/paths`, {
        method: "GET",
        schema: pathGraphSchema,
      });
      setData(res.data);
    } catch (err) {
      toast.error(
        err instanceof ApiClientError
          ? err.message
          : isVi
            ? "Không thể tải đồ thị lộ trình nghề nghiệp."
            : "Failed to load career path graph."
      );
    } finally {
      setLoading(false);
    }
  }, [canRead, isVi, selectedCode]);

  useEffect(() => {
    void loadGraph();
  }, [loadGraph]);

  if (!canRead) {
    return (
      <Card>
        <CardContent className="p-6 text-sm text-text-secondary">
          {isVi
            ? "Tài khoản chưa có quyền master_data:read để xem Đồ thị Lộ trình."
            : "Your account lacks master_data:read permission."}
        </CardContent>
      </Card>
    );
  }

  const nodeMap = new Map((data?.nodes ?? []).map((n) => [n.id, n]));

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h1 className="flex items-center gap-2 text-2xl font-bold text-foreground">
            <GitBranch className="h-6 w-6 text-primary" />
            {isVi ? "Đồ thị Lộ trình & Điều kiện Hành nghề" : "Career Path Graph & Licensing Rules"}
          </h1>
          <p className="text-sm text-text-secondary">
            {isVi
              ? "Hỗ trợ đa nhánh (IC / Quản lý / Chuyển nghề), kiểm tra DAG không chu trình thăng tiến, kèm Bảng dữ liệu tương đương đạt chuẩn bàn phím."
              : "Supports multi-branch tracks (IC / Management / Pivot), DAG promotion cycle prevention, and an equivalent keyboard-accessible Table View."}
          </p>
        </div>
        <div className="flex flex-wrap items-center gap-2">
          <select
            aria-label={isVi ? "Chọn nghề nghiệp L4" : "Select L4 Occupation"}
            value={selectedCode}
            onChange={(e) => setSelectedCode(e.target.value)}
            className="h-9 rounded-md border border-border bg-surface px-3 text-sm text-foreground"
          >
            {OCCUPATION_CHOICES.map((c) => (
              <option key={c.code} value={c.code}>
                {isVi ? c.label_vi : c.label_en}
              </option>
            ))}
          </select>
          <div className="inline-flex rounded-md border border-border bg-surface p-0.5">
            <Button
              size="sm"
              variant={viewMode === "graph" ? "default" : "ghost"}
              onClick={() => setViewMode("graph")}
              aria-pressed={viewMode === "graph"}
            >
              <Network className="mr-1.5 h-3.5 w-3.5" />
              {isVi ? "Sơ đồ" : "Graph"}
            </Button>
            <Button
              size="sm"
              variant={viewMode === "table" ? "default" : "ghost"}
              onClick={() => setViewMode("table")}
              aria-pressed={viewMode === "table"}
            >
              <Table2 className="mr-1.5 h-3.5 w-3.5" />
              {isVi ? "Bảng tương đương" : "Table View"}
            </Button>
          </div>
          <Button size="sm" variant="outline" onClick={() => void loadGraph()}>
            <RefreshCw className="mr-1.5 h-3.5 w-3.5" />
            {isVi ? "Làm mới" : "Refresh"}
          </Button>
        </div>
      </div>

      {loading ? (
        <Skeleton className="h-64 w-full" />
      ) : data ? (
        <>
          <div className="flex flex-wrap items-center gap-2">
            <Badge variant="outline" className="font-mono text-xs">
              {data.occupation_code} · v{data.version}
            </Badge>
            <Badge variant={data.status === "published" ? "success" : "warning"}>
              {data.status}
            </Badge>
            <Badge variant="outline">
              {data.nodes.length} {isVi ? "nút vai trò" : "nodes"} · {data.edges.length}{" "}
              {isVi ? "nhánh chuyển tiếp" : "transitions"}
            </Badge>
          </div>

          {viewMode === "graph" ? (
            <Card>
              <CardHeader>
                <CardTitle className="text-base">
                  {isVi ? "Sơ đồ Đa nhánh (IC / Quản lý / Thực hành)" : "Multi-Branch Career Graph"}
                </CardTitle>
              </CardHeader>
              <CardContent>
                {data.nodes.length === 0 ? (
                  <p className="text-sm text-text-secondary">
                    {isVi
                      ? "Chưa có bản nháp đồ thị cho nghề này. Dùng API /admin/career-paths để khởi tạo."
                      : "No career path draft yet for this occupation."}
                  </p>
                ) : (
                  <div className="grid gap-4 md:grid-cols-3">
                    {data.nodes.map((node) => {
                      const outgoing = data.edges.filter((e) => e.from_node_id === node.id);
                      return (
                        <div
                          key={node.id}
                          className="rounded-lg border border-border bg-surface p-4 shadow-sm"
                        >
                          <div className="flex items-center justify-between gap-2">
                            <span className="text-sm font-semibold text-foreground">
                              {isVi ? node.label_vi : node.label_en}
                            </span>
                            <Badge variant="outline" className="font-mono text-[10px] uppercase">
                              {node.track_type}
                            </Badge>
                          </div>
                          {outgoing.length > 0 ? (
                            <ul className="mt-3 space-y-2 border-t border-border/60 pt-2.5 text-xs">
                              {outgoing.map((edge) => {
                                const target = nodeMap.get(edge.to_node_id);
                                return (
                                  <li key={edge.id} className="space-y-0.5 text-text-secondary">
                                    <div className="font-medium text-primary">
                                      → {target ? (isVi ? target.label_vi : target.label_en) : edge.to_node_id}{" "}
                                      ({edge.edge_type} · ≥{edge.min_months}m)
                                    </div>
                                    {edge.required_skills.length > 0 ? (
                                      <div className="text-[11px]">
                                        {isVi ? "Kỹ năng:" : "Skills:"} {edge.required_skills.join(", ")}
                                      </div>
                                    ) : null}
                                  </li>
                                );
                              })}
                            </ul>
                          ) : (
                            <p className="mt-2 text-xs text-text-muted">
                              {isVi ? "Mục tiêu đầu nhánh (Senior/Leadership)" : "Track destination node"}
                            </p>
                          )}
                        </div>
                      );
                    })}
                  </div>
                )}
              </CardContent>
            </Card>
          ) : (
            <Card>
              <CardHeader>
                <CardTitle className="text-base">
                  {isVi ? "Bảng Chuyển tiếp Lộ trình (Table View tương đương)" : "Career Transitions (Equivalent Table View)"}
                </CardTitle>
              </CardHeader>
              <CardContent className="overflow-x-auto">
                {data.edges.length === 0 ? (
                  <p className="text-sm text-text-secondary">
                    {isVi ? "Chưa có nhánh chuyển tiếp." : "No transitions defined."}
                  </p>
                ) : (
                  <table className="w-full text-left text-sm">
                    <thead>
                      <tr className="border-b border-border text-xs text-text-secondary">
                        <th className="py-2 pr-4">{isVi ? "Từ vị trí" : "From"}</th>
                        <th className="py-2 pr-4">{isVi ? "Đến vị trí" : "To"}</th>
                        <th className="py-2 pr-4">{isVi ? "Loại" : "Type"}</th>
                        <th className="py-2 pr-4">{isVi ? "Tối thiểu" : "Min Months"}</th>
                        <th className="py-2 pr-4">{isVi ? "Kỹ năng yêu cầu" : "Required Skills"}</th>
                        <th className="py-2">{isVi ? "Minh chứng" : "Evidence"}</th>
                      </tr>
                    </thead>
                    <tbody>
                      {data.edges.map((e) => {
                        const fromNode = nodeMap.get(e.from_node_id);
                        const toNode = nodeMap.get(e.to_node_id);
                        return (
                          <tr key={e.id} className="border-b border-border/60">
                            <td className="py-2.5 pr-4 font-medium">
                              {fromNode ? (isVi ? fromNode.label_vi : fromNode.label_en) : e.from_node_id}
                            </td>
                            <td className="py-2.5 pr-4 font-medium text-primary">
                              {toNode ? (isVi ? toNode.label_vi : toNode.label_en) : e.to_node_id}
                            </td>
                            <td className="py-2.5 pr-4">
                              <Badge variant="outline">{e.edge_type}</Badge>
                            </td>
                            <td className="py-2.5 pr-4">{e.min_months} {isVi ? "tháng" : "mo"}</td>
                            <td className="py-2.5 pr-4 text-xs">{e.required_skills.join(", ") || "—"}</td>
                            <td className="py-2.5 text-xs">{e.required_evidence.join("; ") || "—"}</td>
                          </tr>
                        );
                      })}
                    </tbody>
                  </table>
                )}
              </CardContent>
            </Card>
          )}

          {/* Regulatory Rules */}
          <Card>
            <CardHeader>
              <CardTitle className="flex items-center gap-2 text-base">
                <ShieldAlert className="h-4 w-4 text-warning" />
                {isVi ? "Điều kiện Hành nghề & Pháp lý (Regulatory Rules)" : "Regulatory & Licensing Rules"}
              </CardTitle>
            </CardHeader>
            <CardContent>
              {data.regulatory_rules.length === 0 ? (
                <p className="text-sm text-text-secondary">
                  {isVi
                    ? "Nghề này chưa có yêu cầu giấy phép hành nghề bắt buộc được khai báo."
                    : "No mandatory regulatory licensing rules recorded for this occupation."}
                </p>
              ) : (
                <div className="space-y-2">
                  {data.regulatory_rules.map((r, idx) => (
                    <div
                      key={r.id ?? idx}
                      className="flex flex-wrap items-center justify-between gap-2 rounded-lg border border-warning/30 bg-warning/5 px-4 py-3 text-sm"
                    >
                      <div>
                        <div className="font-medium text-foreground">
                          [{r.jurisdiction}] {isVi ? r.license_name_vi : r.license_name_en}
                        </div>
                        {r.issuing_authority ? (
                          <div className="text-xs text-text-secondary">{r.issuing_authority}</div>
                        ) : null}
                      </div>
                      <Badge variant={r.verification_status === "verified" ? "success" : "warning"}>
                        {r.verification_status}
                      </Badge>
                    </div>
                  ))}
                </div>
              )}
            </CardContent>
          </Card>
        </>
      ) : null}
    </div>
  );
}
