"use client";

import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { Loader2, Shield, UserPlus, Users } from "lucide-react";
import { useState, type FormEvent } from "react";
import { toast } from "sonner";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Skeleton } from "@/components/ui/skeleton";
import { apiRequest } from "@/lib/api-client";

interface TeamMemberItem {
  id: string;
  user_id: string;
  email: string;
  full_name: string;
  role: "owner" | "hr_admin" | "recruiter" | "hiring_manager" | "interviewer";
  department: string | null;
  is_active: boolean;
  created_at: string;
}

interface RoleCatalogItem {
  code: string;
  label_vi: string;
  desc_vi: string;
}

interface EmployerTeamPanelProps {
  currentMemberId: string;
  currentRole: string;
  roleCatalog: RoleCatalogItem[];
}

export function EmployerTeamPanel({
  currentMemberId,
  currentRole,
  roleCatalog,
}: EmployerTeamPanelProps) {
  const queryClient = useQueryClient();
  const [fullName, setFullName] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [role, setRole] = useState<string>("recruiter");
  const [department, setDepartment] = useState("");

  const teamQuery = useQuery({
    queryKey: ["employer", "team", "members"],
    queryFn: async () => {
      const res = await apiRequest<{ members: TeamMemberItem[] }>("/employer/team/members");
      return res.data.members;
    },
  });

  const createMutation = useMutation({
    mutationFn: async () => {
      const res = await apiRequest<TeamMemberItem>("/employer/team/members", {
        method: "POST",
        body: {
          email: email.trim(),
          full_name: fullName.trim(),
          password,
          role,
          department: department.trim() || null,
        },
      });
      return res.data;
    },
    onSuccess: (created) => {
      queryClient.invalidateQueries({ queryKey: ["employer", "team", "members"] });
      toast.success(`Đã tạo tài khoản nhân sự ${created.full_name} (${created.role}).`);
      setFullName("");
      setEmail("");
      setPassword("");
      setDepartment("");
    },
    onError: (err: Error) => toast.error(err.message),
  });

  const updateMutation = useMutation({
    mutationFn: async (args: { id: string; role?: string; is_active?: boolean }) => {
      const res = await apiRequest(`/employer/team/members/${args.id}`, {
        method: "PATCH",
        body: {
          ...(args.role !== undefined ? { role: args.role } : {}),
          ...(args.is_active !== undefined ? { is_active: args.is_active } : {}),
        },
      });
      return res.data;
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["employer", "team", "members"] });
      toast.success("Đã cập nhật phân quyền nhân sự.");
    },
    onError: (err: Error) => toast.error(err.message),
  });

  function handleCreate(e: FormEvent<HTMLFormElement>) {
    e.preventDefault();
    if (!fullName.trim() || !email.trim() || password.length < 8) {
      toast.error("Vui lòng nhập họ tên, email hợp lệ và mật khẩu tối thiểu 8 ký tự.");
      return;
    }
    createMutation.mutate();
  }

  const assignableRoles = roleCatalog.filter(
    (r) => currentRole === "owner" || r.code !== "owner",
  );

  return (
    <div className="space-y-6">
      {/* 5-Tier Hierarchical RBAC Matrix */}
      <Card>
        <CardHeader className="pb-3">
          <CardTitle className="flex items-center gap-2 text-base">
            <Shield className="h-4 w-4 text-primary" />
            Ma trận Phân quyền Nội bộ Doanh nghiệp (5 Cấp bậc)
          </CardTitle>
        </CardHeader>
        <CardContent>
          <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-3">
            {roleCatalog.map((item) => (
              <div
                key={item.code}
                className="rounded-lg border border-border bg-surface-muted/30 p-3"
              >
                <div className="flex items-center justify-between gap-2">
                  <span className="text-xs font-bold text-foreground">{item.label_vi}</span>
                  <Badge variant="outline" className="font-mono text-[10px]">
                    {item.code}
                  </Badge>
                </div>
                <p className="mt-1.5 text-xs leading-relaxed text-text-secondary">
                  {item.desc_vi}
                </p>
              </div>
            ))}
          </div>
        </CardContent>
      </Card>

      {/* Create Internal HR / Manager / Interviewer Account */}
      <Card className="border-primary/25">
        <CardHeader className="pb-3">
          <CardTitle className="flex items-center gap-2 text-base">
            <UserPlus className="h-4 w-4 text-primary" />
            Cấp Tài khoản Nhân sự Nội bộ
          </CardTitle>
          <p className="text-xs text-text-secondary">
            Tài khoản mới được gắn cố định vào doanh nghiệp của bạn, không thể truy cập dữ liệu
            doanh nghiệp khác.
          </p>
        </CardHeader>
        <CardContent>
          <form onSubmit={handleCreate} className="grid gap-3 sm:grid-cols-2 lg:grid-cols-3">
            <div className="space-y-1">
              <Label htmlFor="tm-name">Họ và tên nhân sự *</Label>
              <Input
                id="tm-name"
                value={fullName}
                onChange={(e) => setFullName(e.target.value)}
                placeholder="VD: Lê Thị Lan"
                required
              />
            </div>
            <div className="space-y-1">
              <Label htmlFor="tm-email">Email đăng nhập *</Label>
              <Input
                id="tm-email"
                type="email"
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                placeholder="lan.hr@congty.vn"
                required
              />
            </div>
            <div className="space-y-1">
              <Label htmlFor="tm-pass">Mật khẩu khởi tạo (&ge; 8 ký tự) *</Label>
              <Input
                id="tm-pass"
                type="password"
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                placeholder="••••••••"
                minLength={8}
                required
              />
            </div>
            <div className="space-y-1">
              <Label htmlFor="tm-role">Vai trò phân quyền *</Label>
              <select
                id="tm-role"
                value={role}
                onChange={(e) => setRole(e.target.value)}
                className="h-10 w-full rounded-md border border-border bg-surface px-3 text-sm"
              >
                {assignableRoles.map((r) => (
                  <option key={r.code} value={r.code}>
                    {r.label_vi}
                  </option>
                ))}
              </select>
            </div>
            <div className="space-y-1">
              <Label htmlFor="tm-dept">Phòng ban / Xưởng (tùy chọn)</Label>
              <Input
                id="tm-dept"
                value={department}
                onChange={(e) => setDepartment(e.target.value)}
                placeholder="VD: Phòng Nhân sự / Xưởng B"
              />
            </div>
            <div className="flex items-end">
              <Button type="submit" className="w-full" disabled={createMutation.isPending}>
                {createMutation.isPending ? (
                  <Loader2 className="mr-2 h-4 w-4 animate-spin" />
                ) : (
                  <UserPlus className="mr-2 h-4 w-4" />
                )}
                Tạo tài khoản nhân sự
              </Button>
            </div>
          </form>
        </CardContent>
      </Card>

      {/* Member Directory */}
      <Card>
        <CardHeader className="pb-3">
          <CardTitle className="flex items-center gap-2 text-base">
            <Users className="h-4 w-4 text-primary" />
            Danh sách Nhân sự trong Doanh nghiệp ({teamQuery.data?.length ?? 0})
          </CardTitle>
        </CardHeader>
        <CardContent>
          {teamQuery.isLoading ? (
            <Skeleton className="h-32 w-full" />
          ) : !teamQuery.data?.length ? (
            <p className="text-sm text-text-secondary">Chưa có nhân sự nào.</p>
          ) : (
            <div className="space-y-2.5">
              {teamQuery.data.map((m) => {
                const isSelf = m.id === currentMemberId;
                const lockedByOwnerGuard = m.role === "owner" && currentRole !== "owner";
                const canModify = !isSelf && !lockedByOwnerGuard;

                return (
                  <div
                    key={m.id}
                    className="flex flex-col justify-between gap-3 rounded-lg border border-border p-3 sm:flex-row sm:items-center"
                  >
                    <div className="min-w-0 space-y-0.5">
                      <div className="flex flex-wrap items-center gap-2">
                        <span className="text-sm font-semibold text-foreground">
                          {m.full_name}
                        </span>
                        {isSelf ? (
                          <Badge variant="ai" className="text-[10px]">
                            Bạn
                          </Badge>
                        ) : null}
                        <Badge
                          variant={m.is_active ? "success" : "error"}
                          className="text-[10px]"
                        >
                          {m.is_active ? "Đang hoạt động" : "Đã khóa"}
                        </Badge>
                      </div>
                      <p className="truncate text-xs text-text-secondary">
                        {m.email}
                        {m.department ? ` · ${m.department}` : ""}
                      </p>
                    </div>

                    <div className="flex flex-wrap items-center gap-2">
                      <select
                        aria-label={`Vai trò của ${m.full_name}`}
                        value={m.role}
                        disabled={!canModify || updateMutation.isPending}
                        onChange={(e) =>
                          updateMutation.mutate({ id: m.id, role: e.target.value })
                        }
                        className="h-8 rounded-md border border-border bg-surface px-2 text-xs disabled:opacity-60"
                      >
                        {roleCatalog.map((r) => (
                          <option
                            key={r.code}
                            value={r.code}
                            disabled={r.code === "owner" && currentRole !== "owner"}
                          >
                            {r.label_vi}
                          </option>
                        ))}
                      </select>

                      {canModify ? (
                        <Button
                          type="button"
                          size="sm"
                          variant="outline"
                          disabled={updateMutation.isPending}
                          onClick={() =>
                            updateMutation.mutate({ id: m.id, is_active: !m.is_active })
                          }
                        >
                          {m.is_active ? "Khóa tài khoản" : "Mở khóa"}
                        </Button>
                      ) : null}
                    </div>
                  </div>
                );
              })}
            </div>
          )}
        </CardContent>
      </Card>
    </div>
  );
}
