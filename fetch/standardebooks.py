"""fetch/standardebooks.py — Standard Ebooks catalog."""
from __future__ import annotations
import logging

from models import Book
from . import Client, register

log = logging.getLogger("freebookbot.fetch.standardebooks")

CATALOG_URL = (
    "https://raw.githubusercontent.com/standardebooks/"
    "standardebooks.org/main/www/catalog.json"
)


def _to_book(d: dict) -> Book:
    slug = d.get("url") or d.get("slug") or ""
    url = f"https://standardebooks.org/ebooks/{slug}" if slug else ""
    authors = d.get("author") or []
    if isinstance(authors, str):
        authors = [authors]
    return Book(
        source="standardebooks",
        source_id=slug or str(d.get("id", "")),
        title=(d.get("title") or "").strip(),
        author=", ".join(authors) or None,
        url=url,
        download_url=None,
        formats=["epub", "html"],
        cover_url=d.get("cover"),
        description=(d.get("description") or "")[:2000],
        subjects=list(d.get("subject") or []),
        language="en",
        pages=None,
        published_year=(d.get("published_year")
                        if isinstance(d.get("published_year"), int) else None),
    )


@register("standardebooks")
def fetch(client: Client):
    try:
        data = client.get_json(CATALOG_URL)
    except Exception as exc:
        log.warning("standardebooks catalog unavailable: %s", exc)
        return
    items = data if isinstance(data, list) else data.get("ebooks") or data.get("items") or []
    log.info("standardebooks catalog returned %d items", len(items))
    for d in items:
        if isinstance(d, dict) and d.get("title"):
            yield _to_book(d)
