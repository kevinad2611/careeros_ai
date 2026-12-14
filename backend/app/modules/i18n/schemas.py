import uuid
from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field

LocaleCode = Literal["vi", "en"]


class LocalePreferencesRequest(BaseModel):
    preferred_locale: LocaleCode
    bilingual_auto_translate_consent: bool | None = None


class LocalePreferencesResponse(BaseModel):
    preferred_locale: LocaleCode
    bilingual_auto_translate_consent: bool


class SaveSourceContentRequest(BaseModel):
    entity_type: str = Field(min_length=2, max_length=48)
    entity_id: uuid.UUID
    field_name: str = Field(min_length=2, max_length=64)
    value_vi: str = Field(min_length=1, max_length=12000)
    is_sensitive: bool = False
    protected_terms: list[str] = Field(default_factory=list)


class UpdateTranslationReviewRequest(BaseModel):
    value_en: str = Field(min_length=1, max_length=12000)
    protected_terms: list[str] = Field(default_factory=list)


class LocalizedFieldResponse(BaseModel):
    entity_type: str
    entity_id: uuid.UUID
    field_name: str
    requested_locale: LocaleCode
    resolved_locale: LocaleCode
    value: str | None
    source_version: int
    translation_status: str
    fallback_notice: str | None = None
    reviewed_at: datetime | None = None
    updated_at: datetime | None = None


class TranslationJobResponse(BaseModel):
    id: uuid.UUID
    entity_type: str
    entity_id: uuid.UUID
    field_name: str
    source_locale: str
    target_locale: str
    source_version: int
    status: str
    attempts: int
    max_attempts: int
    error_code: str | None = None
    error_message: str | None = None
    is_sensitive: bool
    completed_at: datetime | None = None
    created_at: datetime


class SaveSourceContentResponse(BaseModel):
    source_content: LocalizedFieldResponse
    translation_job: TranslationJobResponse | None = None
