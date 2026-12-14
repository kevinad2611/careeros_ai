"use client";

import { useQuery } from "@tanstack/react-query";
import { apiRequest } from "@/lib/api-client";
import { CAREER_TAXONOMY_TREE, type TaxonomyGroup } from "../taxonomy";

export interface DynamicTaxonomySpecialization {
  code: string;
  name_vi: string;
  name_en: string;
  description_vi?: string | null;
  description_en?: string | null;
  legacy_user_class?: string;
  aliases?: string[];
}

export interface DynamicTaxonomySector {
  code: string;
  name_vi: string;
  name_en: string;
  description_vi?: string | null;
  description_en?: string | null;
  legacy_user_class?: string;
  aliases?: string[];
  specializations: DynamicTaxonomySpecialization[];
}

export interface DynamicTaxonomyGroup {
  code: string;
  name_vi: string;
  name_en: string;
  description_vi?: string | null;
  description_en?: string | null;
  legacy_user_class?: string;
  aliases?: string[];
  sectors: DynamicTaxonomySector[];
}

interface TaxonomyTreePayload {
  groups: DynamicTaxonomyGroup[];
}

function toDynamicFallback(tree: readonly TaxonomyGroup[]): DynamicTaxonomyGroup[] {
  return tree.map((g) => ({
    code: g.code,
    name_vi: g.name_vi,
    name_en: g.name_en,
    sectors: g.sectors.map((s) => ({
      code: s.code,
      name_vi: s.name_vi,
      name_en: s.name_en,
      specializations: s.specializations.map((sp) => ({
        code: sp.code,
        name_vi: sp.name_vi,
        name_en: sp.name_en,
      })),
    })),
  }));
}

const FALLBACK_GROUPS = toDynamicFallback(CAREER_TAXONOMY_TREE);

export function useCareerTaxonomyQuery() {
  return useQuery<DynamicTaxonomyGroup[]>({
    queryKey: ["users", "career-taxonomy"],
    queryFn: async () => {
      const res = await apiRequest<TaxonomyTreePayload>("/users/career-taxonomy", {
        method: "GET",
        skipAuthRefresh: true,
      });
      return res.data?.groups?.length ? res.data.groups : FALLBACK_GROUPS;
    },
    placeholderData: FALLBACK_GROUPS,
    staleTime: 10 * 60 * 1000,
    retry: 1,
  });
}
