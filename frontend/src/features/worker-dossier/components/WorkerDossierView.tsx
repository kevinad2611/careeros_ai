"use client";

import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import {
  Briefcase,
  CheckCircle2,
  ClipboardCheck,
  Download,
  FileText,
  KeyRound,
  Loader2,
  MapPin,
  Save,
  ShieldCheck,
  Trash2,
  Wrench,
} from "lucide-react";
import Link from "next/link";
import { useEffect, useState } from "react";
import { toast } from "sonner";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Skeleton } from "@/components/ui/skeleton";
import { getAccessToken } from "@/features/auth/session";
import { apiRequest } from "@/lib/api-client";
import { useI18n } from "@/lib/i18n";

interface OptionItem {
  code: string;
  label_vi: string;
  desc_vi?: string;
}

interface WorkerDossierData {
  id: string;
  worker_tier: string;
  phone_number: string | null;
  date_of_birth: string | null;
  gender: string | null;
  ethnicity: string;
  education_level: string;
  shift_preferences: string[];
  availability_status: string;
  expected_salary_vnd: number | null;
  licenses_and_certs: string[];
  practical_skills: string[];
  years_practical_exp: number;
  health_status_note: string | null;
  desired_job_note: string | null;
  has_cccd_vault: boolean;
  cccd_masked_preview: string | null;
  cccd_issue_date: string | null;
  cccd_issue_place: string | null;
}

interface WorkerDossierResponse {
  dossier: WorkerDossierData;
  address_summary: {
    permanent: string | null;
    temporary: string | null;
    open_to_work: boolean;
    open_to_work_locked?: boolean;
    open_to_work_lock_company?: string | null;
    open_to_work_lock_start_date?: string | null;
  };
  catalog: {
    worker_tiers: OptionItem[];
    shifts: OptionItem[];
    availability: OptionItem[];
    education_levels: OptionItem[];
    licenses: OptionItem[];
    practical_skills: OptionItem[];
  };
}

const API_BASE_URL =
  process.env.NEXT_PUBLIC_API_BASE_URL ?? "http://localhost:8000/api/v1";

export function WorkerDossierView() {
  const { locale } = useI18n();
  const isVi = locale === "vi";
  const queryClient = useQueryClient();

  const [workerTier, setWorkerTier] = useState("unskilled_general");
  const [phoneNumber, setPhoneNumber] = useState("");
  const [dateOfBirth, setDateOfBirth] = useState("");
  const [gender, setGender] = useState("male");
  const [ethnicity, setEthnicity] = useState("Kinh");
  const [educationLevel, setEducationLevel] = useState("thpt");
  const [shifts, setShifts] = useState<string[]>(["day_shift", "overtime_ok"]);
  const [availability, setAvailability] = useState("immediate");
  const [expectedSalary, setExpectedSalary] = useState("");
  const [licenses, setLicenses] = useState<string[]>([]);
  const [practicalSkills, setPracticalSkills] = useState<string[]>([]);
  const [yearsExp, setYearsExp] = useState("0");
  const [healthNote, setHealthNote] = useState("Đủ sức khỏe làm việc theo quy định");
  const [desiredNote, setDesiredNote] = useState("");
  const [cccdInput, setCccdInput] = useState("");
  const [cccdIssueDate, setCccdIssueDate] = useState("");
  const [cccdIssuePlace, setCccdIssuePlace] = useState("Cục Cảnh sát QLHC về TTXH");

  const [targetCompany, setTargetCompany] = useState("");
  const [desiredPosition, setDesiredPosition] = useState("");
  const [downloadingPdf, setDownloadingPdf] = useState(false);

  const dossierQuery = useQuery({
    queryKey: ["worker-dossier", "me"],
    queryFn: async () => {
      const res = await apiRequest<WorkerDossierResponse>("/worker-dossier/me");
      return res.data;
    },
  });

  useEffect(() => {
    const d = dossierQuery.data?.dossier;
    if (!d) return;
    setWorkerTier(d.worker_tier);
    setPhoneNumber(d.phone_number ?? "");
    setDateOfBirth(d.date_of_birth ?? "");
    setGender(d.gender ?? "male");
    setEthnicity(d.ethnicity || "Kinh");
    setEducationLevel(d.education_level || "thpt");
    setShifts(d.shift_preferences ?? []);
    setAvailability(d.availability_status || "immediate");
    setExpectedSalary(d.expected_salary_vnd ? String(d.expected_salary_vnd) : "");
    setLicenses(d.licenses_and_certs ?? []);
    setPracticalSkills(d.practical_skills ?? []);
    setYearsExp(String(d.years_practical_exp ?? 0));
    setHealthNote(d.health_status_note ?? "Đủ sức khỏe làm việc theo quy định");
    setDesiredNote(d.desired_job_note ?? "");
    setCccdIssueDate(d.cccd_issue_date ?? "");
    setCccdIssuePlace(d.cccd_issue_place ?? "Cục Cảnh sát QLHC về TTXH");
  }, [dossierQuery.data]);

  const toggleItem = (list: string[], code: string, setter: (v: string[]) => void) => {
    setter(list.includes(code) ? list.filter((x) => x !== code) : [...list, code]);
  };

  const saveMutation = useMutation({
    mutationFn: async () => {
      const res = await apiRequest<WorkerDossierResponse>("/worker-dossier/me", {
        method: "PUT",
        body: {
          worker_tier: workerTier,
          phone_number: phoneNumber.trim() || null,
          date_of_birth: dateOfBirth || null,
          gender: gender || null,
          ethnicity: ethnicity.trim() || "Kinh",
          education_level: educationLevel,
          shift_preferences: shifts,
          availability_status: availability,
          expected_salary_vnd: expectedSalary ? Number(expectedSalary) : null,
          licenses_and_certs: licenses,
          practical_skills: practicalSkills,
          years_practical_exp: Number(yearsExp) || 0,
          health_status_note: healthNote.trim() || null,
          desired_job_note: desiredNote.trim() || null,
          cccd_number: cccdInput.trim() || null,
          clear_cccd_vault: false,
          cccd_issue_date: cccdIssueDate || null,
          cccd_issue_place: cccdIssuePlace.trim() || null,
        },
      });
      return res.data;
    },
    onSuccess: (updated) => {
      queryClient.setQueryData(["worker-dossier", "me"], updated);
      setCccdInput("");
      toast.success(
        isVi
          ? "Đã lưu Hồ sơ Lao động & mã hóa an toàn thông tin định danh."
          : "Worker dossier saved securely.",
      );
    },
    onError: (err: Error) => {
      toast.error(err.message || (isVi ? "Không thể lưu hồ sơ." : "Failed to save dossier."));
    },
  });

  const deleteCccdMutation = useMutation({
    mutationFn: async () => {
      const res = await apiRequest("/worker-dossier/me/cccd", { method: "DELETE" });
      return res.data;
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["worker-dossier", "me"] });
      toast.success(
        isVi ? "Đã xóa vĩnh viễn số CCCD khỏi kho mã hóa." : "Deleted CCCD from vault.",
      );
    },
    onError: (err: Error) => toast.error(err.message),
  });

  const toggleOpenToWorkMutation = useMutation({
    mutationFn: async (nextVal: boolean) => {
      const res = await apiRequest<WorkerDossierResponse>("/worker-dossier/me/open-to-work", {
        method: "PATCH",
        body: { open_to_work: nextVal },
      });
      return res.data;
    },
    onSuccess: (updated, nextVal) => {
      queryClient.setQueryData(["worker-dossier", "me"], updated);
      queryClient.invalidateQueries({ queryKey: ["profile", "me"] });
      toast.success(
        nextVal
          ? isVi
            ? "Đã bật lại trạng thái Đang tìm việc!"
            : "Open to Work enabled!"
          : isVi
            ? "Đã tạm tắt trạng thái tìm việc."
            : "Open to Work paused.",
      );
    },
    onError: (err: Error) => toast.error(err.message),
  });

  const handleExportPdf = async () => {
    setDownloadingPdf(true);
    try {
      const token = getAccessToken();
      const resp = await fetch(`${API_BASE_URL}/worker-dossier/me/export-pdf`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          ...(token ? { Authorization: `Bearer ${token}` } : {}),
        },
        credentials: "include",
        body: JSON.stringify({
          target_company: targetCompany.trim() || null,
          desired_position: desiredPosition.trim() || null,
        }),
      });
      if (!resp.ok) {
        throw new Error(isVi ? "Không thể xuất file PDF hồ sơ." : "Failed to export PDF.");
      }
      const blob = await resp.blob();
      const url = URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      a.download = `HoSoXinViec_CareerOS_${new Date().toISOString().slice(0, 10).replace(/-/g, "")}.pdf`;
      document.body.appendChild(a);
      a.click();
      a.remove();
      URL.revokeObjectURL(url);
      toast.success(
        isVi
          ? "Đã tải bộ Đơn xin việc & Sơ yếu lý lịch chuẩn Việt Nam (PDF A4)."
          : "Downloaded VN standard job application & resume PDF.",
      );
    } catch (err) {
      toast.error(err instanceof Error ? err.message : "Export failed");
    } finally {
      setDownloadingPdf(false);
    }
  };

  if (dossierQuery.isLoading || !dossierQuery.data) {
    return (
      <div className="space-y-4">
        <Skeleton className="h-14 w-full" />
        <Skeleton className="h-44 w-full" />
        <Skeleton className="h-64 w-full" />
      </div>
    );
  }

  const { dossier, address_summary, catalog } = dossierQuery.data;

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
        <div>
          <div className="flex flex-wrap items-center gap-2">
            <h1 className="text-xl font-bold tracking-tight text-foreground sm:text-2xl">
              {isVi ? "Hồ sơ Lao động Phổ thông & Chuẩn HĐLĐ" : "Quick Worker Dossier & Legal PDF"}
            </h1>
            <Badge variant="ai">2 phút · Chuẩn Điều 21 BLLĐ 2019</Badge>
          </div>
          <p className="mt-1 text-sm text-text-secondary">
            {isVi
              ? "Tạo hồ sơ nhanh bằng cách bấm chọn cho lao động phổ thông, có tay nghề, đa kỹ năng hoặc chuyên môn — tự động xuất bộ Đơn xin việc & Sơ yếu lý lịch chuẩn Việt Nam."
              : "2-minute tap-to-select profile for general, skilled, multi-skill, and professional workers with standard VN legal PDF export."}
          </p>
        </div>
        <Button type="button" onClick={() => saveMutation.mutate()} disabled={saveMutation.isPending}>
          {saveMutation.isPending ? (
            <Loader2 className="mr-1.5 h-4 w-4 animate-spin" />
          ) : (
            <Save className="mr-1.5 h-4 w-4" />
          )}
          {isVi ? "Lưu Hồ sơ nhanh" : "Save Quick Dossier"}
        </Button>
      </div>

      {/* Synced 2-Tier Address Banner */}
      <Card className="border-primary/25 bg-primary/[0.03]">
        <CardContent className="flex flex-col gap-3 p-4 sm:flex-row sm:items-center sm:justify-between">
          <div className="space-y-1 text-xs">
            <p className="flex items-center gap-1.5 font-semibold text-foreground">
              <MapPin className="h-4 w-4 text-primary" />
              {isVi ? "Địa chỉ 2 cấp đồng bộ từ Hồ sơ cá nhân" : "2-Tier Residence Synced from Profile"}
              {address_summary.open_to_work_locked ? (
                <Badge variant="warning" className="text-[10px]">
                  {isVi
                    ? `Đã trúng tuyển tại ${address_summary.open_to_work_lock_company || "doanh nghiệp"} · Tạm khóa tìm việc`
                    : "Hired · Open to Work Locked"}
                </Badge>
              ) : address_summary.open_to_work ? (
                <Badge variant="success" className="text-[10px]">
                  {isVi ? "Đang bật tìm việc" : "Open to Work"}
                </Badge>
              ) : (
                <Badge variant="outline" className="text-[10px]">
                  {isVi ? "Đã tắt tìm việc" : "Not Open to Work"}
                </Badge>
              )}
            </p>
            <p className="text-text-secondary">
              <strong>{isVi ? "Thường trú:" : "Permanent:"}</strong>{" "}
              {address_summary.permanent || (isVi ? "Chưa chọn" : "Not set")}
              {" · "}
              <strong>{isVi ? "Tạm trú / Gần KCN:" : "Current:"}</strong>{" "}
              {address_summary.temporary || (isVi ? "Chưa chọn" : "Not set")}
            </p>
          </div>
          <div className="flex shrink-0 flex-wrap items-center gap-2">
            <Button
              type="button"
              size="sm"
              variant={address_summary.open_to_work ? "outline" : "default"}
              disabled={
                Boolean(address_summary.open_to_work_locked) || toggleOpenToWorkMutation.isPending
              }
              onClick={() => toggleOpenToWorkMutation.mutate(!address_summary.open_to_work)}
              className={
                address_summary.open_to_work_locked ? "cursor-not-allowed opacity-50" : undefined
              }
            >
              {address_summary.open_to_work
                ? isVi
                  ? "Tạm tắt tìm việc"
                  : "Pause Open to Work"
                : isVi
                  ? "Bật tìm việc ngay"
                  : "Enable Open to Work"}
            </Button>
            <Button type="button" size="sm" variant="outline" asChild>
              <Link href="/profile">{isVi ? "Cập nhật địa chỉ 2 cấp" : "Edit 2-Tier Address"}</Link>
            </Button>
          </div>
        </CardContent>
      </Card>

      {/* Step 1: 4 Worker Tiers */}
      <Card>
        <CardHeader className="pb-3">
          <CardTitle className="flex items-center gap-2 text-base">
            <Briefcase className="h-4 w-4 text-primary" />
            {isVi ? "Bước 1 · Chọn nhóm người lao động" : "Step 1 · Select Worker Category"}
          </CardTitle>
        </CardHeader>
        <CardContent className="grid gap-3 sm:grid-cols-2">
          {catalog.worker_tiers.map((tier) => {
            const active = workerTier === tier.code;
            return (
              <button
                key={tier.code}
                type="button"
                onClick={() => setWorkerTier(tier.code)}
                className={`rounded-xl border p-3.5 text-left transition-colors ${
                  active
                    ? "border-primary bg-primary/10 ring-1 ring-primary/30"
                    : "border-border bg-surface hover:border-primary/40"
                }`}
              >
                <div className="flex items-center justify-between gap-2">
                  <span className="text-sm font-bold text-foreground">{tier.label_vi}</span>
                  {active ? <CheckCircle2 className="h-4 w-4 shrink-0 text-primary" /> : null}
                </div>
                {tier.desc_vi ? (
                  <p className="mt-1 text-xs text-text-secondary">{tier.desc_vi}</p>
                ) : null}
              </button>
            );
          })}
        </CardContent>
      </Card>

      {/* Step 2: Tap-to-Select Practical Skills, Shifts, Licenses */}
      <Card>
        <CardHeader className="pb-3">
          <CardTitle className="flex items-center gap-2 text-base">
            <Wrench className="h-4 w-4 text-primary" />
            {isVi ? "Bước 2 · Tay nghề, Ca làm & Chứng chỉ thực tế" : "Step 2 · Practical Skills, Shifts & Licenses"}
          </CardTitle>
        </CardHeader>
        <CardContent className="space-y-5">
          {/* Shifts */}
          <div className="space-y-2">
            <Label className="text-xs font-semibold">
              {isVi ? "Khả năng làm ca & tăng ca (chọn nhiều)" : "Shift & Overtime Availability"}
            </Label>
            <div className="flex flex-wrap gap-2">
              {catalog.shifts.map((s) => {
                const on = shifts.includes(s.code);
                return (
                  <button
                    key={s.code}
                    type="button"
                    onClick={() => toggleItem(shifts, s.code, setShifts)}
                    className={`rounded-full border px-3.5 py-1.5 text-xs font-medium transition-colors ${
                      on
                        ? "border-primary bg-primary text-white"
                        : "border-border bg-surface text-foreground hover:border-primary/50"
                    }`}
                  >
                    {s.label_vi}
                  </button>
                );
              })}
            </div>
          </div>

          {/* Practical Skills */}
          <div className="space-y-2">
            <Label className="text-xs font-semibold">
              {isVi ? "Kỹ năng thực hành / Công việc làm được (chọn nhiều)" : "Practical Skills"}
            </Label>
            <div className="flex flex-wrap gap-2">
              {catalog.practical_skills.map((sk) => {
                const on = practicalSkills.includes(sk.code);
                return (
                  <button
                    key={sk.code}
                    type="button"
                    onClick={() => toggleItem(practicalSkills, sk.code, setPracticalSkills)}
                    className={`rounded-full border px-3 py-1.5 text-xs font-medium transition-colors ${
                      on
                        ? "border-primary bg-primary/15 text-primary"
                        : "border-border bg-surface text-foreground hover:border-primary/40"
                    }`}
                  >
                    {on ? "✓ " : "+ "}
                    {sk.label_vi}
                  </button>
                );
              })}
            </div>
          </div>

          {/* Licenses */}
          <div className="space-y-2">
            <Label className="text-xs font-semibold">
              {isVi ? "Bằng lái xe & Chứng chỉ nghề (nếu có)" : "Licenses & Trade Certificates"}
            </Label>
            <div className="flex flex-wrap gap-2">
              {catalog.licenses.map((lic) => {
                const on = licenses.includes(lic.code);
                return (
                  <button
                    key={lic.code}
                    type="button"
                    onClick={() => toggleItem(licenses, lic.code, setLicenses)}
                    className={`rounded-full border px-3 py-1.5 text-xs font-medium transition-colors ${
                      on
                        ? "border-success bg-success/15 text-success"
                        : "border-border bg-surface text-foreground hover:border-success/40"
                    }`}
                  >
                    {on ? "✓ " : "+ "}
                    {lic.label_vi}
                  </button>
                );
              })}
            </div>
          </div>

          {/* Availability, Experience, Expected Salary */}
          <div className="grid gap-4 sm:grid-cols-3">
            <div className="space-y-1.5">
              <Label htmlFor="wd-availability" className="text-xs font-semibold">
                {isVi ? "Thời điểm đi làm" : "Availability"}
              </Label>
              <select
                id="wd-availability"
                value={availability}
                onChange={(e) => setAvailability(e.target.value)}
                className="flex h-10 w-full rounded-md border border-border bg-background px-3 text-sm text-foreground"
              >
                {catalog.availability.map((a) => (
                  <option key={a.code} value={a.code}>
                    {a.label_vi}
                  </option>
                ))}
              </select>
            </div>
            <div className="space-y-1.5">
              <Label htmlFor="wd-exp" className="text-xs font-semibold">
                {isVi ? "Số năm kinh nghiệm thực tế" : "Years of Experience"}
              </Label>
              <Input
                id="wd-exp"
                type="number"
                min={0}
                max={50}
                value={yearsExp}
                onChange={(e) => setYearsExp(e.target.value)}
              />
            </div>
            <div className="space-y-1.5">
              <Label htmlFor="wd-salary" className="text-xs font-semibold">
                {isVi ? "Mức lương mong muốn (VNĐ/tháng)" : "Expected Salary (VND/month)"}
              </Label>
              <Input
                id="wd-salary"
                type="number"
                step={500000}
                placeholder="VD: 10000000"
                value={expectedSalary}
                onChange={(e) => setExpectedSalary(e.target.value)}
              />
            </div>
          </div>
        </CardContent>
      </Card>

      {/* Step 3: Legal Information (Labor Code Art. 21) + AES-256-GCM CCCD Vault */}
      <Card>
        <CardHeader className="pb-3">
          <CardTitle className="flex items-center gap-2 text-base">
            <ClipboardCheck className="h-4 w-4 text-primary" />
            {isVi
              ? "Bước 3 · Thông tin Pháp lý (Căn cứ Hợp đồng lao động — Điều 21 BLLĐ 2019)"
              : "Step 3 · Legal Information (Labor Contract Foundation)"}
          </CardTitle>
        </CardHeader>
        <CardContent className="space-y-4">
          <div className="grid gap-4 sm:grid-cols-3">
            <div className="space-y-1.5">
              <Label htmlFor="wd-phone" className="text-xs font-semibold">
                {isVi ? "Số điện thoại liên hệ (Ẩn với NTD)" : "Phone Number (Private)"}
              </Label>
              <Input
                id="wd-phone"
                value={phoneNumber}
                onChange={(e) => setPhoneNumber(e.target.value)}
                placeholder="0909 123 456"
              />
            </div>
            <div className="space-y-1.5">
              <Label htmlFor="wd-dob" className="text-xs font-semibold">
                {isVi ? "Ngày tháng năm sinh" : "Date of Birth"}
              </Label>
              <Input
                id="wd-dob"
                type="date"
                value={dateOfBirth}
                onChange={(e) => setDateOfBirth(e.target.value)}
              />
            </div>
            <div className="space-y-1.5">
              <Label htmlFor="wd-gender" className="text-xs font-semibold">
                {isVi ? "Giới tính" : "Gender"}
              </Label>
              <select
                id="wd-gender"
                value={gender}
                onChange={(e) => setGender(e.target.value)}
                className="flex h-10 w-full rounded-md border border-border bg-background px-3 text-sm text-foreground"
              >
                <option value="male">{isVi ? "Nam" : "Male"}</option>
                <option value="female">{isVi ? "Nữ" : "Female"}</option>
                <option value="other">{isVi ? "Khác" : "Other"}</option>
              </select>
            </div>
            <div className="space-y-1.5">
              <Label htmlFor="wd-ethnicity" className="text-xs font-semibold">
                {isVi ? "Dân tộc" : "Ethnicity"}
              </Label>
              <Input
                id="wd-ethnicity"
                value={ethnicity}
                onChange={(e) => setEthnicity(e.target.value)}
              />
            </div>
            <div className="space-y-1.5">
              <Label htmlFor="wd-edu" className="text-xs font-semibold">
                {isVi ? "Trình độ văn hóa" : "Education Level"}
              </Label>
              <select
                id="wd-edu"
                value={educationLevel}
                onChange={(e) => setEducationLevel(e.target.value)}
                className="flex h-10 w-full rounded-md border border-border bg-background px-3 text-sm text-foreground"
              >
                {catalog.education_levels.map((e) => (
                  <option key={e.code} value={e.code}>
                    {e.label_vi}
                  </option>
                ))}
              </select>
            </div>
            <div className="space-y-1.5">
              <Label htmlFor="wd-health" className="text-xs font-semibold">
                {isVi ? "Tình trạng sức khỏe" : "Health Status"}
              </Label>
              <Input
                id="wd-health"
                value={healthNote}
                onChange={(e) => setHealthNote(e.target.value)}
              />
            </div>
          </div>

          {/* AES-256-GCM Encrypted CCCD Vault */}
          <div className="space-y-3 rounded-xl border border-primary/25 bg-primary-soft/20 p-4">
            <div className="flex flex-wrap items-center justify-between gap-2">
              <p className="flex items-center gap-1.5 text-xs font-bold text-foreground">
                <KeyRound className="h-4 w-4 text-primary" />
                {isVi
                  ? "Kho lưu nháp Số CCCD mã hóa AES-256-GCM (Tùy chọn · Chỉ chính chủ giải mã khi xuất PDF)"
                  : "Optional AES-256-GCM Encrypted ID Vault (Owner-only PDF Export)"}
              </p>
              {dossier.has_cccd_vault ? (
                <div className="flex items-center gap-2">
                  <Badge variant="success" className="font-mono text-[11px]">
                    <ShieldCheck className="mr-1 h-3 w-3" />
                    {dossier.cccd_masked_preview || "AES-256-GCM"}
                  </Badge>
                  <Button
                    type="button"
                    size="sm"
                    variant="ghost"
                    className="h-7 px-2 text-xs text-error hover:text-error"
                    onClick={() => deleteCccdMutation.mutate()}
                    disabled={deleteCccdMutation.isPending}
                  >
                    <Trash2 className="mr-1 h-3.5 w-3.5" />
                    {isVi ? "Xóa CCCD" : "Delete ID"}
                  </Button>
                </div>
              ) : (
                <Badge variant="outline" className="text-[10px]">
                  {isVi ? "Chưa lưu số CCCD" : "No ID stored"}
                </Badge>
              )}
            </div>
            <div className="grid gap-3 sm:grid-cols-3">
              <div className="space-y-1">
                <Label htmlFor="wd-cccd" className="text-xs">
                  {isVi ? "Số CCCD (9-12 chữ số)" : "Citizen ID (9-12 digits)"}
                </Label>
                <Input
                  id="wd-cccd"
                  type="password"
                  autoComplete="off"
                  value={cccdInput}
                  onChange={(e) => setCccdInput(e.target.value)}
                  placeholder={
                    dossier.has_cccd_vault
                      ? isVi
                        ? "Để trống để giữ số đã mã hóa..."
                        : "Leave blank to keep encrypted ID..."
                      : "079092001234"
                  }
                />
              </div>
              <div className="space-y-1">
                <Label htmlFor="wd-cccd-date" className="text-xs">
                  {isVi ? "Ngày cấp CCCD" : "Issue Date"}
                </Label>
                <Input
                  id="wd-cccd-date"
                  type="date"
                  value={cccdIssueDate}
                  onChange={(e) => setCccdIssueDate(e.target.value)}
                />
              </div>
              <div className="space-y-1">
                <Label htmlFor="wd-cccd-place" className="text-xs">
                  {isVi ? "Nơi cấp" : "Issuing Authority"}
                </Label>
                <Input
                  id="wd-cccd-place"
                  value={cccdIssuePlace}
                  onChange={(e) => setCccdIssuePlace(e.target.value)}
                />
              </div>
            </div>
            <p className="text-[11px] text-text-secondary">
              {isVi
                ? "Bảo mật tuyệt đối theo Luật BVDLCN 01/01/2026: Số CCCD gốc không lưu trong cơ sở dữ liệu, được mã hóa AES-256-GCM vào tệp riêng gắn mã người dùng và tuyệt đối không hiển thị cho Nhà tuyển dụng."
                : "PDPL 2026 Compliant: Raw ID is never stored in PostgreSQL, encrypted with per-user AES-256-GCM AAD, and strictly hidden from recruiters."}
            </p>
          </div>

          <div className="space-y-1.5">
            <Label htmlFor="wd-note" className="text-xs font-semibold">
              {isVi ? "Nguyện vọng công việc ngắn gọn (Tùy chọn)" : "Short Job Wish (Optional)"}
            </Label>
            <Input
              id="wd-note"
              value={desiredNote}
              onChange={(e) => setDesiredNote(e.target.value)}
              placeholder={
                isVi
                  ? "VD: Mong muốn làm việc ổn định lâu dài tại KCN Bàu Bàng, đóng đầy đủ BHXH."
                  : "e.g., Looking for stable long-term factory work with full social insurance."
              }
            />
          </div>

          <div className="flex flex-wrap gap-2.5 pt-1">
            <Button type="button" onClick={() => saveMutation.mutate()} disabled={saveMutation.isPending}>
              {saveMutation.isPending ? (
                <Loader2 className="mr-1.5 h-4 w-4 animate-spin" />
              ) : (
                <Save className="mr-1.5 h-4 w-4" />
              )}
              {isVi ? "Lưu Hồ sơ nhanh" : "Save Quick Dossier"}
            </Button>
          </div>
        </CardContent>
      </Card>

      {/* Export Standard VN Legal PDF (Đơn xin việc + Sơ yếu lý lịch) */}
      <Card className="border-success/35 bg-success/[0.03]">
        <CardHeader className="pb-3">
          <CardTitle className="flex items-center gap-2 text-base">
            <FileText className="h-4 w-4 text-success" />
            {isVi
              ? "Xuất bộ Hồ sơ Xin việc chuẩn Việt Nam (Đơn xin việc + Sơ yếu lý lịch — PDF A4)"
              : "Export Standard VN Job Application & Legal Resume (A4 PDF)"}
          </CardTitle>
        </CardHeader>
        <CardContent className="space-y-4">
          <div className="grid gap-3 sm:grid-cols-2">
            <div className="space-y-1">
              <Label htmlFor="pdf-company" className="text-xs">
                {isVi ? "Kính gửi Công ty / Nhà máy (Tùy chọn)" : "Target Company (Optional)"}
              </Label>
              <Input
                id="pdf-company"
                value={targetCompany}
                onChange={(e) => setTargetCompany(e.target.value)}
                placeholder={isVi ? "VD: Công ty TNHH Sản xuất KCN Bàu Bàng" : "e.g., ABC Manufacturing Co."}
              />
            </div>
            <div className="space-y-1">
              <Label htmlFor="pdf-pos" className="text-xs">
                {isVi ? "Vị trí ứng tuyển ghi trên Đơn (Tùy chọn)" : "Desired Position (Optional)"}
              </Label>
              <Input
                id="pdf-pos"
                value={desiredPosition}
                onChange={(e) => setDesiredPosition(e.target.value)}
                placeholder={isVi ? "VD: Công nhân đứng máy / Nhân viên kho vận" : "e.g., Machine Operator"}
              />
            </div>
          </div>
          <Button
            type="button"
            variant="outline"
            className="border-success/50 text-foreground hover:bg-success/10"
            onClick={handleExportPdf}
            disabled={downloadingPdf}
          >
            {downloadingPdf ? (
              <Loader2 className="mr-1.5 h-4 w-4 animate-spin" />
            ) : (
              <Download className="mr-1.5 h-4 w-4 text-success" />
            )}
            {isVi
              ? "Tải bộ Đơn xin việc & Sơ yếu lý lịch chuẩn HĐLĐ (PDF A4)"
              : "Download Standard VN Application & Resume (A4 PDF)"}
          </Button>
        </CardContent>
      </Card>
    </div>
  );
}
