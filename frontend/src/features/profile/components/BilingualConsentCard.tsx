"use client";

import { Languages, Loader2, ShieldCheck } from "lucide-react";
import { useState } from "react";
import { toast } from "sonner";
import { Badge } from "@/components/ui/badge";
import { Card, CardContent } from "@/components/ui/card";
import { useI18n } from "@/lib/i18n";

export function BilingualConsentCard() {
  const { isVi, bilingualConsent, setBilingualConsent } = useI18n();
  const [saving, setSaving] = useState(false);

  async function handleToggle(next: boolean) {
    setSaving(true);
    try {
      await setBilingualConsent(next);
      toast.success(
        isVi
          ? next
            ? "Đã bật dịch tự động VI → EN cho nội dung nhạy cảm và ghi nhật ký đồng thuận."
            : "Đã tắt dịch tự động VI → EN cho nội dung nhạy cảm."
          : next
            ? "Enabled VI → EN auto-translation for sensitive content and logged consent."
            : "Disabled VI → EN auto-translation for sensitive content.",
      );
    } finally {
      setSaving(false);
    }
  }

  return (
    <Card className="border-primary/20 bg-surface">
      <CardContent className="flex flex-wrap items-center justify-between gap-3 p-4">
        <div className="flex min-w-0 items-start gap-3">
          <div className="mt-0.5 flex h-9 w-9 shrink-0 items-center justify-center rounded-lg bg-primary-soft text-primary">
            <Languages className="h-4 w-4" />
          </div>
          <div className="space-y-1">
            <div className="flex flex-wrap items-center gap-2">
              <p className="text-sm font-semibold text-foreground">
                {isVi
                  ? "Đồng thuận dịch tự động VI → EN (Dữ liệu nhạy cảm)"
                  : "VI → EN Auto-Translation Consent (Sensitive Data)"}
              </p>
              <Badge variant={bilingualConsent ? "success" : "outline"} className="text-[11px]">
                {bilingualConsent
                  ? isVi
                    ? "Đang bật"
                    : "Enabled"
                  : isVi
                    ? "Đang tắt"
                    : "Disabled"}
              </Badge>
            </div>
            <p className="text-xs text-text-secondary">
              {isVi
                ? "Tiếng Việt luôn là bản gốc an toàn. Chỉ khi bạn bật tùy chọn này, hệ thống mới gửi nội dung nhạy cảm (CV, mức lương, câu trả lời phỏng vấn) qua AI Gateway để tạo bản dịch tiếng Anh bất đồng bộ (luôn bảo toàn mã, số tiền, URL và tên riêng). Mọi thay đổi đều được lưu nhật ký."
                : "Vietnamese remains your immutable source of truth. Only when enabled will sensitive content (CV, salary, interview answers) be sent via AI Gateway for async English translation (strictly preserving IDs, amounts, URLs, and proper nouns). All consent changes are audited."}
            </p>
          </div>
        </div>

        <label className="inline-flex cursor-pointer items-center gap-2 rounded-lg border border-border px-3 py-2 text-xs font-medium text-foreground">
          {saving ? (
            <Loader2 className="h-4 w-4 animate-spin text-primary" />
          ) : (
            <ShieldCheck className="h-4 w-4 text-primary" />
          )}
          <input
            type="checkbox"
            checked={bilingualConsent}
            disabled={saving}
            onChange={(e) => void handleToggle(e.target.checked)}
            aria-label={
              isVi
                ? "Cho phép dịch tự động VI sang EN cho dữ liệu nhạy cảm"
                : "Allow VI to EN auto-translation for sensitive data"
            }
          />
          <span>{isVi ? "Cho phép dịch tự động" : "Allow auto-translate"}</span>
        </label>
      </CardContent>
    </Card>
  );
}
