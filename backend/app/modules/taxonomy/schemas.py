import uuid
from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field

LegacyUserClass = Literal["it_support", "ot_engineer", "data_analyst", "engineer", "it_manager"]


class TaxonomyNodeCreateRequest(BaseModel):
    code: str = Field(min_length=2, max_length=64, pattern=r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
    level: Literal[1, 2, 3]
    parent_code: str | None = Field(default=None, max_length=64)
    name_vi: str = Field(min_length=2, max_length=200)
    name_en: str = Field(min_length=2, max_length=200)
    description_vi: str | None = Field(default=None, max_length=1000)
    description_en: str | None = Field(default=None, max_length=1000)
    legacy_user_class: LegacyUserClass = "engineer"
    sort_order: int = Field(default=0, ge=0, le=9999)
    is_active: bool = True


class TaxonomyNodeUpdateRequest(BaseModel):
    name_vi: str | None = Field(default=None, min_length=2, max_length=200)
    name_en: str | None = Field(default=None, min_length=2, max_length=200)
    description_vi: str | None = Field(default=None, max_length=1000)
    description_en: str | None = Field(default=None, max_length=1000)
    legacy_user_class: LegacyUserClass | None = None
    sort_order: int | None = Field(default=None, ge=0, le=9999)
    is_active: bool | None = None
    reason: str | None = Field(default=None, max_length=500)


class TaxonomyAliasCreateRequest(BaseModel):
    old_code: str = Field(min_length=2, max_length=64, pattern=r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
    canonical_code: str = Field(min_length=2, max_length=64)
    alias_vi: str | None = Field(default=None, max_length=200)
    alias_en: str | None = Field(default=None, max_length=200)
    reason: str | None = Field(default=None, max_length=500)


class TaxonomyAliasItem(BaseModel):
    id: uuid.UUID
    old_code: str
    canonical_code: str
    alias_vi: str | None = None
    alias_en: str | None = None
    reason: str | None = None
    effective_at: datetime
    created_at: datetime


class TaxonomyNodeAdminItem(BaseModel):
    id: uuid.UUID
    code: str
    level: int
    parent_code: str | None = None
    name_vi: str
    name_en: str
    description_vi: str | None = None
    description_en: str | None = None
    legacy_user_class: str
    sort_order: int
    is_active: bool
    version: int
    effective_at: datetime
    updated_at: datetime
    profile_usage_count: int = 0
    aliases: list[TaxonomyAliasItem] = Field(default_factory=list)


class TaxonomyAdminSummaryResponse(BaseModel):
    total_groups: int
    total_sectors: int
    total_specializations: int
    active_nodes: int
    inactive_nodes: int
    total_aliases: int
    nodes: list[TaxonomyNodeAdminItem]
