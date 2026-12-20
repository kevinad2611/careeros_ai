"use client";

import {
  AlertTriangle,
  CheckCircle2,
  Clock,
  Database,
  FolderArchive,
  HardDrive,
  History,
  Lock,
  Play,
  RefreshCw,
  RotateCcw,
  ShieldCheck,
  Trash2,
} from "lucide-react";
import { useCallback, useEffect, useMemo, useState } from "react";
import { toast } from "sonner";
import { z } from "zod";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Skeleton } from "@/components/ui/skeleton";
import { ApiClientError, apiRequest } from "@/lib/api-client";
import { useI18n } from "@/lib/i18n";
import { useAdminPermissionsQuery } from "../hooks";

const policySchema = z.object({
  enabled: z.boolean(),
  master_day_of_month: z.number(),
  backup_time: z.string(),
  timezone: z.string(),
  retention_months: z.number(),
  auto_prune_enabled: z.boolean(),
  storage_mode: z.enum(["local_vault", "local_plus_r2"]),
  encryption_algorithm: z.string(),
});

const artifactSchema = z.object({
  backup_id: z.string(),
  backup_type: z.enum(["master", "daily"]),
  month_key: z.string(),
  filename: z.string(),
  relative_path: z.string(),
  created_at_utc: z.string(),
  size_bytes: z.number(),
  sha256: z.string(),
  encrypted: z.boolean(),
  encryption_algorithm: z.string(),
  alembic_revision: z.string().nullable().optional(),
  table_count: z.number(),
  row_count: z.number(),
  parent_backup_id: z.string().nullable().optional(),
  master_backup_id: z.string().nullable().optional(),
  base_cutoff_utc: z.string().nullable().optional(),
  affected_tables: z.array(z.string()),
  r2_synced: z.boolean(),
});

const monthBucketSchema = z.object({
  month_key: z.string(),
  is_retained: z.boolean(),
  master_count: z.number(),
  daily_count: z.number(),
  total_size_bytes: z.number(),
  masters: z.array(artifactSchema),
  dailies: z.array(artifactSchema),
});

const storageRecSchema = z.object({
  tier: z.string(),
  title_vi: z.string(),
  title_en: z.string(),
  location: z.string(),
  security_controls: z.array(z.string()),
  status: z.enum(["active", "ready", "recommended_for_prod"]),
});

const overviewSchema = z.object({
  policy: policySchema,
  policy_version: z.number(),
  vault_root_display: z.string(),
  encryption_key_configured: z.boolean(),
  r2_offsite_configured: z.boolean(),
  current_month_key: z.string(),
  retained_months: z.array(z.string()),
  total_archives: z.number(),
  total_size_bytes: z.number(),
  latest_master: artifactSchema.nullable().optional(),
  latest_daily: artifactSchema.nullable().optional(),
  months: z.array(monthBucketSchema),
  storage_recommendations: z.array(storageRecSchema),
});

const pruneSchema = z.object({
  retained_months: z.array(z.string()),
  deleted_months: z.array(z.string()),
  deleted_files_count: z.number(),
  freed_bytes: z.number(),
});

const restoreStepSchema = z.object({
  step_number: z.number(),
  stage: z.enum(["verify", "master", "daily_delta", "post_check"]),
  backup_id: z.string().nullable().optional(),
  status: z.enum(["passed", "failed"]),
  duration_ms: z.number(),
  tables_processed: z.number(),
  rows_applied: z.number(),
  detail: z.string(),
});

const restoreResponseSchema = z.object({
  mode: z.enum(["verify_isolated", "live_replace"]),
  status: z.enum(["passed", "failed"]),
  month_key: z.string(),
  master_backup_id: z.string(),
  applied_daily_ids: z.array(z.string()),
  total_duration_ms: z.number(),
  rto_seconds: z.number(),
  verified_tables: z.number(),
  verified_rows: z.number(),
  pre_restore_backup_id: z.string().nullable().optional(),
  steps: z.array(restoreStepSchema),
});

type BackupOverview = z.infer<typeof overviewSchema>;
type RestoreResult = z.infer<typeof restoreResponseSchema>;

function formatBytes(bytes: number): string {
  if (bytes < 1024) return `${bytes} B`;
  if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`;
  return `${(bytes / (1024 * 1024)).toFixed(2)} MB`;
}

export function AdminBackupsView() {
  const { locale } = useI18n();
  const isVi = locale === "vi";
  const permsQuery = useAdminPermissionsQuery();
  const canWrite = permsQuery.data?.permissions.includes("configs:write") ?? false;
  const isSuperAdmin = permsQuery.data?.roles.includes("super_admin") ?? false;

  const [overview, setOverview] = useState<BackupOverview | null>(null);
  const [loading, setLoading] = useState(true);
  const [busyAction, setBusyAction] = useState<string | null>(null);

  // Policy form state
  const [enabled, setEnabled] = useState(true);
  const [masterDay, setMasterDay] = useState(1);
  const [backupTime, setBackupTime] = useState("23:55");
  const [timezone, setTimezone] = useState("Asia/Ho_Chi_Minh");
  const [retentionMonths, setRetentionMonths] = useState(2);
  const [autoPrune, setAutoPrune] = useState(true);
  const [storageMode, setStorageMode] = useState<"local_vault" | "local_plus_r2">(
    "local_plus_r2",
  );
  const [policyReason, setPolicyReason] = useState("");

  // Restore wizard state
  const [selectedMonth, setSelectedMonth] = useState("");
  const [selectedMasterId, setSelectedMasterId] = useState("");
  const [selectedDailyId, setSelectedDailyId] = useState("");
  const [restoreMode, setRestoreMode] = useState<"verify_isolated" | "live_replace">(
    "verify_isolated",
  );
  const [confirmPhrase, setConfirmPhrase] = useState("");
  const [restoreResult, setRestoreResult] = useState<RestoreResult | null>(null);

  const loadOverview = useCallback(async () => {
    setLoading(true);
    try {
      const { data } = await apiRequest("/admin/backups/overview", { schema: overviewSchema });
      setOverview(data);
      setEnabled(data.policy.enabled);
      setMasterDay(data.policy.master_day_of_month);
      setBackupTime(data.policy.backup_time);
      setTimezone(data.policy.timezone);
      setRetentionMonths(data.policy.retention_months);
      setAutoPrune(data.policy.auto_prune_enabled);
      setStorageMode(data.policy.storage_mode);

      if (data.months.length > 0) {
        const firstMonth = data.months[0];
        if (firstMonth) {
          setSelectedMonth((prev) => prev || firstMonth.month_key);
          const firstMaster = firstMonth.masters[firstMonth.masters.length - 1];
          if (firstMaster) {
            setSelectedMasterId((prev) => prev || firstMaster.backup_id);
          }
          const lastDaily = firstMonth.dailies[firstMonth.dailies.length - 1];
          if (lastDaily) {
            setSelectedDailyId((prev) => prev || lastDaily.backup_id);
          }
        }
      }
    } catch (err) {
      toast.error(
        err instanceof ApiClientError
          ? err.message
          : isVi
            ? "Không thể tải thông tin sao lưu."
            : "Failed to load backup overview.",
      );
    } finally {
      setLoading(false);
    }
  }, [isVi]);

  useEffect(() => {
    void loadOverview();
  }, [loadOverview]);

  const activeMonthBucket = useMemo(
    () => overview?.months.find((m) => m.month_key === selectedMonth) ?? null,
    [overview, selectedMonth],
  );

  const handleSavePolicy = async () => {
    setBusyAction("policy");
    try {
      await apiRequest("/admin/backups/policy", {
        method: "PUT",
        schema: z.object({ policy: policySchema, policy_version: z.number() }),
        body: JSON.stringify({
          enabled,
          master_day_of_month: masterDay,
          backup_time: backupTime,
          timezone,
          retention_months: retentionMonths,
          auto_prune_enabled: autoPrune,
          storage_mode: storageMode,
          reason:
            policyReason.trim() ||
            "Cập nhật chính sách sao lưu Master ngày 01 / Daily 23:55 / Lưu 2 tháng",
        }),
      });
      toast.success(
        isVi ? "Đã lưu chính sách sao lưu có phiên bản & audit log." : "Backup policy saved.",
      );
      setPolicyReason("");
      await loadOverview();
    } catch (err) {
      toast.error(err instanceof ApiClientError ? err.message : "Failed to save policy");
    } finally {
      setBusyAction(null);
    }
  };

  const handleRunBackup = async (backupType: "master" | "daily") => {
    setBusyAction(`run_${backupType}`);
    try {
      const { data: artifact } = await apiRequest("/admin/backups/run", {
        method: "POST",
        schema: artifactSchema,
        body: JSON.stringify({
          backup_type: backupType,
          reason:
            backupType === "master"
              ? "Manual Monthly Master Backup from Control Panel"
              : "Manual Daily Incremental Delta Backup from Control Panel",
        }),
      });
      toast.success(
        isVi
          ? `Tạo ${backupType === "master" ? "Master Backup" : "Daily Delta"} thành công (${artifact.backup_id} · ${formatBytes(artifact.size_bytes)})`
          : `Created ${backupType} backup (${artifact.backup_id})`,
      );
      setSelectedMonth(artifact.month_key);
      if (backupType === "master") {
        setSelectedMasterId(artifact.backup_id);
        setSelectedDailyId("");
      } else {
        if (artifact.master_backup_id) setSelectedMasterId(artifact.master_backup_id);
        setSelectedDailyId(artifact.backup_id);
      }
      await loadOverview();
    } catch (err) {
      toast.error(err instanceof ApiClientError ? err.message : "Backup failed");
    } finally {
      setBusyAction(null);
    }
  };

  const handlePrune = async () => {
    setBusyAction("prune");
    try {
      const { data: res } = await apiRequest("/admin/backups/prune", {
        method: "POST",
        schema: pruneSchema,
        body: JSON.stringify({
          retention_months: retentionMonths,
          reason: "Manual retention cleanup (> 2 consecutive months)",
        }),
      });
      toast.success(
        res.deleted_months.length > 0
          ? isVi
            ? `Đã xóa ${res.deleted_months.length} tháng cũ (${res.deleted_months.join(", ")}) — giải phóng ${formatBytes(res.freed_bytes)}`
            : `Pruned ${res.deleted_months.join(", ")}`
          : isVi
            ? "Không có thư mục tháng nào cũ hơn cửa sổ lưu trữ 2 tháng."
            : "No backup buckets older than retention window.",
      );
      await loadOverview();
    } catch (err) {
      toast.error(err instanceof ApiClientError ? err.message : "Prune failed");
    } finally {
      setBusyAction(null);
    }
  };

  const handleRestore = async () => {
    if (!selectedMonth || !selectedMasterId) {
      toast.error(
        isVi ? "Vui lòng chọn Tháng và Master Backup trước." : "Select month and master backup.",
      );
      return;
    }
    if (restoreMode === "live_replace" && confirmPhrase.trim() !== "RESTORE-PRODUCTION-CONFIRMED") {
      toast.error(
        isVi
          ? "Nhập chính xác RESTORE-PRODUCTION-CONFIRMED để khôi phục ghi đè trực tiếp."
          : "Enter RESTORE-PRODUCTION-CONFIRMED to execute live replace.",
      );
      return;
    }
    setBusyAction("restore");
    setRestoreResult(null);
    try {
      const { data: res } = await apiRequest("/admin/backups/restore", {
        method: "POST",
        schema: restoreResponseSchema,
        body: JSON.stringify({
          month_key: selectedMonth,
          master_backup_id: selectedMasterId,
          target_daily_backup_id: selectedDailyId || null,
          mode: restoreMode,
          confirmation_phrase: restoreMode === "live_replace" ? confirmPhrase.trim() : null,
          reason:
            restoreMode === "verify_isolated"
              ? "DR Isolated Verification (Step 1 Master -> Step 2 Daily Deltas)"
              : "Production Live Step-by-Step Restore",
        }),
      });
      setRestoreResult(res);
      toast.success(
        isVi
          ? `Khôi phục từng bước thành công (RTO ${res.rto_seconds}s · ${res.verified_tables} bảng · ${res.verified_rows} dòng)`
          : `Step-by-step restore passed in ${res.rto_seconds}s`,
      );
      setConfirmPhrase("");
      await loadOverview();
    } catch (err) {
      toast.error(err instanceof ApiClientError ? err.message : "Restore failed");
    } finally {
      setBusyAction(null);
    }
  };

  if (loading || !overview) {
    return (
      <div className="space-y-4">
        <Skeleton className="h-24 w-full" />
        <Skeleton className="h-72 w-full" />
      </div>
    );
  }

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex flex-wrap items-start justify-between gap-4">
        <div>
          <div className="flex items-center gap-2">
            <h1 className="text-2xl font-bold tracking-tight text-foreground">
              {isVi ? "Sao lưu & Khôi phục Cơ sở dữ liệu" : "Database Backup & Restore"}
            </h1>
            <Badge variant="default" className="bg-primary text-white">
              AES-256-GCM
            </Badge>
            <Badge variant="outline">v{overview.policy_version}</Badge>
          </div>
          <p className="mt-1 text-sm text-text-secondary">
            {isVi
              ? "Master Backup ngày 01 hằng tháng + Daily Incremental lúc 23:55 hằng ngày · Lưu tối đa 2 tháng liên tiếp · Khôi phục nguyên tử từng bước."
              : "Monthly Master Backup on Day 1 + Daily Incremental at 23:55 · 2-Month Rolling Retention · Atomic Step-by-Step Restore."}
          </p>
        </div>
        <Button
          variant="outline"
          size="sm"
          onClick={() => void loadOverview()}
          disabled={busyAction !== null}
        >
          <RefreshCw className="mr-1.5 h-4 w-4" />
          {isVi ? "Làm mới" : "Refresh"}
        </Button>
      </div>

      {/* KPI Cards */}
      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
        <Card>
          <CardContent className="p-4">
            <div className="flex items-center justify-between text-xs text-text-secondary">
              <span>{isVi ? "Lịch sao lưu hằng ngày" : "Daily Schedule"}</span>
              <Clock className="h-4 w-4 text-primary" />
            </div>
            <p className="mt-2 font-mono text-2xl font-bold text-foreground">
              {overview.policy.backup_time}
            </p>
            <p className="mt-1 text-xs text-text-secondary">
              {overview.policy.timezone} ·{" "}
              {overview.policy.enabled
                ? isVi
                  ? "Đang bật tự động"
                  : "Active"
                : isVi
                  ? "Tạm dừng"
                  : "Paused"}
            </p>
          </CardContent>
        </Card>

        <Card>
          <CardContent className="p-4">
            <div className="flex items-center justify-between text-xs text-text-secondary">
              <span>{isVi ? "Master Backup hằng tháng" : "Monthly Master"}</span>
              <Database className="h-4 w-4 text-primary" />
            </div>
            <p className="mt-2 text-2xl font-bold text-foreground">
              {isVi ? `Ngày ${overview.policy.master_day_of_month}` : `Day ${overview.policy.master_day_of_month}`}
            </p>
            <p className="mt-1 text-xs text-text-secondary">
              {overview.latest_master
                ? `Mới nhất: ${overview.latest_master.backup_id}`
                : isVi
                  ? "Chưa có Master Backup"
                  : "No Master Backup yet"}
            </p>
          </CardContent>
        </Card>

        <Card>
          <CardContent className="p-4">
            <div className="flex items-center justify-between text-xs text-text-secondary">
              <span>{isVi ? "Lưu trữ tối đa" : "Rolling Retention"}</span>
              <History className="h-4 w-4 text-primary" />
            </div>
            <p className="mt-2 text-2xl font-bold text-foreground">
              {overview.policy.retention_months} {isVi ? "tháng liền kề" : "months"}
            </p>
            <p className="mt-1 font-mono text-xs text-text-secondary">
              {overview.retained_months.join(" · ")}
            </p>
          </CardContent>
        </Card>

        <Card>
          <CardContent className="p-4">
            <div className="flex items-center justify-between text-xs text-text-secondary">
              <span>{isVi ? "Kho sao lưu mã hóa" : "Encrypted Vault"}</span>
              <Lock className="h-4 w-4 text-emerald-600" />
            </div>
            <p className="mt-2 text-2xl font-bold text-foreground">
              {overview.total_archives} {isVi ? "tệp" : "archives"}
            </p>
            <p className="mt-1 text-xs text-text-secondary">
              {formatBytes(overview.total_size_bytes)} ·{" "}
              {overview.encryption_key_configured
                ? "ENV Key Ready"
                : isVi
                  ? "Dev Key (Cần nạp ENV Prod)"
                  : "Dev Key (Set Prod ENV)"}
            </p>
          </CardContent>
        </Card>
      </div>

      {/* Policy Settings + Manual Triggers */}
      <div className="grid gap-6 lg:grid-cols-12">
        <Card className="lg:col-span-7">
          <CardHeader>
            <CardTitle className="flex items-center gap-2 text-base">
              <Clock className="h-4 w-4 text-primary" />
              {isVi
                ? "Cấu hình Lịch sao lưu & Chính sách Lưu trữ (23:55 hằng ngày)"
                : "Backup Schedule & 2-Month Retention Policy"}
            </CardTitle>
          </CardHeader>
          <CardContent className="space-y-4">
            <div className="grid items-end gap-4 sm:grid-cols-2">
              <label className="space-y-1 text-sm">
                <span className="block font-medium text-foreground">
                  {isVi ? "Ngày tạo Master hằng tháng" : "Master Backup Day (1–28)"}
                </span>
                <Input
                  type="number"
                  min={1}
                  max={28}
                  value={masterDay}
                  onChange={(e) => setMasterDay(Number(e.target.value) || 1)}
                  disabled={!canWrite}
                />
              </label>

              <label className="space-y-1 text-sm">
                <span className="block font-medium text-foreground">
                  {isVi ? "Giờ sao lưu hằng ngày (HH:MM)" : "Daily Backup Time"}
                </span>
                <Input
                  value={backupTime}
                  onChange={(e) => setBackupTime(e.target.value)}
                  placeholder="23:55"
                  disabled={!canWrite}
                />
              </label>

              <label className="space-y-1 text-sm">
                <span className="block font-medium text-foreground">
                  {isVi ? "Số tháng giữ liên tiếp" : "Retention Months"}
                </span>
                <Input
                  type="number"
                  min={1}
                  max={12}
                  value={retentionMonths}
                  onChange={(e) => setRetentionMonths(Number(e.target.value) || 2)}
                  disabled={!canWrite}
                />
              </label>

              <label className="space-y-1 text-sm sm:col-span-2">
                <span className="block font-medium text-foreground">
                  {isVi ? "Nơi lưu trữ" : "Storage Mode"}
                </span>
                <select
                  className="flex h-10 w-full rounded-md border border-border bg-surface px-3 py-2 text-sm text-foreground"
                  value={storageMode}
                  onChange={(e) =>
                    setStorageMode(e.target.value as "local_vault" | "local_plus_r2")
                  }
                  disabled={!canWrite}
                >
                  <option value="local_plus_r2">
                    {isVi
                      ? "Local Encrypted Vault + Cloudflare R2 Off-site (Khuyến nghị)"
                      : "Local Encrypted Vault + Cloudflare R2 Off-site (Recommended)"}
                  </option>
                  <option value="local_vault">
                    {isVi ? "Chỉ Local Encrypted Vault (Staging/Dev)" : "Local Vault Only"}
                  </option>
                </select>
              </label>
            </div>

            <div className="flex flex-wrap gap-6 text-sm">
              <label className="flex items-center gap-2">
                <input
                  type="checkbox"
                  checked={enabled}
                  onChange={(e) => setEnabled(e.target.checked)}
                  disabled={!canWrite}
                />
                <span>{isVi ? "Bật lịch chạy tự động 23:55" : "Enable automated 23:55 schedule"}</span>
              </label>
              <label className="flex items-center gap-2">
                <input
                  type="checkbox"
                  checked={autoPrune}
                  onChange={(e) => setAutoPrune(e.target.checked)}
                  disabled={!canWrite}
                />
                <span>
                  {isVi
                    ? "Tự động xóa thư mục cũ hơn 2 tháng liền kề"
                    : "Auto-prune buckets older than 2 months"}
                </span>
              </label>
            </div>

            <div className="flex flex-wrap items-center gap-3 pt-2">
              <Input
                className="flex-1"
                value={policyReason}
                onChange={(e) => setPolicyReason(e.target.value)}
                placeholder={
                  isVi
                    ? "Lý do thay đổi chính sách (ghi Audit Log)..."
                    : "Audit reason for policy change..."
                }
                disabled={!canWrite}
              />
              <Button
                onClick={() => void handleSavePolicy()}
                disabled={!canWrite || busyAction !== null}
              >
                <ShieldCheck className="mr-1.5 h-4 w-4" />
                {busyAction === "policy"
                  ? isVi
                    ? "Đang lưu..."
                    : "Saving..."
                  : isVi
                    ? "Lưu chính sách"
                    : "Save Policy"}
              </Button>
            </div>
          </CardContent>
        </Card>

        {/* Quick Actions */}
        <Card className="lg:col-span-5">
          <CardHeader>
            <CardTitle className="flex items-center gap-2 text-base">
              <Play className="h-4 w-4 text-primary" />
              {isVi ? "Thực thi Sao lưu & Dọn dẹp Thủ công" : "Manual Backup & Retention Actions"}
            </CardTitle>
          </CardHeader>
          <CardContent className="space-y-3">
            <Button
              className="h-auto min-h-10 w-full justify-start whitespace-normal py-2.5 text-left leading-snug"
              onClick={() => void handleRunBackup("master")}
              disabled={!canWrite || busyAction !== null}
            >
              <Database className="mr-2 h-4 w-4 shrink-0" />
              <span>
                {busyAction === "run_master"
                  ? isVi
                    ? "Đang tạo Master Backup (AES-256-GCM)..."
                    : "Creating Master Backup..."
                  : isVi
                    ? "1. Tạo Master Backup ngay (Toàn bộ DB)"
                    : "1. Create Master Backup Now"}
              </span>
            </Button>

            <Button
              variant="outline"
              className="h-auto min-h-10 w-full justify-start whitespace-normal py-2.5 text-left leading-snug"
              onClick={() => void handleRunBackup("daily")}
              disabled={!canWrite || busyAction !== null}
            >
              <FolderArchive className="mr-2 h-4 w-4 shrink-0" />
              <span>
                {busyAction === "run_daily"
                  ? isVi
                    ? "Đang trích xuất Daily Delta..."
                    : "Creating Daily Delta..."
                  : isVi
                    ? "2. Tạo Daily Delta Backup ngay (Dữ liệu phát sinh)"
                    : "2. Create Daily Delta Backup Now"}
              </span>
            </Button>

            <Button
              variant="outline"
              className="h-auto min-h-10 w-full justify-start whitespace-normal border-amber-300 py-2.5 text-left leading-snug text-amber-800 hover:bg-amber-50 dark:text-amber-300"
              onClick={() => void handlePrune()}
              disabled={!canWrite || busyAction !== null}
            >
              <Trash2 className="mr-2 h-4 w-4 shrink-0" />
              <span>
                {busyAction === "prune"
                  ? isVi
                    ? "Đang dọn dẹp..."
                    : "Pruning..."
                  : isVi
                    ? `3. Dọn dẹp bản sao lưu cũ (> ${retentionMonths} tháng liền kề)`
                    : `3. Prune Old Backups (> ${retentionMonths} months)`}
              </span>
            </Button>

            <div className="rounded-lg border border-border bg-muted/40 p-3 text-xs text-text-secondary">
              <p className="font-semibold text-foreground">
                {isVi ? "Cấu trúc thư mục chống hỏng/mất dữ liệu:" : "Standard Vault Layout:"}
              </p>
              <pre className="mt-1.5 overflow-x-auto font-mono text-[11px] leading-relaxed">
{`${overview.vault_root_display}/
 ├── ${overview.current_month_key}/
 │   ├── master/master_YYYY-MM-01_235500.snapshot.json.gz.enc
 │   └── daily/daily_YYYY-MM-DD_235500.delta.json.gz.enc
 └── <tháng liền kề trước>/ (tự xóa nếu > ${retentionMonths} tháng)`}
              </pre>
            </div>
          </CardContent>
        </Card>
      </div>

      {/* Storage Architecture Recommendations */}
      <Card>
        <CardHeader>
          <CardTitle className="flex items-center gap-2 text-base">
            <HardDrive className="h-4 w-4 text-primary" />
            {isVi
              ? "Kiến trúc Lưu trữ Đề xuất — Bảo vệ tuyệt đối chống mất dữ liệu & tấn công mạng"
              : "Recommended Secure Storage Architecture (Anti-Ransomware & Off-Site)"}
          </CardTitle>
        </CardHeader>
        <CardContent className="grid gap-4 md:grid-cols-2">
          {overview.storage_recommendations.map((rec) => (
            <div key={rec.tier} className="rounded-lg border border-border p-4">
              <div className="flex items-center justify-between gap-2">
                <span className="text-xs font-semibold uppercase tracking-wide text-primary">
                  {rec.tier}
                </span>
                <Badge variant={rec.status === "active" ? "default" : "outline"}>
                  {rec.status === "active"
                    ? isVi
                      ? "Đang hoạt động"
                      : "Active"
                    : isVi
                      ? "Khuyến nghị Production"
                      : "Prod Recommended"}
                </Badge>
              </div>
              <p className="mt-1.5 font-semibold text-foreground">
                {isVi ? rec.title_vi : rec.title_en}
              </p>
              <p className="mt-1 break-all font-mono text-xs text-text-secondary">{rec.location}</p>
              <ul className="mt-3 space-y-1 text-xs text-text-secondary">
                {rec.security_controls.map((ctrl) => (
                  <li key={ctrl} className="flex items-start gap-1.5">
                    <CheckCircle2 className="mt-0.5 h-3.5 w-3.5 shrink-0 text-emerald-600" />
                    <span>{ctrl}</span>
                  </li>
                ))}
              </ul>
            </div>
          ))}
        </CardContent>
      </Card>

      {/* Step-by-Step Restore Wizard */}
      <Card className="border-primary/30">
        <CardHeader>
          <CardTitle className="flex items-center gap-2 text-base">
            <RotateCcw className="h-4 w-4 text-primary" />
            {isVi
              ? "Khôi phục theo từng bước (Bước 1: Master Backup → Bước 2: Replay từng Daily Delta)"
              : "Step-by-Step Restore Wizard (Step 1: Master → Step 2: Sequential Daily Deltas)"}
          </CardTitle>
        </CardHeader>
        <CardContent className="space-y-4">
          <div className="grid gap-4 md:grid-cols-4">
            <label className="space-y-1 text-sm">
              <span className="font-medium">{isVi ? "Chọn Tháng" : "Month Bucket"}</span>
              <select
                className="flex h-10 w-full rounded-md border border-border bg-surface px-3 py-2 text-sm"
                value={selectedMonth}
                onChange={(e) => {
                  const mk = e.target.value;
                  setSelectedMonth(mk);
                  const b = overview.months.find((m) => m.month_key === mk);
                  setSelectedMasterId(b?.masters[b.masters.length - 1]?.backup_id ?? "");
                  setSelectedDailyId(b?.dailies[b.dailies.length - 1]?.backup_id ?? "");
                }}
              >
                <option value="">{isVi ? "-- Chọn tháng --" : "-- Select month --"}</option>
                {overview.months.map((m) => (
                  <option key={m.month_key} value={m.month_key}>
                    {m.month_key} ({m.master_count} Master · {m.daily_count} Daily)
                  </option>
                ))}
              </select>
            </label>

            <label className="space-y-1 text-sm">
              <span className="font-medium">
                {isVi ? "Bước 1 — Master Backup" : "Step 1 — Master Backup"}
              </span>
              <select
                className="flex h-10 w-full rounded-md border border-border bg-surface px-3 py-2 text-sm"
                value={selectedMasterId}
                onChange={(e) => setSelectedMasterId(e.target.value)}
              >
                <option value="">{isVi ? "-- Chọn Master --" : "-- Select Master --"}</option>
                {(activeMonthBucket?.masters ?? []).map((m) => (
                  <option key={m.backup_id} value={m.backup_id}>
                    {m.backup_id} ({m.row_count} dòng)
                  </option>
                ))}
              </select>
            </label>

            <label className="space-y-1 text-sm">
              <span className="font-medium">
                {isVi ? "Bước 2 — Daily Delta đích" : "Step 2 — Target Daily Delta"}
              </span>
              <select
                className="flex h-10 w-full rounded-md border border-border bg-surface px-3 py-2 text-sm"
                value={selectedDailyId}
                onChange={(e) => setSelectedDailyId(e.target.value)}
              >
                <option value="">
                  {isVi ? "(Chỉ khôi phục Master — không replay Daily)" : "(Master only)"}
                </option>
                {(activeMonthBucket?.dailies ?? []).map((d) => (
                  <option key={d.backup_id} value={d.backup_id}>
                    {d.backup_id} (+{d.row_count} dòng)
                  </option>
                ))}
              </select>
            </label>

            <label className="space-y-1 text-sm">
              <span className="font-medium">{isVi ? "Chế độ khôi phục" : "Restore Mode"}</span>
              <select
                className="flex h-10 w-full rounded-md border border-border bg-surface px-3 py-2 text-sm"
                value={restoreMode}
                onChange={(e) =>
                  setRestoreMode(e.target.value as "verify_isolated" | "live_replace")
                }
              >
                <option value="verify_isolated">
                  {isVi
                    ? "Diễn tập trên Schema cô lập (An toàn 100%)"
                    : "Isolated Schema Verification (100% Safe)"}
                </option>
                {isSuperAdmin && (
                  <option value="live_replace">
                    {isVi
                      ? "Khôi phục ghi đè trực tiếp DB (Chỉ Super Admin)"
                      : "Live Production Replace (Super Admin Only)"}
                  </option>
                )}
              </select>
            </label>
          </div>

          {restoreMode === "live_replace" && (
            <div className="rounded-lg border border-red-300 bg-red-50/70 p-3 text-sm dark:bg-red-950/30">
              <div className="flex items-center gap-2 font-semibold text-red-700 dark:text-red-300">
                <AlertTriangle className="h-4 w-4" />
                <span>
                  {isVi
                    ? "Cảnh báo: Khôi phục trực tiếp sẽ ghi đè bảng trong schema public (hệ thống sẽ tự chụp Pre-Restore Safety Snapshot trước và chạy atomic transaction)."
                    : "Warning: Live replace overwrites public schema inside an atomic transaction after taking a safety snapshot."}
                </span>
              </div>
              <Input
                className="mt-2 font-mono"
                value={confirmPhrase}
                onChange={(e) => setConfirmPhrase(e.target.value)}
                placeholder="Nhập chính xác: RESTORE-PRODUCTION-CONFIRMED"
              />
            </div>
          )}

          <Button
            onClick={() => void handleRestore()}
            disabled={!canWrite || !selectedMasterId || busyAction !== null}
          >
            <RotateCcw className="mr-1.5 h-4 w-4" />
            {busyAction === "restore"
              ? isVi
                ? "Đang thực thi Khôi phục từng bước..."
                : "Running Step-by-Step Restore..."
              : restoreMode === "verify_isolated"
                ? isVi
                  ? "Chạy Diễn tập Khôi phục từng bước (An toàn)"
                  : "Run Safe Step-by-Step DR Verification"
                : isVi
                  ? "Thực thi Khôi phục trực tiếp vào DB"
                  : "Execute Live Restore"}
          </Button>

          {restoreResult && (
            <div className="rounded-lg border border-emerald-300 bg-emerald-50/60 p-4 dark:bg-emerald-950/20">
              <div className="flex flex-wrap items-center justify-between gap-2">
                <div className="flex items-center gap-2 font-semibold text-emerald-800 dark:text-emerald-300">
                  <CheckCircle2 className="h-5 w-5" />
                  <span>
                    {isVi
                      ? `Khôi phục từng bước ĐẠT — RTO: ${restoreResult.rto_seconds}s · ${restoreResult.verified_tables} bảng · ${restoreResult.verified_rows} bản ghi`
                      : `Step-by-Step Restore PASSED — RTO: ${restoreResult.rto_seconds}s`}
                  </span>
                </div>
                <Badge variant="outline">{restoreResult.mode}</Badge>
              </div>
              <ol className="mt-3 space-y-2 text-xs">
                {restoreResult.steps.map((st) => (
                  <li
                    key={st.step_number}
                    className="flex flex-wrap items-center justify-between gap-2 rounded border border-emerald-200 bg-surface px-3 py-2"
                  >
                    <span>
                      <strong className="font-mono">#{st.step_number}</strong> [{st.stage}]{" "}
                      {st.detail}
                    </span>
                    <span className="font-mono text-text-secondary">{st.duration_ms} ms</span>
                  </li>
                ))}
              </ol>
            </div>
          )}
        </CardContent>
      </Card>

      {/* Vault Inventory by Month */}
      <Card>
        <CardHeader>
          <CardTitle className="flex items-center gap-2 text-base">
            <FolderArchive className="h-4 w-4 text-primary" />
            {isVi ? "Danh sách Bản sao lưu theo Tháng (Master & Daily Delta)" : "Monthly Vault Inventory"}
          </CardTitle>
        </CardHeader>
        <CardContent className="space-y-4">
          {overview.months.length === 0 ? (
            <p className="text-sm text-text-secondary">
              {isVi
                ? "Chưa có bản sao lưu nào trong kho. Hãy bấm '1. Tạo Master Backup ngay' để khởi tạo."
                : "No backups in vault yet."}
            </p>
          ) : (
            overview.months.map((bucket) => (
              <div key={bucket.month_key} className="rounded-lg border border-border p-4">
                <div className="flex flex-wrap items-center justify-between gap-2">
                  <div className="flex items-center gap-2">
                    <span className="font-mono text-base font-bold text-foreground">
                      {bucket.month_key}
                    </span>
                    <Badge variant={bucket.is_retained ? "default" : "error"}>
                      {bucket.is_retained
                        ? isVi
                          ? "Trong cửa sổ 2 tháng"
                          : "Retained"
                        : isVi
                          ? "Quá hạn (> 2 tháng)"
                          : "Expired"}
                    </Badge>
                  </div>
                  <span className="text-xs text-text-secondary">
                    {bucket.master_count} Master · {bucket.daily_count} Daily ·{" "}
                    {formatBytes(bucket.total_size_bytes)}
                  </span>
                </div>

                <div className="mt-3 overflow-x-auto">
                  <table className="w-full text-left text-xs">
                    <thead>
                      <tr className="border-b border-border text-text-secondary">
                        <th className="py-2 pr-3">Backup ID</th>
                        <th className="py-2 pr-3">{isVi ? "Loại" : "Type"}</th>
                        <th className="py-2 pr-3">{isVi ? "Bảng / Dòng" : "Tables / Rows"}</th>
                        <th className="py-2 pr-3">{isVi ? "Dung lượng" : "Size"}</th>
                        <th className="py-2 pr-3">SHA-256</th>
                        <th className="py-2">Alembic</th>
                      </tr>
                    </thead>
                    <tbody>
                      {[...bucket.masters, ...bucket.dailies].map((art) => (
                        <tr key={art.backup_id} className="border-b border-border/60 last:border-0">
                          <td className="py-2 pr-3 font-mono font-medium text-foreground">
                            {art.backup_id}
                          </td>
                          <td className="py-2 pr-3">
                            <Badge variant={art.backup_type === "master" ? "default" : "outline"}>
                              {art.backup_type === "master" ? "MASTER" : "DAILY DELTA"}
                            </Badge>
                          </td>
                          <td className="py-2 pr-3">
                            {art.table_count} / {art.row_count}
                          </td>
                          <td className="py-2 pr-3 font-mono">{formatBytes(art.size_bytes)}</td>
                          <td className="py-2 pr-3 font-mono text-text-secondary">
                            {art.sha256.slice(0, 12)}…
                          </td>
                          <td className="py-2 font-mono text-text-secondary">
                            {art.alembic_revision ?? "—"}
                          </td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </div>
            ))
          )}
        </CardContent>
      </Card>
    </div>
  );
}
