"use client";

import { ArrowRight, Plus, Sparkles, Wrench, X } from "lucide-react";
import Link from "next/link";
import { useState } from "react";
import { Alert } from "@/components/ui/alert";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { getProfileDict, useI18n } from "@/lib/i18n";
import type { SkillItem } from "../schemas";

interface SkillsTabProps {
  items: SkillItem[];
  onChange: (items: SkillItem[]) => void;
  industryGroupCode?: string | null;
  showPositioningHint?: boolean;
  onDismissHint?: () => void;
}

const LEVELS: SkillItem["proficiency"][] = ["beginner", "intermediate", "advanced", "expert"];

const INDUSTRY_QUICK_SKILLS: Record<string, string[]> = {
  "tech-data": [
    "Microsoft 365",
    "Azure AD / Entra ID",
    "Linux Administration",
    "Network Security",
    "SQL & Power BI",
    "Cloud Architecture (AWS/Azure)",
    "ITIL 4 / ITSM",
    "Python",
  ],
  "business-marketing-supply-chain": [
    "Financial Modeling",
    "Digital Marketing & SEO",
    "Supply Chain Optimization",
    "B2B Sales & CRM",
    "Data Analytics (Excel / BI)",
    "Project Management",
    "Vendor Negotiation",
  ],
  "engineering-manufacturing-construction": [
    "PLC / SCADA Automation",
    "OT/ICS Network Support",
    "AutoCAD / SolidWorks",
    "Lean Six Sigma",
    "ISO 9001 / Quality Control",
    "HSE & Plant Operations",
    "Project Scheduling (MS Project)",
  ],
  "healthcare-education-services": [
    "Clinical Documentation",
    "Curriculum Design",
    "Training & Coaching",
    "Hospitality Operations",
    "Legal Compliance",
    "Stakeholder Communication",
  ],
};

export function SkillsTab({
  items,
  onChange,
  industryGroupCode,
  showPositioningHint = false,
  onDismissHint,
}: SkillsTabProps) {
  const { locale } = useI18n();
  const profileDict = getProfileDict(locale);
  const t = profileDict.skills;
  const w = profileDict.wizard;

  const [skillName, setSkillName] = useState("");
  const [category, setCategory] = useState("");
  const [proficiency, setProficiency] = useState<SkillItem["proficiency"]>("intermediate");
  const [years, setYears] = useState("1");

  const existingSet = new Set(items.map((item) => item.name.trim().toLowerCase()));
  const baseSuggestions =
    INDUSTRY_QUICK_SKILLS[industryGroupCode ?? "tech-data"] ??
    INDUSTRY_QUICK_SKILLS["tech-data"] ??
    [];
  const suggestions = baseSuggestions.filter((s) => !existingSet.has(s.toLowerCase()));

  function addSkillByName(rawName: string, cat?: string | null) {
    const cleaned = rawName.trim();
    if (!cleaned || existingSet.has(cleaned.toLowerCase())) return;
    onChange([
      ...items,
      {
        name: cleaned,
        proficiency,
        years_of_experience: Math.max(0, Number(years) || 0),
        category: cat?.trim() || null,
      },
    ]);
  }

  function handleAddSkill() {
    addSkillByName(skillName, category);
    setSkillName("");
    setCategory("");
  }

  function handleRemoveSkill(targetName: string) {
    onChange(items.filter((item) => item.name !== targetName));
  }

  return (
    <div className="space-y-5">
      {showPositioningHint ? (
        <Alert variant="warning">
          <div className="flex flex-wrap items-center justify-between gap-2">
            <span>{w.positioningChangedBanner}</span>
            {onDismissHint ? (
              <button
                type="button"
                onClick={onDismissHint}
                className="text-xs font-semibold underline"
              >
                OK
              </button>
            ) : null}
          </div>
        </Alert>
      ) : null}

      <div className="grid gap-3 rounded-xl border border-border bg-surface-muted/50 p-4 md:grid-cols-12">
        <div className="space-y-1.5 md:col-span-6">
          <Label htmlFor="skill-name-input">{t.name}</Label>
          <Input
            id="skill-name-input"
            value={skillName}
            onChange={(e) => setSkillName(e.target.value)}
            onKeyDown={(e) => {
              if (e.key === "Enter") {
                e.preventDefault();
                handleAddSkill();
              }
            }}
            placeholder={t.namePlaceholder}
          />
        </div>
        <div className="space-y-1.5 md:col-span-6">
          <Label htmlFor="skill-category-input">{t.category}</Label>
          <Input
            id="skill-category-input"
            value={category}
            onChange={(e) => setCategory(e.target.value)}
            placeholder={t.categoryPlaceholder}
          />
        </div>
        <div className="space-y-1.5 md:col-span-5">
          <Label htmlFor="skill-level-select">{t.proficiency}</Label>
          <select
            id="skill-level-select"
            value={proficiency}
            onChange={(e) => setProficiency(e.target.value as SkillItem["proficiency"])}
            className="flex h-10 w-full rounded-md border border-border bg-surface px-3 py-2 text-sm text-foreground"
          >
            {LEVELS.map((lvl) => (
              <option key={lvl} value={lvl}>
                {t.levels[lvl]}
              </option>
            ))}
          </select>
        </div>
        <div className="space-y-1.5 md:col-span-3">
          <Label htmlFor="skill-years-input">{t.years}</Label>
          <Input
            id="skill-years-input"
            type="number"
            min={0}
            max={50}
            step={0.5}
            value={years}
            onChange={(e) => setYears(e.target.value)}
          />
        </div>
        <div className="flex items-end md:col-span-4">
          <Button type="button" onClick={handleAddSkill} className="w-full">
            <Plus className="mr-1 h-4 w-4" />
            {t.addBtn}
          </Button>
        </div>
      </div>

      {suggestions.length > 0 ? (
        <div className="space-y-2 rounded-xl border border-primary/20 bg-primary-soft/30 p-3.5">
          <div className="flex flex-wrap items-center justify-between gap-2">
            <p className="flex items-center gap-1.5 text-xs font-semibold text-foreground">
              <Sparkles className="h-3.5 w-3.5 text-primary" />
              {w.quickSkillsTitle}
            </p>
            <Link
              href="/resume"
              className="inline-flex items-center gap-1 text-xs font-medium text-primary hover:underline"
            >
              {w.extractFromCvLink}
              <ArrowRight className="h-3 w-3" />
            </Link>
          </div>
          <div className="flex flex-wrap gap-1.5">
            {suggestions.map((sug) => (
              <button
                key={sug}
                type="button"
                onClick={() => addSkillByName(sug, null)}
                className="inline-flex items-center gap-1 rounded-full border border-primary/30 bg-surface px-2.5 py-1 text-xs font-medium text-foreground transition-colors hover:border-primary hover:bg-primary-soft hover:text-primary"
              >
                <Plus className="h-3 w-3 text-primary" />
                {sug}
              </button>
            ))}
          </div>
        </div>
      ) : null}

      {items.length === 0 ? (
        <div className="flex flex-col items-center justify-center rounded-xl border border-dashed border-border p-8 text-center">
          <Wrench className="h-9 w-9 text-text-muted" />
          <h3 className="mt-3 text-base font-semibold">{t.title}</h3>
          <p className="mt-1 text-sm text-text-secondary">{t.empty}</p>
        </div>
      ) : (
        <div className="flex flex-wrap gap-2.5">
          {items.map((skill) => (
            <Badge key={skill.name} variant="default" className="gap-2 px-3 py-1.5 text-sm">
              <span className="font-semibold">{skill.name}</span>
              <span className="font-mono text-xs opacity-80">
                {t.levels[skill.proficiency]} · {skill.years_of_experience}y
                {skill.category ? ` · ${skill.category}` : ""}
              </span>
              <button
                type="button"
                onClick={() => handleRemoveSkill(skill.name)}
                className="rounded-full p-0.5 hover:bg-primary/20"
                aria-label={`${t.remove} ${skill.name}`}
              >
                <X className="h-3.5 w-3.5" />
              </button>
            </Badge>
          ))}
        </div>
      )}
    </div>
  );
}
