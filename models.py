"""models.py — the common record every fetcher returns."""
from __future__ import annotations
from dataclasses import dataclass, field, asdict
from typing import Optional
import re
import unicodedata


@dataclass
class Book:
    source: str
    source_id: str
    title: str
    author: Optional[str] = None
    url: str = ""
    download_url: Optional[str] = None
    formats: list[str] = field(default_factory=list)
    cover_url: Optional[str] = None

    description: str = ""
    subjects: list[str] = field(default_factory=list)
    language: str = "en"
    pages: Optional[int] = None
    published_year: Optional[int] = None

    score: int = 0
    tier: str = "drop"
    tags: list[str] = field(default_factory=list)
    matched_keywords: list[str] = field(default_factory=list)

    first_seen: str = ""
    last_seen: str = ""

    @property
    def uid(self) -> str:
        return f"{self.source}:{self.source_id}"

    def to_export(self) -> dict:
        d = asdict(self)
        d["uid"] = self.uid
        return d


def slugify(title: str, author: str | None, maxlen: int = 80) -> str:
    base = f"{title} {author or ''}".strip()
    base = unicodedata.normalize("NFKD", base).encode("ascii", "ignore").decode()
    base = re.sub(r"[^a-zA-Z0-9]+", "-", base).strip("-").lower()
    return base[:maxlen].rstrip("-") or "book"


def norm_title(title: str) -> str:
    t = unicodedata.normalize("NFKD", title).encode("ascii", "ignore").decode()
    t = t.lower()
    t = re.sub(r"[^a-z0-9 ]+", " ", t)
    t = re.sub(r"\b(a|an|the|of|to|for|and|in|on|with|or)\b", " ", t)
    return re.sub(r"\s+", " ", t).strip()
