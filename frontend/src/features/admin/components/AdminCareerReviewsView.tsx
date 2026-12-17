"use client";

import { CheckCircle2, CheckSquare, RefreshCw, ShieldCheck, XCircle } from "lucide-react";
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

const reviewItemSchema = z.object({
  id: z.string(),
  entity_type: z.string(),
  entity_id: z.string(),
  submitter_id: z.string(),
  reviewer_id: z.string().nullable().optional(),
  status: z.string(),
  checklist_json: z.record(z.any()).optional(),
  submit_notes: z.string().nullable().optional(),
  review_notes: z.string().nullable().optional(),
  reviewed_at: z.string().nullable().optional(),
  created_at: z.string(),
});

const salaryBenchmarkSchema = z.object({
  id: z.string(),
  occupation_id: z.string(),
  job_level_code: z.string(),
  jurisdiction: z.string(),
  currency: z.string(),
  p25_monthly: z.number(),
  p50_monthly: z.number(),
  p75_monthly: z.number(),
  source_name: z.string(),
  source_url: z.string().nullable().optional(),
  sample_year: z.number(),
  verification_status: z.string(),
  created_at: z.string(),
});

type ReviewItem = z.infer<typeof reviewItemSchema>;
type BenchmarkItem = z.infer<typeof salaryBenchmarkSchema>;

export function AdminCareerReviewsView() {
  const { locale } = useI18n();
  const isVi = locale === "vi";
  const permsQuery = useAdminPermissionsQuery();
  const canRead = Boolean(permsQuery.data?.permissions.includes("master_data:read"));
  const canWrite = Boolean(permsQuery.data?.permissions.includes("master_data:write"));

  const [reviews, setReviews] = useState<ReviewItem[]>([]);
  const [benchmarks, setBenchmarks] = useState<BenchmarkItem[]>([]);
  const [loading, setLoading] = useState(true);
  const [decidingId, setDecidingId] = useState<string | null>(null);

  const loadData = useCallback(async () => {
    if (!canRead) return;
    setLoading(true);
    try {
      const [revRes, benchRes] = await Promise.all([
        apiRequest("/admin/career-reviews", {
          method: "GET",
          schema: z.array(reviewItemSchema),
        }),
        apiRequest("/career-domain/salary-benchmarks", {
          method: "GET",
          schema: z.array(salaryBenchmarkSchema),
        }),
      ]);
      setReviews(revRes.data);
      setBenchmarks(benchRes.data);
    } catch (err) {
      toast.error(
        err instanceof ApiClientError
          ? err.message
          : isVi
            ? "Không thể tải hàng đợi thẩm định."
            : "Failed to load review queue."
      );
    } finally {
      setLoading(false);
    }
  }, [canRead, isVi]);

  useEffect(() => {
    void loadData();
  }, [loadData]);

  const handleDecision = async (reviewId: string, decision: "approved" | "rejected") => {
    setDecidingId(reviewId);
    try {
      await apiRequest(`/admin/career-reviews/${reviewId}/decide`, {
        method: "POST",
        body: {
          decision,
          review_notes:
            decision === "approved"
              ? "Verified against source and approved for publication."
              : "Returned to draft for additional source verification.",
        },
        schema: reviewItemSchema,
      });
      toast.success(
        decision === "approved"
          ? isVi
            ? "Đã phê duyệt & xuất bản dữ liệu nghề nghiệp."
            : "Approved and published."
          : isVi
            ? "Đã từ chối và trả về bản nháp."
            : "Rejected and returned to draft."
      );
      await loadData();
    } catch (err) {
      toast.error(err instanceof ApiClientError ? err.message : "Review decision failed.");
    } finally {
      setDecidingId(null);
    }
  };

  if (!canRead) {
    return (
      <Card>
        <CardContent className="p-6 text-sm text-text-secondary">
          {isVi
            ? "Tài khoản chưa có quyền master_data:read."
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
            <CheckSquare className="h-6 w-6 text-primary" />
            {isVi ? "Thẩm định & Xuất bản Dữ liệu Nghề nghiệp" : "Career Data Review & Publication"}
          </h1>
          <p className="text-sm text-text-secondary">
            {isVi
              ? "Quy trình phê duyệt 2 người (Maker-Checker: người gửi không thể tự duyệt) và quản trị nguồn dữ liệu lương đã kiểm chứng."
              : "Two-person Maker-Checker approval workflow (submitter cannot self-approve) and verified-source salary benchmarks."}
          </p>
        </div>
        <Button size="sm" variant="outline" onClick={() => void loadData()}>
          <RefreshCw className="mr-1.5 h-3.5 w-3.5" />
          {isVi ? "Làm mới" : "Refresh"}
        </Button>
      </div>

      <Card>
        <CardHeader>
          <CardTitle className="flex items-center gap-2 text-base">
            <ShieldCheck className="h-4 w-4 text-primary" />
            {isVi ? "Hàng đợi Thẩm định 2 người (Publication Queue)" : "Two-Person Publication Queue"}
          </CardTitle>
        </CardHeader>
        <CardContent className="overflow-x-auto">
          {loading ? (
            <Skeleton className="h-32 w-full" />
          ) : reviews.length === 0 ? (
            <p className="text-sm text-text-secondary">
              {isVi
                ? "Chưa có yêu cầu thẩm định nào trong hàng đợi."
                : "No career data review requests in queue."}
            </p>
          ) : (
            <table className="w-full text-left text-sm">
              <thead>
                <tr className="border-b border-border text-xs text-text-secondary">
                  <th className="py-2 pr-4">{isVi ? "Loại dữ liệu" : "Entity Type"}</th>
                  <th className="py-2 pr-4">{isVi ? "Ghi chú gửi duyệt" : "Submit Notes"}</th>
                  <th className="py-2 pr-4">{isVi ? "Trạng thái" : "Status"}</th>
                  <th className="py-2">{isVi ? "Thao tác (2 người)" : "Actions"}</th>
                </tr>
              </thead>
              <tbody>
                {reviews.map((rev) => (
                  <tr key={rev.id} className="border-b border-border/60">
                    <td className="py-2.5 pr-4 font-mono text-xs">{rev.entity_type}</td>
                    <td className="py-2.5 pr-4 text-xs">{rev.submit_notes || "—"}</td>
                    <td className="py-2.5 pr-4">
                      <Badge
                        variant={
                          rev.status === "approved"
                            ? "success"
                            : rev.status === "rejected"
                              ? "error"
                              : "warning"
                        }
                      >
                        {rev.status}
                      </Badge>
                    </td>
                    <td className="py-2.5">
                      {rev.status === "pending" && canWrite ? (
                        <div className="flex items-center gap-2">
                          <Button
                            size="sm"
                            onClick={() => void handleDecision(rev.id, "approved")}
                            disabled={decidingId === rev.id}
                          >
                            <CheckCircle2 className="mr-1 h-3.5 w-3.5" />
                            {isVi ? "Duyệt & Xuất bản" : "Approve"}
                          </Button>
                          <Button
                            size="sm"
                            variant="outline"
                            onClick={() => void handleDecision(rev.id, "rejected")}
                            disabled={decidingId === rev.id}
                          >
                            <XCircle className="mr-1 h-3.5 w-3.5" />
                            {isVi ? "Từ chối" : "Reject"}
                          </Button>
                        </div>
                      ) : (
                        <span className="text-xs text-text-muted">{rev.review_notes || "—"}</span>
                      )}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          )}
        </CardContent>
      </Card>

      <Card>
        <CardHeader>
          <CardTitle className="text-base">
            {isVi ? "Dữ liệu Chuẩn Lương Có Nguồn (Salary Benchmarks)" : "Sourced Salary Benchmarks"}
          </CardTitle>
        </CardHeader>
        <CardContent className="overflow-x-auto">
          {loading ? (
            <Skeleton className="h-28 w-full" />
          ) : benchmarks.length === 0 ? (
            <p className="text-sm text-text-secondary">
              {isVi
                ? "Chưa có bản ghi lương đã gắn nguồn. Hệ thống không hiển thị số liệu lương khi chưa có nguồn xác minh."
                : "No sourced salary benchmarks recorded yet. Unsourced salary figures are never fabricated."}
            </p>
          ) : (
            <table className="w-full text-left text-sm">
              <thead>
                <tr className="border-b border-border text-xs text-text-secondary">
                  <th className="py-2 pr-4">{isVi ? "Cấp bậc" : "Level"}</th>
                  <th className="py-2 pr-4">P25 / P50 / P75</th>
                  <th className="py-2 pr-4">{isVi ? "Nguồn dữ liệu" : "Source"}</th>
                  <th className="py-2 pr-4">{isVi ? "Năm" : "Year"}</th>
                  <th className="py-2">{isVi ? "Thẩm định" : "Verification"}</th>
                </tr>
              </thead>
              <tbody>
                {benchmarks.map((b) => (
                  <tr key={b.id} className="border-b border-border/60">
                    <td className="py-2.5 pr-4 font-mono text-xs">{b.job_level_code}</td>
                    <td className="py-2.5 pr-4 font-medium">
                      {b.p25_monthly.toLocaleString()} / {b.p50_monthly.toLocaleString()} /{" "}
                      {b.p75_monthly.toLocaleString()} {b.currency}
                    </td>
                    <td className="py-2.5 pr-4 text-xs">{b.source_name}</td>
                    <td className="py-2.5 pr-4">{b.sample_year}</td>
                    <td className="py-2.5">
                      <Badge variant={b.verification_status === "verified" ? "success" : "warning"}>
                        {b.verification_status}
                      </Badge>
                    </td>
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
