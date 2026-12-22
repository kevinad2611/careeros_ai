"use client";

import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import {
  Briefcase,
  Building2,
  CheckCircle2,
  Clock,
  CreditCard,
  Loader2,
  Lock,
  MapPin,
  Search,
  Send,
  ShieldAlert,
  ShieldCheck,
  UserCog,
  Users,
} from "lucide-react";
import { useEffect, useState } from "react";
import { toast } from "sonner";
import {
  VnAddressSelector,
  useVnIndustrialZonesQuery,
  useVnProvincesQuery,
} from "@/components/shared/VnAddressSelector";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Skeleton } from "@/components/ui/skeleton";
import { apiRequest } from "@/lib/api-client";
import { useI18n } from "@/lib/i18n";
import { getEmployerInvitationMeta } from "@/lib/invitation-status";
import { formatWorkScheduleVi } from "@/lib/work-schedule";
import { EmployerBillingPanel } from "./EmployerBillingPanel";
import { EmployerGpkdKycCard, type GpkdMatchReport } from "./EmployerGpkdKycCard";
import {
  EmployerJobsPanel,
  type EmployerJobPostingItem,
} from "./EmployerJobsPanel";
import type { EmployerTenantContext } from "./EmployerShell";
import { EmployerTeamPanel } from "./EmployerTeamPanel";

interface EmployerAccountData {
  id: string;
  company_name: string;
  tax_code: string;
  legal_representative?: string | null;
  business_sector?: string | null;
  business_type: string;
  contact_person: string;
  contact_phone: string;
  contact_email: string;
  province_code: string | null;
  ward_code: string | null;
  industrial_zone_code: string | null;
  street_address: string | null;
  location_summary: string | null;
  kyc_status: "draft" | "pending" | "verified" | "rejected" | "suspended";
  kyc_notes: string | null;
  gpkd_file_name?: string | null;
  kyc_verification_method?: string | null;
  kyc_match_report?: GpkdMatchReport | null;
}

interface CandidateMatch {
  candidate_user_id: string;
  candidate_code: string;
  display_name: string;
  area_label: string;
  distance_km: number | null;
  current_role: string | null;
  target_role: string | null;
  worker_tier: string;
  availability_status: string;
  shift_preferences: string[];
  practical_skills: string[];
  licenses_and_certs: string[];
  years_practical_exp: number;
  expected_salary_vnd: number | null;
}

interface EmployerInvitationRow {
  id: string;
  candidate_code: string;
  candidate_name: string;
  candidate_phone: string | null;
  candidate_email: string | null;
  position_title: string;
  salary_offer_text: string;
  shift_info: string | null;
  interview_location: string;
  interview_time_text: string;
  status: string;
  contact_shared: boolean;
  candidate_note: string | null;
  start_work_date?: string | null;
  end_work_date?: string | null;
}

const TIER_LABELS: Record<string, string> = {
  unskilled_general: "Lao động phổ thông",
  skilled_trade: "Có tay nghề",
  multi_skilled: "Đa kỹ năng",
  formal_professional: "Chuyên môn chính quy",
};

export function EmployerPortalView() {
  const { locale } = useI18n();
  const isVi = locale === "vi";
  const queryClient = useQueryClient();

  const [tab, setTab] = useState<
    "profile" | "jobs" | "candidates" | "invitations" | "billing" | "team"
  >("profile");

  // Registration / KYC form state
  const [companyName, setCompanyName] = useState("");
  const [taxCode, setTaxCode] = useState("");
  const [legalRepresentative, setLegalRepresentative] = useState("");
  const [businessSector, setBusinessSector] = useState("");
  const [businessType, setBusinessType] = useState("factory");
  const [contactPerson, setContactPerson] = useState("");
  const [contactPhone, setContactPhone] = useState("");
  const [contactEmail, setContactEmail] = useState("");
  const [provinceCode, setProvinceCode] = useState<string | null>("79");
  const [wardCode, setWardCode] = useState<string | null>(null);
  const [streetAddress, setStreetAddress] = useState<string | null>(null);
  const [kcnCode, setKcnCode] = useState<string>("");

  // Candidate search filters
  const [filterProvince, setFilterProvince] = useState("");
  const [filterRadius, setFilterRadius] = useState("30");
  const [filterTier, setFilterTier] = useState("");

  // Invite drawer state
  const [inviteTarget, setInviteTarget] = useState<{
    candidate_user_id: string;
    candidate_code: string;
    display_name: string;
  } | null>(null);
  const [invJobId, setInvJobId] = useState<string | null>(null);
  const [invPosition, setInvPosition] = useState("");
  const [invSalary, setInvSalary] = useState("9 - 12 triệu VNĐ/tháng");
  const [invShift, setInvShift] = useState("Giờ hành chính / Xoay ca có phụ cấp");
  const [invLocation, setInvLocation] = useState("");
  const [invTime, setInvTime] = useState("09:00 Thứ Hai tuần tới");
  const [invMessage, setInvMessage] = useState("");
  const [hireTargetId, setHireTargetId] = useState<string | null>(null);
  const [hireStartDate, setHireStartDate] = useState<string>(() =>
    new Date().toISOString().slice(0, 10),
  );
  const [endTargetId, setEndTargetId] = useState<string | null>(null);
  const [endWorkDate, setEndWorkDate] = useState<string>(() =>
    new Date().toISOString().slice(0, 10),
  );

  const { data: provinces = [] } = useVnProvincesQuery();
  const { data: zones = [] } = useVnIndustrialZonesQuery(provinceCode);

  const contextQuery = useQuery({
    queryKey: ["employer", "me", "context"],
    queryFn: async () => {
      const res = await apiRequest<EmployerTenantContext>("/employer/me/context");
      return res.data;
    },
  });
  const permissions = contextQuery.data?.permissions ?? [];
  const hasPerm = (p: string) => permissions.includes(p);

  const employerQuery = useQuery({
    queryKey: ["employer", "me"],
    queryFn: async () => {
      const res = await apiRequest<EmployerAccountData | null>("/employer/me");
      return res.data;
    },
  });

  useEffect(() => {
    const e = employerQuery.data;
    if (!e) return;
    setCompanyName(e.company_name || "");
    setTaxCode(e.tax_code || "");
    setLegalRepresentative(e.legal_representative || "");
    setBusinessSector(e.business_sector || "");
    setBusinessType(e.business_type);
    setContactPerson(e.contact_person);
    setContactPhone(e.contact_phone);
    setContactEmail(e.contact_email);
    setProvinceCode(e.province_code);
    setWardCode(e.ward_code);
    setStreetAddress(e.street_address);
    setKcnCode(e.industrial_zone_code ?? "");
    if (!invLocation && e.location_summary) {
      setInvLocation(
        e.street_address ? `${e.street_address}, ${e.location_summary}` : e.location_summary,
      );
    }
  }, [employerQuery.data, invLocation]);

  const empId = employerQuery.data?.id ?? null;
  const isVerified = employerQuery.data?.kyc_status === "verified";

  const billingOverviewQuery = useQuery({
    queryKey: ["employer", "billing", "overview"],
    enabled: Boolean(empId) && hasPerm("billing:read"),
    queryFn: async () => {
      const res = await apiRequest<{
        wallet: {
          job_post_credits: number;
          candidate_credits: number;
          active_until: string | null;
          is_expired: boolean;
        };
      }>("/employer/billing/overview");
      return res.data;
    },
  });

  const b2bWallet = billingOverviewQuery.data?.wallet;
  const step1Done = isVerified;
  const hasActiveB2BPackage = Boolean(
    b2bWallet &&
      !b2bWallet.is_expired &&
      (b2bWallet.job_post_credits > 0 || b2bWallet.candidate_credits > 0),
  );
  const step3Done = step1Done && hasActiveB2BPackage;

  const candidatesQuery = useQuery({
    queryKey: ["employer", empId, "candidates", filterProvince, filterRadius, filterTier],
    enabled: tab === "candidates" && isVerified && Boolean(empId),
    queryFn: async () => {
      const params = new URLSearchParams();
      if (filterProvince) params.set("province_code", filterProvince);
      if (filterRadius) params.set("radius_km", filterRadius);
      if (filterTier) params.set("worker_tier", filterTier);
      const res = await apiRequest<CandidateMatch[]>(`/employer/candidates?${params.toString()}`);
      return res.data;
    },
  });

  const invitationsQuery = useQuery({
    queryKey: ["employer", empId, "invitations"],
    enabled: tab === "invitations" && Boolean(empId),
    queryFn: async () => {
      const res = await apiRequest<EmployerInvitationRow[]>("/employer/invitations");
      return res.data;
    },
  });

  const saveEmployerMutation = useMutation({
    mutationFn: async () => {
      const res = await apiRequest<EmployerAccountData>("/employer/me", {
        method: "PUT",
        body: {
          company_name: companyName.trim(),
          tax_code: taxCode.trim(),
          legal_representative: legalRepresentative.trim() || null,
          business_sector: businessSector.trim() || null,
          business_type: businessType,
          contact_person: contactPerson.trim(),
          contact_phone: contactPhone.trim(),
          contact_email: contactEmail.trim(),
          province_code: provinceCode,
          ward_code: wardCode,
          industrial_zone_code: kcnCode || null,
          street_address: streetAddress,
        },
      });
      return res.data;
    },
    onSuccess: (updated) => {
      queryClient.setQueryData(["employer", "me"], updated);
      toast.success(
        isVi
          ? "Đã lưu hồ sơ Doanh nghiệp. Quản trị viên sẽ xác thực MST (KYC) trong Control Panel."
          : "Employer profile saved.",
      );
    },
    onError: (err: Error) => toast.error(err.message),
  });

  const sendInviteMutation = useMutation({
    mutationFn: async () => {
      if (!inviteTarget) return null;
      const res = await apiRequest("/employer/invitations", {
        method: "POST",
        body: {
          candidate_user_id: inviteTarget.candidate_user_id,
          job_posting_id: invJobId,
          position_title: invPosition.trim(),
          salary_offer_text: invSalary.trim(),
          shift_info: invShift.trim() || null,
          interview_location: invLocation.trim(),
          interview_time_text: invTime.trim(),
          message: invMessage.trim() || null,
        },
      });
      return res.data;
    },
    onSuccess: () => {
      setInviteTarget(null);
      setInvJobId(null);
      setInvPosition("");
      setInvMessage("");
      queryClient.invalidateQueries({ queryKey: ["employer", "invitations"] });
      queryClient.invalidateQueries({ queryKey: ["employer", "billing", "overview"] });
      toast.success(
        isVi
          ? "Đã gửi lời mời phỏng vấn. SĐT ứng viên sẽ mở khóa ngay khi ứng viên bấm Đồng ý."
          : "Interview invitation sent.",
      );
    },
    onError: (err: Error) => toast.error(err.message),
  });

  const outcomeMutation = useMutation({
    mutationFn: async (args: {
      id: string;
      status: string;
      startWorkDate?: string;
      endWorkDate?: string;
    }) => {
      const res = await apiRequest(`/employer/invitations/${args.id}/outcome`, {
        method: "PATCH",
        body: {
          status: args.status,
          ...(args.startWorkDate ? { start_work_date: args.startWorkDate } : {}),
          ...(args.endWorkDate ? { end_work_date: args.endWorkDate } : {}),
        },
      });
      return res.data;
    },
    onSuccess: (_, vars) => {
      queryClient.invalidateQueries({ queryKey: ["employer", "invitations"] });
      queryClient.invalidateQueries({ queryKey: ["employer", "billing", "overview"] });
      setHireTargetId(null);
      setEndTargetId(null);
      toast.success(
        vars.status === "hired"
          ? "Đã xác nhận Trúng tuyển, lưu ngày nhận việc & thu hồi PII trên cổng tuyển dụng."
          : vars.status === "employment_ended"
            ? "Đã cập nhật trạng thái Kết thúc làm việc / Hết hạn HĐLĐ."
            : isVi
              ? "Đã cập nhật trạng thái ứng viên."
              : "Invitation status updated.",
      );
    },
    onError: (err: Error) => toast.error(err.message),
  });

  if (employerQuery.isLoading) {
    return (
      <div className="space-y-4">
        <Skeleton className="h-12 w-full" />
        <Skeleton className="h-72 w-full" />
      </div>
    );
  }

  const emp = employerQuery.data;

  const kycBadgeLabel =
    emp?.kyc_status === "verified"
      ? isVi
        ? "Doanh nghiệp đã xác thực GPKD"
        : "Verified Employer"
      : emp?.kyc_status === "draft"
        ? isVi
          ? "Chưa hoàn thiện hồ sơ công ty"
          : "Draft Company Profile"
        : emp?.kyc_status === "rejected"
          ? isVi
            ? "Hồ sơ GPKD bị từ chối"
            : "KYC Rejected"
          : emp?.kyc_status === "suspended"
            ? isVi
              ? "Tài khoản đang tạm khóa"
              : "Suspended"
            : isVi
              ? "Chờ xác thực GPKD"
              : "Pending eKYC";

  const workflowSteps: Array<{
    id: "profile" | "team" | "billing" | "jobs" | "candidates" | "invitations";
    stepNum: number;
    label: string;
    locked: boolean;
    done: boolean;
    visible: boolean;
    icon: typeof Building2;
  }> = [
    {
      id: "profile",
      stepNum: 1,
      label: isVi ? "Hồ sơ & GPKD" : "Company & eKYC",
      locked: false,
      done: step1Done,
      visible: true,
      icon: Building2,
    },
    {
      id: "team",
      stepNum: 2,
      label: isVi ? "Nhân sự HR" : "HR Team",
      locked: !step1Done,
      done: false,
      visible: hasPerm("team:manage"),
      icon: UserCog,
    },
    {
      id: "billing",
      stepNum: 3,
      label: isVi ? "Gói & Ví B2B" : "B2B Plans",
      locked: !step1Done,
      done: step3Done,
      visible: hasPerm("billing:read"),
      icon: CreditCard,
    },
    {
      id: "jobs",
      stepNum: 4,
      label: isVi ? "Tin tuyển & Lọc" : "Jobs & Match",
      locked: !step3Done,
      done: false,
      visible: hasPerm("jobs:read"),
      icon: Briefcase,
    },
    {
      id: "candidates",
      stepNum: 5,
      label: isVi ? "Tìm ứng viên" : "Find Talent",
      locked: !step3Done,
      done: false,
      visible: hasPerm("candidates:search"),
      icon: Search,
    },
    {
      id: "invitations",
      stepNum: 6,
      label: isVi ? "Lời mời PV" : "Invitations",
      locked: !step3Done,
      done: false,
      visible: hasPerm("invitations:read"),
      icon: Users,
    },
  ];

  const renderLockedGate = (args: {
    requiresStep: 1 | 3;
    featureName: string;
  }) => {
    const needStep1 = args.requiresStep === 1 || !step1Done;
    return (
      <Card className="border-warning/40 bg-warning/5">
        <CardContent className="flex flex-col gap-3 p-5 sm:flex-row sm:items-center sm:justify-between">
          <div className="flex items-start gap-3">
            <ShieldAlert className="mt-0.5 h-6 w-6 shrink-0 text-warning" />
            <div className="space-y-1 text-sm">
              <p className="font-bold text-foreground">
                {needStep1
                  ? `Cần hoàn tất Bước 1 (Hồ sơ & Xác thực GPKD) để mở khóa ${args.featureName}`
                  : `Cần kích hoạt Bước 3 (Gói & Ví B2B) để mở khóa ${args.featureName}`}
              </p>
              <p className="text-xs leading-relaxed text-text-secondary">
                {needStep1
                  ? "Vui lòng điền đầy đủ thông tin pháp lý công ty và tải bản scan Giấy phép kinh doanh tại Bước 1 để hệ thống tự động đối chiếu và bật xác thực danh tính."
                  : "Doanh nghiệp của bạn đã xác thực GPKD. Hãy chọn gói dịch vụ B2B phù hợp (theo tin, theo gói ứng viên, theo ngày/tuần/tháng/quý/năm) tại Bước 3 để bắt đầu tuyển dụng."}
              </p>
            </div>
          </div>
          <Button
            type="button"
            size="sm"
            className="shrink-0"
            onClick={() => setTab(needStep1 ? "profile" : "billing")}
          >
            {needStep1 ? "Về Bước 1 · Xác thực GPKD" : "Mở Bước 3 · Gói & Ví B2B"}
          </Button>
        </CardContent>
      </Card>
    );
  };

  return (
    <div className="space-y-5">
      {/* Row 1: Clean Full-Width Title & Status */}
      <div className="space-y-1.5">
        <div className="flex flex-wrap items-center gap-2">
          <h1 className="text-xl font-bold tracking-tight text-foreground sm:text-2xl">
            {isVi ? "Cổng Nhà tuyển dụng & Tuyển dụng Khu vực" : "Local Employer Portal"}
          </h1>
          {emp ? (
            <Badge
              variant={emp.kyc_status === "verified" ? "success" : "warning"}
              className="gap-1"
            >
              {emp.kyc_status === "verified" ? (
                <ShieldCheck className="h-3 w-3" />
              ) : (
                <Clock className="h-3 w-3" />
              )}
              {kycBadgeLabel}
            </Badge>
          ) : (
            <Badge variant="outline">B2B · Chưa đăng ký</Badge>
          )}
        </div>
        <p className="text-xs leading-relaxed text-text-secondary sm:text-sm">
          {isVi
            ? "Thực hiện lần lượt theo 6 bước bên dưới: Xác thực GPKD → Thiết lập nhân sự HR → Kích hoạt Gói B2B → Đăng tin, lọc ứng viên & mời phỏng vấn minh bạch."
            : "Follow the 6 guided steps below: Verify GPKD → Setup HR Team → Activate B2B Plan → Post Jobs, Match Talent & Send Invitations."}
        </p>
      </div>

      {/* Row 2: Full-Width Guided 6-Step Workflow Stepper (Desktop 6-col, Tablet 3-col, Mobile 2-col — Zero Truncation) */}
      <nav
        aria-label="Quy trình Nhà tuyển dụng 6 bước"
        className="grid grid-cols-2 gap-2 sm:grid-cols-3 xl:grid-cols-6"
      >
        {workflowSteps
          .filter((s) => s.visible)
          .map((s) => {
            const isActive = tab === s.id;
            return (
              <button
                key={s.id}
                type="button"
                onClick={() => setTab(s.id)}
                className={`flex flex-col justify-between gap-1.5 rounded-xl border p-2.5 text-left transition-all ${
                  isActive
                    ? "border-primary bg-primary text-white shadow-sm"
                    : s.locked
                      ? "border-border bg-surface-muted/50 text-text-secondary hover:border-border"
                      : "border-border bg-surface text-foreground hover:border-primary/40 hover:bg-primary/[0.02]"
                }`}
              >
                <div className="flex items-center justify-between gap-1">
                  <span
                    className={`flex h-5 w-5 shrink-0 items-center justify-center rounded-full text-[10px] font-bold ${
                      isActive
                        ? "bg-white/20 text-white"
                        : s.done
                          ? "bg-success/15 text-success"
                          : s.locked
                            ? "bg-surface-muted text-text-muted"
                            : "bg-primary/10 text-primary"
                    }`}
                  >
                    {s.done ? "✓" : s.stepNum}
                  </span>
                  {s.locked ? (
                    <Lock
                      className={`h-3.5 w-3.5 shrink-0 ${
                        isActive ? "text-white/80" : "text-text-muted"
                      }`}
                    />
                  ) : s.done ? (
                    <span
                      className={`text-[10px] font-semibold ${
                        isActive ? "text-white/90" : "text-success"
                      }`}
                    >
                      Xong
                    </span>
                  ) : (
                    <span
                      className={`text-[10px] font-medium ${
                        isActive ? "text-white/80" : "text-text-muted"
                      }`}
                    >
                      Bước {s.stepNum}
                    </span>
                  )}
                </div>
                <span className="text-xs font-semibold leading-tight">{s.label}</span>
              </button>
            );
          })}
      </nav>

      {/* Tab 1: Step 2A Company Profile & Step 2B Automated GPKD eKYC */}
      {tab === "profile" ? (
        <div className="space-y-5">
          <Card>
            <CardHeader className="pb-3">
              <CardTitle className="flex items-center gap-2 text-base">
                <Building2 className="h-5 w-5 text-primary" />
                {isVi
                  ? "Bước 2A · Hoàn thiện Hồ sơ Pháp lý Doanh nghiệp (khớp theo GPKD)"
                  : "Step 2A · Complete Legal Company Profile"}
              </CardTitle>
              <p className="text-xs text-text-secondary">
                Điền chính xác thông tin theo Giấy chứng nhận đăng ký doanh nghiệp (GPKD/ĐKKD), sau
                đó tải bản scan ở mục 2B bên dưới để hệ thống tự động đối chiếu và xác thực danh
                tính.
              </p>
            </CardHeader>
            <CardContent className="space-y-4">
              <div className="grid gap-4 sm:grid-cols-2">
                <div className="space-y-1.5">
                  <Label htmlFor="emp-name" className="text-xs font-semibold">
                    Tên pháp lý Doanh nghiệp / Nhà máy (theo GPKD) *
                  </Label>
                  <Input
                    id="emp-name"
                    value={companyName}
                    onChange={(e) => setCompanyName(e.target.value)}
                    placeholder="VD: Công ty TNHH MTV Công Nghệ A Phát"
                  />
                </div>
                <div className="space-y-1.5">
                  <Label htmlFor="emp-tax" className="text-xs font-semibold">
                    Mã số thuế (MST · 10–14 ký tự) *
                  </Label>
                  <Input
                    id="emp-tax"
                    value={taxCode}
                    onChange={(e) => setTaxCode(e.target.value)}
                    placeholder="3701234567"
                    className="font-mono"
                  />
                </div>
                <div className="space-y-1.5">
                  <Label htmlFor="emp-legal-rep" className="text-xs font-semibold">
                    Người đại diện theo pháp luật (theo GPKD) *
                  </Label>
                  <Input
                    id="emp-legal-rep"
                    value={legalRepresentative}
                    onChange={(e) => setLegalRepresentative(e.target.value)}
                    placeholder="VD: Nguyễn Văn A"
                  />
                </div>
                <div className="space-y-1.5">
                  <Label htmlFor="emp-sector" className="text-xs font-semibold">
                    Lĩnh vực hoạt động chính *
                  </Label>
                  <Input
                    id="emp-sector"
                    value={businessSector}
                    onChange={(e) => setBusinessSector(e.target.value)}
                    placeholder="VD: Sản xuất linh kiện điện tử / Gia công cơ khí / Logistics"
                  />
                </div>
                <div className="space-y-1.5">
                  <Label htmlFor="emp-type" className="text-xs font-semibold">
                    Loại hình cơ sở làm việc
                  </Label>
                  <select
                    id="emp-type"
                    value={businessType}
                  onChange={(e) => setBusinessType(e.target.value)}
                  className="flex h-10 w-full rounded-md border border-border bg-background px-3 text-sm text-foreground"
                >
                  <option value="factory">Nhà máy sản xuất (KCN)</option>
                  <option value="workshop">Nhà xưởng / Cơ sở gia công</option>
                  <option value="logistics_warehouse">Kho vận / Logistics</option>
                  <option value="enterprise">Văn phòng / Doanh nghiệp</option>
                  <option value="service_retail">Dịch vụ / Nhà hàng / Bán lẻ</option>
                </select>
              </div>
              <div className="space-y-1.5">
                <Label htmlFor="emp-kcn" className="text-xs font-semibold">
                  Khu công nghiệp đặt nhà máy (nếu có)
                </Label>
                <select
                  id="emp-kcn"
                  value={kcnCode}
                  onChange={(e) => setKcnCode(e.target.value)}
                  className="flex h-10 w-full rounded-md border border-border bg-background px-3 text-sm text-foreground"
                >
                  <option value="">-- Ngoài KCN / Chọn KCN --</option>
                  {zones.map((z) => (
                    <option key={z.code} value={z.code}>
                      {z.name}
                    </option>
                  ))}
                </select>
              </div>
              <div className="space-y-1.5">
                <Label htmlFor="emp-person" className="text-xs font-semibold">
                  Người phụ trách tuyển dụng (HR) *
                </Label>
                <Input
                  id="emp-person"
                  value={contactPerson}
                  onChange={(e) => setContactPerson(e.target.value)}
                  placeholder="Nguyễn Thị HR"
                />
              </div>
              <div className="grid gap-3 sm:grid-cols-2">
                <div className="space-y-1.5">
                  <Label htmlFor="emp-phone" className="text-xs font-semibold">
                    SĐT Tuyển dụng *
                  </Label>
                  <Input
                    id="emp-phone"
                    value={contactPhone}
                    onChange={(e) => setContactPhone(e.target.value)}
                    placeholder="0274 3888 999"
                  />
                </div>
                <div className="space-y-1.5">
                  <Label htmlFor="emp-email" className="text-xs font-semibold">
                    Email Doanh nghiệp *
                  </Label>
                  <Input
                    id="emp-email"
                    value={contactEmail}
                    onChange={(e) => setContactEmail(e.target.value)}
                    placeholder="hr@company.vn"
                  />
                </div>
              </div>
            </div>

            <VnAddressSelector
              idPrefix="emp-addr"
              title="Địa chỉ Nhà máy / Văn phòng / Nhà xưởng (Chuẩn 2 cấp 01/07/2025)"
              streetLabel="Số nhà, Lô / Đường trong KCN (Địa chỉ nhà máy / văn phòng)"
              streetPlaceholder="VD: Lô A1, Đường D1, KCN Mỹ Phước 1"
              provinceCode={provinceCode}
              wardCode={wardCode}
              street={streetAddress}
              isVi={isVi}
              onChange={(p) => {
                setProvinceCode(p.province_code);
                setWardCode(p.ward_code);
                setStreetAddress(p.street);
              }}
            />

            <Button
              type="button"
              onClick={() => saveEmployerMutation.mutate()}
              disabled={
                !companyName.trim() ||
                !taxCode.trim() ||
                !legalRepresentative.trim() ||
                !contactPerson.trim() ||
                !provinceCode ||
                saveEmployerMutation.isPending
              }
            >
              {saveEmployerMutation.isPending ? (
                <Loader2 className="mr-1.5 h-4 w-4 animate-spin" />
              ) : (
                <CheckCircle2 className="mr-1.5 h-4 w-4" />
              )}
              {emp?.tax_code ? "Lưu Hồ sơ Doanh nghiệp" : "Lưu Hồ sơ để sang Bước 2B (Tải GPKD)"}
            </Button>
          </CardContent>
        </Card>

        <EmployerGpkdKycCard
          kycStatus={emp?.kyc_status ?? "draft"}
          gpkdFileName={emp?.gpkd_file_name}
          matchReport={emp?.kyc_match_report}
          profileReadyForUpload={Boolean(
            emp?.company_name && emp?.tax_code && emp?.legal_representative,
          )}
          onGoToNextStep={() => setTab(hasPerm("billing:read") ? "billing" : "jobs")}
        />
      </div>
      ) : null}

      {/* Step 4: Job Postings & Exact Job-Matched Candidates (Requires Step 3) */}
      {tab === "jobs" ? (
        !step3Done ? (
          renderLockedGate({ requiresStep: 3, featureName: "Tin tuyển dụng & Lọc khớp" })
        ) : (
          <div className="space-y-4">
            <EmployerJobsPanel
              defaultProvinceCode={emp?.province_code ?? "79"}
              defaultWardCode={emp?.ward_code ?? null}
              defaultKcnCode={emp?.industrial_zone_code ?? null}
              defaultStreet={emp?.street_address ?? null}
              onInviteFromJob={({
                candidate_user_id,
                candidate_code,
                display_name,
                job,
              }: {
                candidate_user_id: string;
                candidate_code: string;
                display_name: string;
                job: EmployerJobPostingItem;
              }) => {
                setInviteTarget({ candidate_user_id, candidate_code, display_name });
                setInvJobId(job.id);
                setInvPosition(job.title);
                setInvSalary(job.salary_display);
                setInvShift(
                  formatWorkScheduleVi(job.work_schedule_types) || "Theo lịch làm ca của tin",
                );
                setInvLocation(
                  job.work_address_detail && job.location_summary
                    ? `${job.work_address_detail}, ${job.location_summary}`
                    : job.location_summary || invLocation,
                );
              }}
            />
            {inviteTarget ? (
              <Card className="border-primary/40 bg-primary/[0.03]">
                <CardHeader className="pb-2">
                  <CardTitle className="text-base">
                    Gửi lời mời phỏng vấn theo tin tuyển tới {inviteTarget.display_name} (
                    {inviteTarget.candidate_code})
                  </CardTitle>
                </CardHeader>
                <CardContent className="space-y-3">
                  <div className="grid gap-3 sm:grid-cols-2">
                    <Input
                      value={invPosition}
                      onChange={(e) => setInvPosition(e.target.value)}
                      placeholder="Vị trí tuyển dụng *"
                    />
                    <Input
                      value={invSalary}
                      onChange={(e) => setInvSalary(e.target.value)}
                      placeholder="Mức lương đề xuất *"
                    />
                    <Input
                      value={invShift}
                      onChange={(e) => setInvShift(e.target.value)}
                      placeholder="Ca làm việc"
                    />
                    <Input
                      value={invTime}
                      onChange={(e) => setInvTime(e.target.value)}
                      placeholder="Thời gian phỏng vấn *"
                    />
                    <Input
                      value={invLocation}
                      onChange={(e) => setInvLocation(e.target.value)}
                      placeholder="Địa điểm nhà máy / phỏng vấn *"
                      className="sm:col-span-2"
                    />
                    <Input
                      value={invMessage}
                      onChange={(e) => setInvMessage(e.target.value)}
                      placeholder="Lời nhắn gửi ứng viên (VD: mang theo hồ sơ photo, liên hệ cổng bảo vệ gặp chị HR...)"
                      className="sm:col-span-2"
                    />
                  </div>
                  <div className="flex gap-2">
                    <Button
                      type="button"
                      onClick={() => sendInviteMutation.mutate()}
                      disabled={
                        !invPosition.trim() || !invLocation.trim() || sendInviteMutation.isPending
                      }
                    >
                      {sendInviteMutation.isPending ? (
                        <Loader2 className="mr-1.5 h-4 w-4 animate-spin" />
                      ) : (
                        <Send className="mr-1.5 h-4 w-4" />
                      )}
                      Xác nhận gửi lời mời
                    </Button>
                    <Button
                      type="button"
                      variant="outline"
                      onClick={() => {
                        setInviteTarget(null);
                        setInvJobId(null);
                      }}
                    >
                      Hủy
                    </Button>
                  </div>
                </CardContent>
              </Card>
            ) : null}
          </div>
        )
      ) : null}

      {/* Step 5: Local Candidate Search (Requires Step 3) */}
      {tab === "candidates" ? (
        !step3Done ? (
          renderLockedGate({ requiresStep: 3, featureName: "Tìm ứng viên khu vực" })
        ) : (
          <div className="space-y-4">
            <Card>
              <CardContent className="grid gap-3 p-4 sm:grid-cols-3">
                <select
                  value={filterProvince}
                  onChange={(e) => setFilterProvince(e.target.value)}
                  className="h-10 rounded-md border border-border bg-background px-3 text-sm text-foreground"
                >
                  <option value="">Tất cả 34 Tỉnh/Thành (ưu tiên gần nhà máy)</option>
                  {provinces.map((p) => (
                    <option key={p.code} value={p.code}>
                      {p.name}
                    </option>
                  ))}
                </select>
                <select
                  value={filterRadius}
                  onChange={(e) => setFilterRadius(e.target.value)}
                  className="h-10 rounded-md border border-border bg-background px-3 text-sm text-foreground"
                >
                  <option value="10">Bán kính ≤ 10 km quanh nhà máy</option>
                  <option value="20">Bán kính ≤ 20 km</option>
                  <option value="30">Bán kính ≤ 30 km</option>
                  <option value="50">Bán kính ≤ 50 km</option>
                  <option value="0">Không giới hạn khoảng cách</option>
                </select>
                <select
                  value={filterTier}
                  onChange={(e) => setFilterTier(e.target.value)}
                  className="h-10 rounded-md border border-border bg-background px-3 text-sm text-foreground"
                >
                  <option value="">Tất cả 4 nhóm lao động</option>
                  <option value="unskilled_general">Lao động phổ thông / Chưa tay nghề</option>
                  <option value="skilled_trade">Lao động có tay nghề</option>
                  <option value="multi_skilled">Lao động đa kỹ năng</option>
                  <option value="formal_professional">Chuyên môn chính quy</option>
                </select>
              </CardContent>
            </Card>

            {candidatesQuery.isLoading ? (
              <Skeleton className="h-44 w-full" />
            ) : (candidatesQuery.data ?? []).length === 0 ? (
              <Card>
                <CardContent className="p-8 text-center text-sm text-text-secondary">
                  Chưa có ứng viên nào đang bật tìm việc khớp bộ lọc khu vực hiện tại.
                </CardContent>
              </Card>
            ) : (
              <div className="grid gap-4 md:grid-cols-2">
                {(candidatesQuery.data ?? []).map((c) => (
                  <Card key={c.candidate_user_id}>
                    <CardContent className="space-y-3 p-4">
                      <div className="flex items-start justify-between gap-2">
                        <div>
                          <div className="flex flex-wrap items-center gap-1.5">
                            <span className="font-bold text-foreground">{c.display_name}</span>
                            <Badge variant="outline" className="font-mono text-[10px]">
                              {c.candidate_code}
                            </Badge>
                            <Badge variant="ai" className="text-[10px]">
                              {TIER_LABELS[c.worker_tier] ?? c.worker_tier}
                            </Badge>
                          </div>
                          <p className="mt-1 flex items-center gap-1 text-xs text-text-secondary">
                            <MapPin className="h-3.5 w-3.5 text-primary" />
                            {c.area_label}
                            {c.distance_km !== null ? ` · cách ~${c.distance_km} km` : ""}
                          </p>
                        </div>
                        <Button
                          type="button"
                          size="sm"
                          onClick={() => {
                            setInviteTarget(c);
                            setInvPosition(c.target_role || c.current_role || "Công nhân sản xuất");
                          }}
                        >
                          <Send className="mr-1.5 h-3.5 w-3.5" />
                          Mời phỏng vấn
                        </Button>
                      </div>
                      <div className="flex flex-wrap gap-1.5 text-[11px]">
                        {c.practical_skills.slice(0, 4).map((s) => (
                          <Badge key={s} variant="outline">
                            {s}
                          </Badge>
                        ))}
                        {c.licenses_and_certs.slice(0, 3).map((l) => (
                          <Badge key={l} variant="success">
                            {l}
                          </Badge>
                        ))}
                      </div>
                      <p className="text-[11px] text-text-muted">
                        SĐT, Email, Số nhà & CCCD được ẩn theo Luật BVDLCN 2026 — chỉ mở khóa khi
                        ứng viên đồng ý lời mời phỏng vấn.
                      </p>
                    </CardContent>
                  </Card>
                ))}
              </div>
            )}

            {/* Invite Composer Card */}
            {inviteTarget ? (
              <Card className="border-primary/40 bg-primary/[0.03]">
                <CardHeader className="pb-2">
                  <CardTitle className="text-base">
                    Gửi lời mời phỏng vấn tới {inviteTarget.display_name} ({inviteTarget.candidate_code})
                  </CardTitle>
                </CardHeader>
                <CardContent className="space-y-3">
                  <div className="grid gap-3 sm:grid-cols-2">
                    <Input
                      value={invPosition}
                      onChange={(e) => setInvPosition(e.target.value)}
                      placeholder="Vị trí tuyển dụng *"
                    />
                    <Input
                      value={invSalary}
                      onChange={(e) => setInvSalary(e.target.value)}
                      placeholder="Mức lương đề xuất *"
                    />
                    <Input
                      value={invShift}
                      onChange={(e) => setInvShift(e.target.value)}
                      placeholder="Ca làm việc"
                    />
                    <Input
                      value={invTime}
                      onChange={(e) => setInvTime(e.target.value)}
                      placeholder="Thời gian phỏng vấn *"
                    />
                    <Input
                      value={invLocation}
                      onChange={(e) => setInvLocation(e.target.value)}
                      placeholder="Địa điểm nhà máy / phỏng vấn *"
                      className="sm:col-span-2"
                    />
                    <Input
                      value={invMessage}
                      onChange={(e) => setInvMessage(e.target.value)}
                      placeholder="Lời nhắn gửi ứng viên (VD: mang theo hồ sơ photo, liên hệ cổng bảo vệ gặp chị HR...)"
                      className="sm:col-span-2"
                    />
                  </div>
                  <div className="flex gap-2">
                    <Button
                      type="button"
                      onClick={() => sendInviteMutation.mutate()}
                      disabled={!invPosition.trim() || !invLocation.trim() || sendInviteMutation.isPending}
                    >
                      {sendInviteMutation.isPending ? (
                        <Loader2 className="mr-1.5 h-4 w-4 animate-spin" />
                      ) : (
                        <Send className="mr-1.5 h-4 w-4" />
                      )}
                      Xác nhận gửi lời mời
                    </Button>
                    <Button type="button" variant="outline" onClick={() => setInviteTarget(null)}>
                      Hủy
                    </Button>
                  </div>
                </CardContent>
              </Card>
            ) : null}
          </div>
        )
      ) : null}

      {/* Step 6: Sent Invitations (Requires Step 3) */}
      {tab === "invitations" ? (
        !step3Done ? (
          renderLockedGate({ requiresStep: 3, featureName: "Lời mời phỏng vấn" })
        ) : (
        <div className="space-y-3">
          {(invitationsQuery.data ?? []).length === 0 ? (
            <Card>
              <CardContent className="p-8 text-center text-sm text-text-secondary">
                Chưa gửi lời mời phỏng vấn nào.
              </CardContent>
            </Card>
          ) : (
            (invitationsQuery.data ?? []).map((inv) => {
              const statusMeta = getEmployerInvitationMeta({
                status: inv.status,
                contactShared: inv.contact_shared,
                startWorkDate: inv.start_work_date,
                endWorkDate: inv.end_work_date,
              });
              return (
              <Card key={inv.id}>
                <CardContent className="flex flex-col gap-3 p-4 sm:flex-row sm:items-center sm:justify-between">
                  <div className="space-y-1.5 text-xs">
                    <div className="flex flex-wrap items-center gap-2">
                      <span className="text-sm font-bold text-foreground">{inv.candidate_name}</span>
                      <Badge variant="outline" className="font-mono text-[10px]">
                        {inv.candidate_code}
                      </Badge>
                      <Badge variant={statusMeta.variant}>{statusMeta.label}</Badge>
                    </div>
                    <p className="text-text-secondary">
                      <strong>{inv.position_title}</strong> · {inv.salary_offer_text} ·{" "}
                      {inv.interview_time_text}
                      {inv.shift_info ? ` · ${formatWorkScheduleVi(inv.shift_info)}` : ""}
                    </p>
                    {inv.start_work_date ? (
                      <p className="font-semibold text-success">
                        Ngày bắt đầu làm việc:{" "}
                        {new Date(inv.start_work_date).toLocaleDateString("vi-VN")}
                        {inv.end_work_date
                          ? ` · Kết thúc: ${new Date(inv.end_work_date).toLocaleDateString("vi-VN")}`
                          : " (đã đồng bộ Kinh nghiệm vào Hồ sơ ứng viên)"}
                      </p>
                    ) : null}
                    {inv.candidate_note ? (
                      <p className="rounded-md border border-border bg-surface-muted/40 px-2.5 py-1.5 text-foreground">
                        <strong>Phản hồi của ứng viên:</strong> {inv.candidate_note}
                      </p>
                    ) : null}
                    {inv.contact_shared ? (
                      <p className="font-medium text-success">
                        Liên hệ tạm mở khóa để phối hợp phỏng vấn: SĐT{" "}
                        {inv.candidate_phone || "Chưa nhập"} · Email {inv.candidate_email}
                      </p>
                    ) : (
                      <p className="text-text-muted">{statusMeta.detail}</p>
                    )}
                  </div>
                  {inv.status === "accepted" || inv.status === "interviewed" ? (
                    <div className="flex flex-col items-end gap-2">
                      {hireTargetId === inv.id ? (
                        <div className="flex flex-wrap items-center gap-2 rounded-lg border border-success/40 bg-success/5 p-2">
                          <Label htmlFor={`hire-date-${inv.id}`} className="text-[11px] font-semibold">
                            Ngày bắt đầu làm việc:
                          </Label>
                          <Input
                            id={`hire-date-${inv.id}`}
                            type="date"
                            value={hireStartDate}
                            onChange={(e) => setHireStartDate(e.target.value)}
                            className="h-8 w-36 text-xs"
                          />
                          <Button
                            type="button"
                            size="sm"
                            disabled={!hireStartDate || outcomeMutation.isPending}
                            onClick={() =>
                              outcomeMutation.mutate({
                                id: inv.id,
                                status: "hired",
                                startWorkDate: hireStartDate,
                              })
                            }
                          >
                            Xác nhận Trúng tuyển
                          </Button>
                          <Button
                            type="button"
                            size="sm"
                            variant="ghost"
                            onClick={() => setHireTargetId(null)}
                          >
                            Hủy
                          </Button>
                        </div>
                      ) : (
                        <div className="flex flex-wrap gap-1.5">
                          <Button
                            type="button"
                            size="sm"
                            variant="outline"
                            onClick={() => {
                              setHireTargetId(inv.id);
                              setHireStartDate(new Date().toISOString().slice(0, 10));
                            }}
                          >
                            Trúng tuyển
                          </Button>
                          <Button
                            type="button"
                            size="sm"
                            variant="ghost"
                            className="text-error"
                            onClick={() => outcomeMutation.mutate({ id: inv.id, status: "rejected" })}
                          >
                            Không đạt (Ẩn PII)
                          </Button>
                        </div>
                      )}
                    </div>
                  ) : inv.status === "hired" ? (
                    <div className="flex flex-col items-end gap-2">
                      {endTargetId === inv.id ? (
                        <div className="flex flex-wrap items-center gap-2 rounded-lg border border-border bg-surface-muted/40 p-2">
                          <Label htmlFor={`end-date-${inv.id}`} className="text-[11px] font-semibold">
                            Ngày kết thúc / Hết HĐLĐ:
                          </Label>
                          <Input
                            id={`end-date-${inv.id}`}
                            type="date"
                            value={endWorkDate}
                            onChange={(e) => setEndWorkDate(e.target.value)}
                            className="h-8 w-36 text-xs"
                          />
                          <Button
                            type="button"
                            size="sm"
                            variant="outline"
                            disabled={!endWorkDate || outcomeMutation.isPending}
                            onClick={() =>
                              outcomeMutation.mutate({
                                id: inv.id,
                                status: "employment_ended",
                                endWorkDate,
                              })
                            }
                          >
                            Xác nhận kết thúc
                          </Button>
                          <Button
                            type="button"
                            size="sm"
                            variant="ghost"
                            onClick={() => setEndTargetId(null)}
                          >
                            Hủy
                          </Button>
                        </div>
                      ) : (
                        <Button
                          type="button"
                          size="sm"
                          variant="outline"
                          onClick={() => {
                            setEndTargetId(inv.id);
                            setEndWorkDate(new Date().toISOString().slice(0, 10));
                          }}
                        >
                          Kết thúc làm việc / Hết HĐLĐ
                        </Button>
                      )}
                    </div>
                  ) : null}
                </CardContent>
              </Card>
              );
            })
          )}
        </div>
        )
      ) : null}
      {/* Step 3: B2B Service Plans & Billing (Requires Step 1) */}
      {tab === "billing" && hasPerm("billing:read") ? (
        !step1Done ? (
          renderLockedGate({ requiresStep: 1, featureName: "Gói & Ví dịch vụ B2B" })
        ) : (
          <EmployerBillingPanel />
        )
      ) : null}
      {/* Step 2: Internal Team & 5-Tier Hierarchical RBAC (Requires Step 1) */}
      {tab === "team" && hasPerm("team:manage") && contextQuery.data ? (
        !step1Done ? (
          renderLockedGate({ requiresStep: 1, featureName: "Nhân sự HR & Phân quyền 5 cấp bậc" })
        ) : (
          <EmployerTeamPanel
            currentMemberId={contextQuery.data.member.id}
            currentRole={contextQuery.data.member.role}
            roleCatalog={contextQuery.data.role_catalog}
          />
        )
      ) : null}
    </div>
  );
}
