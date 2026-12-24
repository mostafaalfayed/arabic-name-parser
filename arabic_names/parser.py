"""تحليل الاسم العربي: لقب، اسم أول (ممكن يكون مركبًا)، اسم الأب، اسم العائلة."""

from __future__ import annotations

import re
import unicodedata
from dataclasses import dataclass, field

from .data import (COMPOUND_SECONDS, COMPOUND_STARTERS, CONNECTORS, HONORIFICS,
                   TRAILING_NOISE)

DIACRITICS = re.compile(r"[\u0610-\u061a\u064b-\u065f\u0670\u06d6-\u06ed]")
INVISIBLE = re.compile(r"[\u200b-\u200f\u202a-\u202e\u2066-\u2069\ufeff]")
ALEF = {"أ": "ا", "إ": "ا", "آ": "ا", "ٱ": "ا", "ٲ": "ا", "ٳ": "ا"}


def clean_text(text: str) -> str:
    """إزالة التشكيل والكشيدة والعلامات غير المرئية، وتوحيد المسافات."""
    if text is None:
        return ""
    value = unicodedata.normalize("NFC", str(text))
    value = INVISIBLE.sub("", value)
    value = value.replace("\u0640", "")
    value = DIACRITICS.sub("", value)
    value = re.sub(r"[ \t\u00a0]+", " ", value)
    return value.strip(" ،,.-")


def normalize(text: str) -> str:
    """توحيد الاسم للبحث والمقارنة: همزات، ياء، تاء مربوطة، مسافات."""
    value = clean_text(text)
    for form, plain in ALEF.items():
        value = value.replace(form, plain)
    value = value.replace("ى", "ي").replace("ئ", "ي").replace("ؤ", "و").replace("ة", "ه")
    value = re.sub(r"\s+", " ", value)
    return value.strip()


@dataclass
class NameParts:
    """نتيجة تحليل الاسم."""

    raw: str
    honorific: str | None = None
    first: str | None = None
    father: str | None = None
    family: str | None = None
    extra: list = field(default_factory=list)      # أسماء زيادة في النص
    compound: bool = False
    tokens: list = field(default_factory=list)

    @property
    def full(self) -> str:
        """الاسم كامل بدون اللقب."""
        parts = [self.first, self.father, self.family] + list(self.extra)
        return " ".join(part for part in parts if part)

    @property
    def key(self) -> str:
        """مفتاح موحّد للمقارنة ومنع التكرار."""
        return normalize(self.full).replace(" ", "")

    @property
    def sort_key(self) -> str:
        """مفتاح ترتيب أبجدي يتجاهل «ال» التعريف في اسم العائلة."""
        family = normalize(self.family or "")
        if family.startswith("ال") and len(family) > 3:
            family = family[2:]
        return f"{family}|{normalize(self.first or '')}"

    def as_dict(self) -> dict:
        return {
            "raw": self.raw,
            "honorific": self.honorific,
            "first": self.first,
            "father": self.father,
            "family": self.family,
            "extra": self.extra,
            "compound": self.compound,
            "full": self.full,
            "key": self.key,
        }


def parse_name(text: str) -> NameParts:
    """تحليل اسم عربي كامل.

    >>> parse_name("د. عبد الرحمن محمد علي").first
    'عبد الرحمن'
    """
    raw = "" if text is None else str(text)
    cleaned = clean_text(raw)
    result = NameParts(raw=raw)
    if not cleaned:
        return result

    # 1) اللقب في الأول
    tokens = cleaned.split()
    while tokens:
        candidate = tokens[0].strip("،,.")
        if candidate in HONORIFICS or tokens[0] in HONORIFICS:
            result.honorific = HONORIFICS.get(tokens[0], HONORIFICS.get(candidate, candidate))
            tokens = tokens[1:]
        else:
            break

    # 2) حروف الوصل والكلمات الزائدة
    tokens = [token for token in tokens if token not in CONNECTORS and token not in TRAILING_NOISE]
    result.tokens = tokens
    if not tokens:
        return result

    # 3) اسم مركب في البداية؟
    index = 1
    first = tokens[0]
    if len(tokens) > 1:
        head = normalize(tokens[0])
        second = normalize(tokens[1])
        if (head in {normalize(word) for word in COMPOUND_STARTERS}
                and second in {normalize(word) for word in COMPOUND_SECONDS}):
            first = f"{tokens[0]} {tokens[1]}"
            index = 2
            result.compound = True

    result.first = first
    rest = tokens[index:]

    # 4) اسم مركب من نوع «محمد أحمد» حيث الأخير هو العائلة
    if len(rest) == 0:
        return result
    if len(rest) == 1:
        result.family = rest[0]
        return result
    if len(rest) == 2:
        result.father, result.family = rest[0], rest[1]
        return result

    result.father = rest[0]
    result.family = rest[-1]
    result.extra = rest[1:-1]
    return result


def format_name(parts: NameParts, style: str = "full") -> str:
    """تنسيق الاسم: full / short (أول + عائلة) / family_first."""
    if style == "short":
        return " ".join(part for part in (parts.first, parts.family) if part)
    if style == "family_first":
        if not parts.family:
            return parts.full
        return f"{parts.family}، {parts.first or ''}".strip(" ،")
    return parts.full


def unique_names(names) -> list:
    """إزالة التكرار مع تجاهل الهمزات و«ال»، والاحتفاظ بأول شكل مكتوب."""
    seen = {}
    for name in names:
        parts = parse_name(name)
        seen.setdefault(parts.key, name)
    return list(seen.values())
