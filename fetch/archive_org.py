"""fetch/archive_org.py — Internet Archive advancedsearch API."""
from __future__ import annotations
import logging

from config import ARCHIVE_QUERIES, MAX_PAGES_PER_SOURCE, LANGUAGES
from models import Book
from . import Client, register

log = logging.getLogger("freebookbot.fetch.archive_org")

SEARCH = "https://archive.org/advancedsearch.php"
PAGE_SIZE = 50
FREE_FILTER = "(mediatype:texts) AND (NOT access-restricted-item:true)"

FIELDS = ("identifier", "title", "creator", "description", "subject",
          "language", "year", "imagecount", "downloads")


def _flatten(val) -> str:
    if val is None:
        return ""
    if isinstance(val, list):
        return " ".join(str(v) for v in val)
    return str(val)


def _to_book(d: dict) -> Book:
    ident = d["identifier"]
    subjects = d.get("subject") or []
    if isinstance(subjects, str):
        subjects = [subjects]
    return Book(
        source="archiveorg",
        source_id=ident,
        title=_flatten(d.get("title")).strip(),
        author=_flatten(d.get("creator")) or None,
        url=f"https://archive.org/details/{ident}",
        download_url=f"https://archive.org/download/{ident}",
        formats=[],
        cover_url=f"https://archive.org/services/img/{ident}",
        description=_flatten(d.get("description"))[:2000],
        subjects=[s for s in subjects if isinstance(s, str)],
        language=(_flatten(d.get("language")) or "en").split(",")[0].strip()[:2].lower() or "en",
        pages=int(d["imagecount"]) if str(d.get("imagecount", "")).isdigit() else None,
        published_year=int(d["year"]) if str(d.get("year", "")).isdigit() else None,
    )


@register("archiveorg")
def fetch(client: Client):
    seen: set[str] = set()
    for query in ARCHIVE_QUERIES:
        q = f"{FREE_FILTER} AND ({query})"
        page = 1
        while page <= MAX_PAGES_PER_SOURCE:
            params = {
                "q": q, "fl[]": list(FIELDS), "rows": PAGE_SIZE,
                "page": page, "sort[]": "downloads desc", "output": "json",
            }
            data = client.get_json(SEARCH, params=params)
            docs = (data.get("response") or {}).get("docs") or []
            if not docs:
                break
            for doc in docs:
                ident = doc.get("identifier")
                if not ident or ident in seen:
                    continue
                lang = (_flatten(doc.get("language")) or "en").lower()
                if lang and not any(lang.startswith(l) for l in LANGUAGES):
                    continue
                seen.add(ident)
                yield _to_book(doc)
            if len(docs) < PAGE_SIZE:
                break
            page += 1
    log.info("archiveorg yielded %d unique items", len(seen))
