import re
from dataclasses import dataclass

_UUID_RE = re.compile(
    r"\b[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}\b"
)
_EMAIL_RE = re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")
_URL_RE = re.compile(r"https?://[^\s<>'\"()]+")
_TXN_CODE_RE = re.compile(r"\b(?:ORD-\d{8}-[A-Z0-9]+|COS[A-Z0-9]{6,}|VCB-[A-Z0-9-]+)\b")
_CERT_OR_TAXONOMY_CODE_RE = re.compile(r"\b[A-Z]{2,6}-\d{2,5}\b")
_AMOUNT_RE = re.compile(r"\b\d{1,3}(?:[.,]\d{3})+\b|\b\d+(?:[.,]\d+)?%")
_VI_DIACRITICS_RE = re.compile(
    r"[ăâđêôơưĂÂĐÊÔƠƯàáảãạằắẳẵặầấẩẫậèéẻẽẹềếểễệìíỉĩịòóỏõọồốổỗộờớởỡợùúủũụừứửữựỳýỷỹỵ"
    r"ÀÁẢÃẠẰẮẲẴẶẦẤẨẪẬÈÉẺẼẸỀẾỂỄỆÌÍỈĨỊÒÓỎÕỌỒỐỔỖỘỜỚỞỠỢÙÚỦŨỤỪỨỬỮỰỲÝỶỸỴ]"
)


@dataclass(frozen=True)
class TranslationValidationResult:
    valid: bool
    missing_tokens: list[str]
    error_code: str | None = None
    error_message: str | None = None


def _normalize_number_token(token: str) -> str:
    return token.replace(".", "").replace(",", "")


class TranslationValidator:
    """Validates vi -> en translations under CR-CP-002 (e) & (f)."""

    @staticmethod
    def extract_protected_tokens(source_vi: str) -> list[str]:
        tokens: list[str] = []
        for pattern in (
            _UUID_RE,
            _EMAIL_RE,
            _URL_RE,
            _TXN_CODE_RE,
            _CERT_OR_TAXONOMY_CODE_RE,
        ):
            for match in pattern.findall(source_vi):
                if match not in tokens:
                    tokens.append(match)
        return tokens

    @staticmethod
    def contains_vietnamese_diacritics(
        text: str,
        *,
        allowed_proper_nouns: list[str] | None = None,
    ) -> bool:
        cleaned = text
        for noun in allowed_proper_nouns or []:
            if noun:
                cleaned = cleaned.replace(noun, "")
        return bool(_VI_DIACRITICS_RE.search(cleaned))

    @classmethod
    def validate(
        cls,
        *,
        source_vi: str,
        translated_en: str,
        protected_terms: list[str] | None = None,
    ) -> TranslationValidationResult:
        if not translated_en or not translated_en.strip():
            return TranslationValidationResult(
                valid=False,
                missing_tokens=[],
                error_code="EMPTY_TRANSLATION",
                error_message="Translated English content is empty.",
            )

        missing: list[str] = []
        for token in cls.extract_protected_tokens(source_vi):
            if token not in translated_en:
                missing.append(token)

        # Preserve currency/amount & percentage figures (allowing '.' <-> ',' formatting)
        target_digits = {_normalize_number_token(m) for m in _AMOUNT_RE.findall(translated_en)}
        for amt in _AMOUNT_RE.findall(source_vi):
            norm = _normalize_number_token(amt)
            if norm not in target_digits and amt not in translated_en:
                missing.append(amt)

        for term in protected_terms or []:
            t = term.strip()
            if t and t in source_vi and t not in translated_en:
                missing.append(t)

        if missing:
            return TranslationValidationResult(
                valid=False,
                missing_tokens=missing,
                error_code="PROTECTED_TOKEN_MISMATCH",
                error_message=f"Protected tokens altered or missing: {', '.join(missing)}",
            )

        if cls.contains_vietnamese_diacritics(
            translated_en,
            allowed_proper_nouns=protected_terms,
        ):
            return TranslationValidationResult(
                valid=False,
                missing_tokens=[],
                error_code="VIETNAMESE_LEAKAGE_DETECTED",
                error_message="English translation still contains untranslated Vietnamese text.",
            )

        return TranslationValidationResult(valid=True, missing_tokens=[])
