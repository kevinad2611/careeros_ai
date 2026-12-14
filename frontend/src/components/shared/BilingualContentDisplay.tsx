"use client";

import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { Check, Clock, Edit3, Loader2, X } from "lucide-react";
import { useState } from "react";
import { toast } from "sonner";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Textarea } from "@/components/ui/textarea";
import { apiRequest } from "@/lib/api-client";
import { useI18n } from "@/lib/i18n";

interface LocalizedFieldData {
  entity_type: string;
  entity_id: string;
  field_name: string;
  requested_locale: "vi" | "en";
  resolved_locale: "vi" | "en";
  value: string | null;
  source_version: number;
  translation_status: string;
  fallback_notice: string | null;
  reviewed_at: string | null;
  updated_at: string | null;
}

interface BilingualContentDisplayProps {
  entityType: string;
  entityId: string;
  fieldName: string;
  allowEditEnglish?: boolean;
  protectedTerms?: string[];
  className?: string;
}

/**
 * Renders versioned bilingual content strictly matching the active locale (CR-CP-002):
 * - locale=vi: renders Vietnamese source of truth.
 * - locale=en: renders verified EN matching source_version, or a clean English status badge
 *   ("English translation in progress") — NEVER mixes Vietnamese prose into English UI.
 */
export function BilingualContentDisplay({
  entityType,
  entityId,
  fieldName,
  allowEditEnglish = false,
  protectedTerms = [],
  className,
}: BilingualContentDisplayProps) {
  const { locale, isEn } = useI18n();
  const queryClient = useQueryClient();
  const [editing, setEditing] = useState(false);
  const [draftEn, setDraftEn] = useState("");

  const query = useQuery<LocalizedFieldData>({
    queryKey: ["i18n", "content", entityType, entityId, fieldName, locale],
    queryFn: async () => {
      const res = await apiRequest<LocalizedFieldData>(
        `/i18n/content/${encodeURIComponent(entityType)}/${encodeURIComponent(entityId)}/${encodeURIComponent(fieldName)}?locale=${locale}`,
        { method: "GET" },
      );
      return res.data;
    },
  });

  const saveEnMutation = useMutation({
    mutationFn: async (valueEn: string) => {
      const res = await apiRequest<LocalizedFieldData>(
        `/i18n/content/${encodeURIComponent(entityType)}/${encodeURIComponent(entityId)}/${encodeURIComponent(fieldName)}/en`,
        {
          method: "PUT",
          body: { value_en: valueEn, protected_terms: protectedTerms },
        },
      );
      return res.data;
    },
    onSuccess: () => {
      setEditing(false);
      queryClient.invalidateQueries({
        queryKey: ["i18n", "content", entityType, entityId, fieldName],
      });
      toast.success("English translation saved and verified.");
    },
    onError: (err) => toast.error(err instanceof Error ? err.message : "Validation failed"),
  });

  if (query.isLoading) {
    return <span className="text-xs text-text-muted">...</span>;
  }

  const data = query.data;
  if (!data) return null;

  if (editing && isEn) {
    return (
      <div className="space-y-2 rounded-lg border border-primary/30 bg-surface p-3">
        <Textarea
          value={draftEn}
          onChange={(e) => setDraftEn(e.target.value)}
          rows={3}
          placeholder="Enter verified English translation..."
        />
        <div className="flex items-center justify-end gap-2">
          <Button type="button" size="sm" variant="outline" onClick={() => setEditing(false)}>
            <X className="mr-1 h-3.5 w-3.5" />
            Cancel
          </Button>
          <Button
            type="button"
            size="sm"
            disabled={saveEnMutation.isPending || !draftEn.trim()}
            onClick={() => saveEnMutation.mutate(draftEn.trim())}
          >
            {saveEnMutation.isPending ? (
              <Loader2 className="mr-1 h-3.5 w-3.5 animate-spin" />
            ) : (
              <Check className="mr-1 h-3.5 w-3.5" />
            )}
            Save English
          </Button>
        </div>
      </div>
    );
  }

  if (isEn && (!data.value || data.translation_status !== "ready")) {
    return (
      <div className={`flex flex-wrap items-center gap-2 ${className ?? ""}`}>
        <Badge variant="warning" className="gap-1 text-xs">
          <Clock className="h-3 w-3" />
          {data.fallback_notice ?? "English translation in progress"}
        </Badge>
        {allowEditEnglish ? (
          <Button
            type="button"
            size="sm"
            variant="ghost"
            onClick={() => {
              setDraftEn("");
              setEditing(true);
            }}
          >
            <Edit3 className="mr-1 h-3.5 w-3.5" />
            Review / Edit EN
          </Button>
        ) : null}
      </div>
    );
  }

  return (
    <div className={`space-y-1 ${className ?? ""}`}>
      <p className="whitespace-pre-line text-sm text-foreground">{data.value}</p>
      {isEn && allowEditEnglish ? (
        <Button
          type="button"
          size="sm"
          variant="ghost"
          className="h-7 px-2 text-xs text-text-secondary"
          onClick={() => {
            setDraftEn(data.value ?? "");
            setEditing(true);
          }}
        >
          <Edit3 className="mr-1 h-3 w-3" />
          Edit EN (v{data.source_version})
        </Button>
      ) : null}
    </div>
  );
}
