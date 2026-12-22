"use client";

import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import {
  Briefcase,
  CheckCircle2,
  Loader2,
  MapPin,
  Plus,
  Send,
  ShieldCheck,
  Sparkles,
  Users,
} from "lucide-react";
import { useState } from "react";
import { toast } from "sonner";
import {
  VnAddressSelector,
  useVnIndustrialZonesQuery,
} from "@/components/shared/VnAddressSelector";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Skeleton } from "@/components/ui/skeleton";
import { Textarea } from "@/components/ui/textarea";
import { apiRequest } from "@/lib/api-client";

interface OptionItem {
  code: string;
  label_vi: string;
}

export interface EmployerJobPostingItem {
  id: string;
  title: string;
  worker_tier: string;
  position_level: string;
  job_description: string;
  requirements_text: string | null;
  work_schedule_types: string[];
  statutory_benefits: string[];
  extra_benefits: string[];
  salary_min_vnd: number | null;
  salary_max_vnd: number | null;
  salary_negotiable: boolean;
  salary_display: string;
  headcount: number;
  required_skills: string[];
  required_licenses: string[];
  min_years_exp: number;
  max_distance_km: number;
  province_code: string | null;
  ward_code: string | null;
  industrial_zone_code: string | null;
  work_address_detail: string | null;
  location_summary: string | null;
  status: "open" | "paused" | "closed";
}

interface EmployerJobsResponse {
  jobs: EmployerJobPostingItem[];
  catalog: {
    worker_tiers: OptionItem[];
    position_levels: string[];
    work_schedules: OptionItem[];
    statutory_benefits: OptionItem[];
    extra_benefits: OptionItem[];
    skills: OptionItem[];
    licenses: OptionItem[];
  };
}

interface MatchedCandidateRow {
  candidate_user_id: string;
  candidate_code: string;
  display_name: string;
  area_label: string;
  distance_km: number | null;
  worker_tier: string;
  availability_status: string;
  years_practical_exp: number;
  match_score: number;
  match_reasons: string[];
  missing_criteria: string[];
}

interface MatchedCandidatesResponse {
  job: EmployerJobPostingItem;
  candidates: MatchedCandidateRow[];
}

interface EmployerJobsPanelProps {
  defaultProvinceCode: string | null;
  defaultWardCode: string | null;
  defaultKcnCode: string | null;
  defaultStreet: string | null;
  onInviteFromJob: (args: {
    candidate_user_id: string;
    candidate_code: string;
    display_name: string;
    job: EmployerJobPostingItem;
  }) => void;
}

export function EmployerJobsPanel({
  defaultProvinceCode,
  defaultWardCode,
  defaultKcnCode,
  defaultStreet,
  onInviteFromJob,
}: EmployerJobsPanelProps) {
  const queryClient = useQueryClient();
  const [showCreateForm, setShowCreateForm] = useState(false);
  const [selectedJobId, setSelectedJobId] = useState<string | null>(null);
  const [strictTier, setStrictTier] = useState(true);
  const [strictLicenses, setStrictLicenses] = useState(false);

  // Create job form state
  const [title, setTitle] = useState("");
  const [workerTier, setWorkerTier] = useState("multi_skilled");
  const [positionLevel, setPositionLevel] = useState("Công nhân / Lao động trực tiếp");
  const [jobDesc, setJobDesc] = useState("");
  const [reqText, setReqText] = useState("");
  const [schedules, setSchedules] = useState<string[]>(["day_shift", "overtime_ok"]);
  const [statBenefits, setStatBenefits] = useState<string[]>([
    "bhxh_bhyt_bhtn",
    "phep_nam_12_ngay",
    "nghi_le_tet",
    "phu_cap_lam_dem_tang_ca",
    "bao_ho_atld",
  ]);
  const [extraBenefits, setExtraBenefits] = useState<string[]>([
    "thuong_thang_13",
    "bao_an_ca",
    "phu_cap_nha_tro_xang_xe",
  ]);
  const [salaryMin, setSalaryMin] = useState("9000000");
  const [salaryMax, setSalaryMax] = useState("13000000");
  const [salaryNeg, setSalaryNeg] = useState(false);
  const [headcount, setHeadcount] = useState("5");
  const [reqSkills, setReqSkills] = useState<string[]>([]);
  const [reqLicenses, setReqLicenses] = useState<string[]>([]);
  const [minYears, setMinYears] = useState("0");
  const [maxDist, setMaxDist] = useState("25");
  const [provCode, setProvCode] = useState<string | null>(defaultProvinceCode || "79");
  const [wardCode, setWardCode] = useState<string | null>(defaultWardCode);
  const [kcnCode, setKcnCode] = useState<string>(defaultKcnCode ?? "");
  const [street, setStreet] = useState<string | null>(defaultStreet);

  const { data: zones = [] } = useVnIndustrialZonesQuery(provCode);

  const jobsQuery = useQuery({
    queryKey: ["employer", "jobs"],
    queryFn: async () => {
      const res = await apiRequest<EmployerJobsResponse>("/employer/jobs");
      return res.data;
    },
  });

  const matchedQuery = useQuery({
    queryKey: ["employer", "job-matches", selectedJobId, strictTier, strictLicenses],
    enabled: Boolean(selectedJobId),
    queryFn: async () => {
      const res = await apiRequest<MatchedCandidatesResponse>(
        `/employer/jobs/${selectedJobId}/matched-candidates?strict_tier=${strictTier}&strict_licenses=${strictLicenses}`,
      );
      return res.data;
    },
  });

  const createJobMutation = useMutation({
    mutationFn: async () => {
      const res = await apiRequest<EmployerJobPostingItem>("/employer/jobs", {
        method: "POST",
        body: {
          title: title.trim(),
          worker_tier: workerTier,
          position_level: positionLevel,
          job_description: jobDesc.trim(),
          requirements_text: reqText.trim() || null,
          work_schedule_types: schedules,
          statutory_benefits: statBenefits,
          extra_benefits: extraBenefits,
          salary_min_vnd: salaryNeg ? null : Number(salaryMin) || null,
          salary_max_vnd: salaryNeg ? null : Number(salaryMax) || null,
          salary_negotiable: salaryNeg,
          headcount: Number(headcount) || 1,
          required_skills: reqSkills,
          required_licenses: reqLicenses,
          min_years_exp: Number(minYears) || 0,
          max_distance_km: Number(maxDist) || 25,
          province_code: provCode,
          ward_code: wardCode,
          industrial_zone_code: kcnCode || null,
          work_address_detail: street,
          status: "open",
        },
      });
      return res.data;
    },
    onSuccess: (created) => {
      setShowCreateForm(false);
      setTitle("");
      setJobDesc("");
      setReqText("");
      setSelectedJobId(created.id);
      queryClient.invalidateQueries({ queryKey: ["employer", "jobs"] });
      queryClient.invalidateQueries({ queryKey: ["employer", "billing", "overview"] });
      toast.success("Đã đăng tin tuyển dụng & kích hoạt bộ lọc ứng viên khớp tin.");
    },
    onError: (err: Error) => toast.error(err.message),
  });

  const toggle = (list: string[], code: string, setter: (v: string[]) => void) => {
    setter(list.includes(code) ? list.filter((x) => x !== code) : [...list, code]);
  };

  if (jobsQuery.isLoading || !jobsQuery.data) {
    return <Skeleton className="h-64 w-full" />;
  }

  const { jobs, catalog } = jobsQuery.data;

  return (
    <div className="space-y-5">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <div>
          <h2 className="text-base font-bold text-foreground">
            Tin tuyển dụng của Doanh nghiệp ({jobs.length})
          </h2>
          <p className="text-xs text-text-secondary">
            Đăng tin chuẩn yêu cầu thực tế & phúc lợi theo BLLĐ 2019 để hệ thống lọc chính xác ứng
            viên phù hợp (tránh đề xuất sai nhóm lao động / sai khu vực).
          </p>
        </div>
        <Button type="button" size="sm" onClick={() => setShowCreateForm((v) => !v)}>
          <Plus className="mr-1.5 h-4 w-4" />
          {showCreateForm ? "Đóng form đăng tin" : "Đăng tin tuyển dụng mới"}
        </Button>
      </div>

      {/* Create Job Posting Form */}
      {showCreateForm ? (
        <Card className="border-primary/35">
          <CardHeader className="pb-3">
            <CardTitle className="flex items-center gap-2 text-base">
              <Briefcase className="h-4 w-4 text-primary" />
              Tạo Tin Tuyển dụng mới (Chuẩn BLLĐ 2019 & Địa giới 2 cấp)
            </CardTitle>
          </CardHeader>
          <CardContent className="space-y-4">
            <div className="grid gap-4 sm:grid-cols-2">
              <div className="space-y-1.5 sm:col-span-2">
                <Label htmlFor="job-title" className="text-xs font-semibold">
                  Tiêu đề vị trí cần tuyển *
                </Label>
                <Input
                  id="job-title"
                  value={title}
                  onChange={(e) => setTitle(e.target.value)}
                  placeholder="VD: Tuyển Công nhân vận hành máy & lái xe nâng (KCN Mỹ Phước)"
                />
              </div>

              <div className="space-y-1.5">
                <Label htmlFor="job-tier" className="text-xs font-semibold">
                  Loại lao động cần tuyển *
                </Label>
                <select
                  id="job-tier"
                  value={workerTier}
                  onChange={(e) => setWorkerTier(e.target.value)}
                  className="flex h-10 w-full rounded-md border border-border bg-background px-3 text-sm text-foreground"
                >
                  {catalog.worker_tiers.map((t) => (
                    <option key={t.code} value={t.code}>
                      {t.label_vi}
                    </option>
                  ))}
                </select>
              </div>

              <div className="space-y-1.5">
                <Label htmlFor="job-level" className="text-xs font-semibold">
                  Vị trí - Cấp bậc *
                </Label>
                <select
                  id="job-level"
                  value={positionLevel}
                  onChange={(e) => setPositionLevel(e.target.value)}
                  className="flex h-10 w-full rounded-md border border-border bg-background px-3 text-sm text-foreground"
                >
                  {catalog.position_levels.map((lvl) => (
                    <option key={lvl} value={lvl}>
                      {lvl}
                    </option>
                  ))}
                </select>
              </div>

              <div className="space-y-1.5 sm:col-span-2">
                <Label htmlFor="job-desc" className="text-xs font-semibold">
                  Mô tả công việc chi tiết *
                </Label>
                <Textarea
                  id="job-desc"
                  value={jobDesc}
                  onChange={(e) => setJobDesc(e.target.value)}
                  placeholder="Mô tả rõ công việc hằng ngày, máy móc/dây chuyền, môi trường làm việc..."
                />
              </div>

              <div className="space-y-1.5 sm:col-span-2">
                <Label htmlFor="job-req" className="text-xs font-semibold">
                  Yêu cầu bổ sung (tùy chọn)
                </Label>
                <Input
                  id="job-req"
                  value={reqText}
                  onChange={(e) => setReqText(e.target.value)}
                  placeholder="VD: Sức khỏe tốt, chịu khó, ưu tiên ở gần KCN..."
                />
              </div>
            </div>

            {/* Work Schedules */}
            <div className="space-y-2">
              <Label className="text-xs font-semibold">
                Loại hình làm việc / Ca làm (chọn nhiều)
              </Label>
              <div className="flex flex-wrap gap-2">
                {catalog.work_schedules.map((s) => {
                  const on = schedules.includes(s.code);
                  return (
                    <button
                      key={s.code}
                      type="button"
                      onClick={() => toggle(schedules, s.code, setSchedules)}
                      className={`rounded-full border px-3 py-1 text-xs font-medium ${
                        on
                          ? "border-primary bg-primary text-white"
                          : "border-border bg-surface text-foreground"
                      }`}
                    >
                      {s.label_vi}
                    </button>
                  );
                })}
              </div>
            </div>

            {/* Statutory Benefits (Labor Code 2019) */}
            <div className="space-y-2 rounded-lg border border-success/30 bg-success/5 p-3">
              <Label className="flex items-center gap-1.5 text-xs font-semibold text-foreground">
                <ShieldCheck className="h-3.5 w-3.5 text-success" />
                Phúc lợi cơ bản theo Bộ luật Lao động 2019 (khuyến nghị giữ đủ)
              </Label>
              <div className="flex flex-wrap gap-2">
                {catalog.statutory_benefits.map((b) => {
                  const on = statBenefits.includes(b.code);
                  return (
                    <button
                      key={b.code}
                      type="button"
                      onClick={() => toggle(statBenefits, b.code, setStatBenefits)}
                      className={`rounded-full border px-3 py-1 text-xs font-medium ${
                        on
                          ? "border-success bg-success/15 text-success"
                          : "border-border bg-surface text-text-secondary"
                      }`}
                    >
                      {on ? "✓ " : "+ "}
                      {b.label_vi}
                    </button>
                  );
                })}
              </div>
            </div>

            {/* Extra Benefits Above Law */}
            <div className="space-y-2">
              <Label className="text-xs font-semibold">
                Phúc lợi tăng thêm hơn luật (thu hút lao động KCN)
              </Label>
              <div className="flex flex-wrap gap-2">
                {catalog.extra_benefits.map((b) => {
                  const on = extraBenefits.includes(b.code);
                  return (
                    <button
                      key={b.code}
                      type="button"
                      onClick={() => toggle(extraBenefits, b.code, setExtraBenefits)}
                      className={`rounded-full border px-3 py-1 text-xs font-medium ${
                        on
                          ? "border-primary bg-primary/15 text-primary"
                          : "border-border bg-surface text-foreground"
                      }`}
                    >
                      {on ? "✓ " : "+ "}
                      {b.label_vi}
                    </button>
                  );
                })}
              </div>
            </div>

            {/* Required Skills & Licenses */}
            <div className="space-y-2">
              <Label className="text-xs font-semibold">
                Kỹ năng thực hành yêu cầu (dùng để chấm điểm khớp ứng viên)
              </Label>
              <div className="flex flex-wrap gap-1.5">
                {catalog.skills.map((sk) => {
                  const on = reqSkills.includes(sk.code);
                  return (
                    <button
                      key={sk.code}
                      type="button"
                      onClick={() => toggle(reqSkills, sk.code, setReqSkills)}
                      className={`rounded-full border px-2.5 py-1 text-xs ${
                        on
                          ? "border-primary bg-primary text-white"
                          : "border-border bg-surface text-foreground"
                      }`}
                    >
                      {sk.label_vi}
                    </button>
                  );
                })}
              </div>
            </div>

            <div className="space-y-2">
              <Label className="text-xs font-semibold">Bằng lái / Chứng chỉ yêu cầu</Label>
              <div className="flex flex-wrap gap-1.5">
                {catalog.licenses.map((lic) => {
                  const on = reqLicenses.includes(lic.code);
                  return (
                    <button
                      key={lic.code}
                      type="button"
                      onClick={() => toggle(reqLicenses, lic.code, setReqLicenses)}
                      className={`rounded-full border px-2.5 py-1 text-xs ${
                        on
                          ? "border-success bg-success text-white"
                          : "border-border bg-surface text-foreground"
                      }`}
                    >
                      {lic.label_vi}
                    </button>
                  );
                })}
              </div>
            </div>

            {/* Salary, Headcount, Min Exp, Max Radius */}
            <div className="grid gap-3 sm:grid-cols-4">
              <div className="space-y-1">
                <Label htmlFor="job-sal-min" className="text-xs">
                  Lương tối thiểu (VNĐ)
                </Label>
                <Input
                  id="job-sal-min"
                  type="number"
                  step={500000}
                  disabled={salaryNeg}
                  value={salaryMin}
                  onChange={(e) => setSalaryMin(e.target.value)}
                />
              </div>
              <div className="space-y-1">
                <Label htmlFor="job-sal-max" className="text-xs">
                  Lương tối đa (VNĐ)
                </Label>
                <Input
                  id="job-sal-max"
                  type="number"
                  step={500000}
                  disabled={salaryNeg}
                  value={salaryMax}
                  onChange={(e) => setSalaryMax(e.target.value)}
                />
              </div>
              <div className="space-y-1">
                <Label htmlFor="job-headcount" className="text-xs">
                  Số lượng tuyển
                </Label>
                <Input
                  id="job-headcount"
                  type="number"
                  min={1}
                  value={headcount}
                  onChange={(e) => setHeadcount(e.target.value)}
                />
              </div>
              <div className="space-y-1">
                <Label htmlFor="job-dist" className="text-xs">
                  Bán kính lọc (km)
                </Label>
                <Input
                  id="job-dist"
                  type="number"
                  min={0}
                  max={200}
                  value={maxDist}
                  onChange={(e) => setMaxDist(e.target.value)}
                />
              </div>
            </div>

            <div className="flex flex-wrap items-center gap-4 text-xs">
              <label className="flex items-center gap-2">
                <input
                  type="checkbox"
                  checked={salaryNeg}
                  onChange={(e) => setSalaryNeg(e.target.checked)}
                  className="h-4 w-4 accent-primary"
                />
                Lương thỏa thuận theo tay nghề
              </label>
              <div className="flex items-center gap-2">
                <Label htmlFor="job-min-exp" className="text-xs">
                  Kinh nghiệm tối thiểu (năm):
                </Label>
                <Input
                  id="job-min-exp"
                  type="number"
                  min={0}
                  max={20}
                  value={minYears}
                  onChange={(e) => setMinYears(e.target.value)}
                  className="h-8 w-20"
                />
              </div>
            </div>

            {/* 2-Tier Work Address + KCN */}
            <div className="space-y-2">
              <VnAddressSelector
                idPrefix="job-addr"
                title="Địa điểm / Địa chỉ làm việc (Chuẩn 2 cấp 01/07/2025)"
                streetLabel="Số nhà, Lô / Đường trong KCN (Địa chỉ nơi làm việc)"
                streetPlaceholder="VD: Lô A1, Đường D1, KCN Mỹ Phước 1"
                provinceCode={provCode}
                wardCode={wardCode}
                street={street}
                isVi
                onChange={(p) => {
                  setProvCode(p.province_code);
                  setWardCode(p.ward_code);
                  setStreet(p.street);
                }}
              />
              <select
                value={kcnCode}
                onChange={(e) => setKcnCode(e.target.value)}
                className="flex h-10 w-full rounded-md border border-border bg-background px-3 text-sm text-foreground"
              >
                <option value="">-- Không thuộc KCN / Chọn KCN nơi làm việc --</option>
                {zones.map((z) => (
                  <option key={z.code} value={z.code}>
                    {z.name}
                  </option>
                ))}
              </select>
            </div>

            <Button
              type="button"
              onClick={() => createJobMutation.mutate()}
              disabled={
                title.trim().length < 4 ||
                jobDesc.trim().length < 10 ||
                !provCode ||
                createJobMutation.isPending
              }
            >
              {createJobMutation.isPending ? (
                <Loader2 className="mr-1.5 h-4 w-4 animate-spin" />
              ) : (
                <CheckCircle2 className="mr-1.5 h-4 w-4" />
              )}
              Đăng tin tuyển dụng & Lọc ứng viên phù hợp
            </Button>
          </CardContent>
        </Card>
      ) : null}

      {/* Job Postings List */}
      {jobs.length === 0 ? (
        <Card>
          <CardContent className="p-8 text-center text-sm text-text-secondary">
            Chưa có tin tuyển dụng nào. Hãy bấm <strong>Đăng tin tuyển dụng mới</strong> để lọc ứng
            viên khớp chính xác yêu cầu.
          </CardContent>
        </Card>
      ) : (
        <div className="grid gap-3 md:grid-cols-2">
          {jobs.map((job) => {
            const active = selectedJobId === job.id;
            return (
              <Card
                key={job.id}
                className={active ? "border-primary ring-1 ring-primary/30" : undefined}
              >
                <CardContent className="space-y-2.5 p-4">
                  <div className="flex items-start justify-between gap-2">
                    <div>
                      <p className="font-bold text-foreground">{job.title}</p>
                      <p className="text-xs font-semibold text-primary">
                        {job.salary_display} · Tuyển {job.headcount} người
                      </p>
                    </div>
                    <Badge variant={job.status === "open" ? "success" : "outline"}>
                      {job.status}
                    </Badge>
                  </div>
                  <p className="flex items-center gap-1 text-xs text-text-secondary">
                    <MapPin className="h-3.5 w-3.5 text-primary" />
                    {job.location_summary || "Việt Nam"} (bán kính ≤ {job.max_distance_km} km)
                  </p>
                  <div className="flex flex-wrap gap-1.5 text-[10px]">
                    <Badge variant="ai">{job.position_level}</Badge>
                    <Badge variant="outline">
                      {job.statutory_benefits.length} phúc lợi luật định
                    </Badge>
                    {job.extra_benefits.length > 0 ? (
                      <Badge variant="success">
                        +{job.extra_benefits.length} phúc lợi tăng thêm
                      </Badge>
                    ) : null}
                  </div>
                  <Button
                    type="button"
                    size="sm"
                    variant={active ? "default" : "outline"}
                    className="w-full"
                    onClick={() => setSelectedJobId(job.id)}
                  >
                    <Sparkles className="mr-1.5 h-3.5 w-3.5" />
                    {active ? "Đang lọc ứng viên theo tin này" : "Lọc ứng viên khớp tin này"}
                  </Button>
                </CardContent>
              </Card>
            );
          })}
        </div>
      )}

      {/* Matched Candidates for Selected Job */}
      {selectedJobId ? (
        <Card className="border-primary/30 bg-primary/[0.02]">
          <CardHeader className="flex flex-col gap-2 pb-3 sm:flex-row sm:items-center sm:justify-between">
            <CardTitle className="flex items-center gap-2 text-base">
              <Users className="h-4 w-4 text-primary" />
              Ứng viên khớp tin tuyển dụng ({matchedQuery.data?.candidates.length ?? 0})
            </CardTitle>
            <div className="flex flex-wrap gap-3 text-xs">
              <label className="flex items-center gap-1.5">
                <input
                  type="checkbox"
                  checked={strictTier}
                  onChange={(e) => setStrictTier(e.target.checked)}
                  className="h-3.5 w-3.5 accent-primary"
                />
                Bắt buộc đúng nhóm lao động
              </label>
              <label className="flex items-center gap-1.5">
                <input
                  type="checkbox"
                  checked={strictLicenses}
                  onChange={(e) => setStrictLicenses(e.target.checked)}
                  className="h-3.5 w-3.5 accent-primary"
                />
                Bắt buộc đủ bằng lái/chứng chỉ
              </label>
            </div>
          </CardHeader>
          <CardContent>
            {matchedQuery.isLoading ? (
              <Skeleton className="h-36 w-full" />
            ) : matchedQuery.isError ? (
              <p className="rounded-lg border border-warning/40 bg-warning/5 p-4 text-center text-xs text-foreground">
                {(matchedQuery.error as Error)?.message ||
                  "Bạn cần mua gói dịch vụ B2B để lọc ứng viên khớp tin tuyển dụng."}
              </p>
            ) : (matchedQuery.data?.candidates ?? []).length === 0 ? (
              <p className="py-6 text-center text-xs text-text-secondary">
                Không có ứng viên nào khớp đầy đủ điều kiện cứng của tin này (đúng nhóm lao động,
                kinh nghiệm & bán kính). Bạn có thể thử nới lỏng tùy chọn lọc phía trên.
              </p>
            ) : (
              <div className="grid gap-3 md:grid-cols-2">
                {(matchedQuery.data?.candidates ?? []).map((c) => (
                  <div
                    key={c.candidate_user_id}
                    className="space-y-2.5 rounded-xl border border-border bg-surface p-4"
                  >
                    <div className="flex items-start justify-between gap-2">
                      <div>
                        <div className="flex flex-wrap items-center gap-1.5">
                          <span className="font-bold text-foreground">{c.display_name}</span>
                          <Badge variant="outline" className="font-mono text-[10px]">
                            {c.candidate_code}
                          </Badge>
                          <Badge variant="success" className="font-mono text-[11px]">
                            {c.match_score}% phù hợp
                          </Badge>
                        </div>
                        <p className="mt-1 text-xs text-text-secondary">
                          {c.area_label}
                          {c.distance_km !== null ? ` · cách ~${c.distance_km} km` : ""}
                        </p>
                      </div>
                      <Button
                        type="button"
                        size="sm"
                        onClick={() => {
                          if (matchedQuery.data?.job) {
                            onInviteFromJob({
                              candidate_user_id: c.candidate_user_id,
                              candidate_code: c.candidate_code,
                              display_name: c.display_name,
                              job: matchedQuery.data.job,
                            });
                          }
                        }}
                      >
                        <Send className="mr-1.5 h-3.5 w-3.5" />
                        Mời phỏng vấn
                      </Button>
                    </div>
                    <div className="flex flex-wrap gap-1 text-[11px]">
                      {c.match_reasons.map((r) => (
                        <Badge key={r} variant="success" className="text-[10px]">
                          ✓ {r}
                        </Badge>
                      ))}
                      {c.missing_criteria.map((m) => (
                        <Badge key={m} variant="warning" className="text-[10px]">
                          ! {m}
                        </Badge>
                      ))}
                    </div>
                  </div>
                ))}
              </div>
            )}
          </CardContent>
        </Card>
      ) : null}
    </div>
  );
}
