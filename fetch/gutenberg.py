"""fetch/gutenberg.py — Project Gutenberg via the Gutendex JSON API."""
from __future__ import annotations
import logging

from config import GUTENBERG_QUERIES, MAX_PAGES_PER_SOURCE, LANGUAGES
from models import Book
from . import Client, register

log = logging.getLogger("freebookbot.fetch.gutenberg")

API = "https://gutendex.com/books"
SUPPORTED_FORMATS = {
    "application/epub+zip": "epub",
    "text/html": "html",
    "application/pdf": "pdf",
    "text/plain; charset=utf-8": "txt",
    "text/plain; charset=utf-8;": "txt",
    "text/plain; charset=us-ascii": "txt",
    "text/plain": "txt",
}


def _to_book(d: dict) -> Book:
    authors = [a.get("name") for a in d.get("authors", []) if a.get("name")]
    subjects = list(d.get("subjects", [])) + list(d.get("bookshelves", []))

    fmts: list[str] = []
    download_url = None
    for mime, url in (d.get("formats") or {}).items():
        f = SUPPORTED_FORMATS.get(mime)
        if f and f not in fmts:
            fmts.append(f)
        if f == "epub" and not download_url:
            download_url = url
    if not download_url:
        download_url = d.get("formats", {}).get("text/html")

    return Book(
        source="gutenberg",
        source_id=str(d["id"]),
        title=(d.get("title") or "").strip(),
        author=", ".join(authors) or None,
        url=f"https://www.gutenberg.org/ebooks/{d['id']}",
        download_url=download_url,
        formats=fmts,
        cover_url=(d.get("formats") or {}).get("image/jpeg"),
        description="; ".join(subjects),
        subjects=subjects,
        language=(d.get("languages") or ["en"])[0][:2],
        pages=None,
        published_year=None,
    )


@register("gutenberg")
def fetch(client: Client):
    seen_ids: set[str] = set()
    for query in GUTENBERG_QUERIES:
        page = 1
        while page <= MAX_PAGES_PER_SOURCE:
            data = client.get_json(
                API,
                params={"search": query, "languages": ",".join(LANGUAGES), "page": page},
            )
            results = data.get("results") or []
            if not results:
                break
            for item in results:
                gid = str(item.get("id"))
                if gid in seen_ids:
                    continue
                seen_ids.add(gid)
                yield _to_book(item)
            if not data.get("next"):
                break
            page += 1
    log.info("gutenberg yielded %d unique books", len(seen_ids))
