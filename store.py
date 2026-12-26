"""store.py — SQLite persistence + export to JSON for the site."""
from __future__ import annotations
import json
import sqlite3
from contextlib import contextmanager
from datetime import date, datetime, timezone

from config import DB_PATH, EXPORT_PATH
from models import Book, slugify, norm_title

SCHEMA = """
CREATE TABLE IF NOT EXISTS books (
    uid TEXT PRIMARY KEY, source TEXT NOT NULL, source_id TEXT NOT NULL,
    title TEXT NOT NULL, author TEXT, url TEXT, download_url TEXT,
    formats TEXT, cover_url TEXT, description TEXT, subjects TEXT,
    language TEXT, pages INTEGER, published_year INTEGER, score INTEGER,
    tier TEXT, tags TEXT, slug TEXT, norm_title TEXT,
    first_seen TEXT, last_seen TEXT, active INTEGER DEFAULT 1
);
CREATE INDEX IF NOT EXISTS idx_books_norm_title ON books(norm_title);
CREATE INDEX IF NOT EXISTS idx_books_tier ON books(tier);
CREATE INDEX IF NOT EXISTS idx_books_first_seen ON books(first_seen);
CREATE TABLE IF NOT EXISTS seen_days (
    uid TEXT NOT NULL, day TEXT NOT NULL, PRIMARY KEY (uid, day)
);
"""


@contextmanager
def connect(path=DB_PATH):
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
        conn.commit()
    finally:
        conn.close()


def init_db(path=DB_PATH) -> None:
    with connect(path) as conn:
        conn.executescript(SCHEMA)


def _row_to_book(r):
    return Book(
        source=r["source"], source_id=r["source_id"], title=r["title"],
        author=r["author"], url=r["url"] or "",
        download_url=r["download_url"],
        formats=json.loads(r["formats"] or "[]"),
        cover_url=r["cover_url"], description=r["description"] or "",
        subjects=json.loads(r["subjects"] or "[]"),
        language=r["language"] or "en", pages=r["pages"],
        published_year=r["published_year"], score=r["score"] or 0,
        tier=r["tier"] or "drop", tags=json.loads(r["tags"] or "[]"),
        first_seen=r["first_seen"] or "", last_seen=r["last_seen"] or "",
    )


def get_book(conn, uid: str):
    r = conn.execute("SELECT * FROM books WHERE uid=?", (uid,)).fetchone()
    return _row_to_book(r) if r else None


def upsert(conn, book: Book) -> tuple[str, str]:
    today = date.today().isoformat()
    now = datetime.now(timezone.utc).isoformat(timespec="seconds")
    slug = slugify(book.title, book.author)
    nt = norm_title(book.title)
    existing = get_book(conn, book.uid)

    if existing is None:
        conn.execute(
            """INSERT INTO books (uid, source, source_id, title, author, url,
                download_url, formats, cover_url, description, subjects,
                language, pages, published_year, score, tier, tags, slug,
                norm_title, first_seen, last_seen, active)
               VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,1)""",
            (book.uid, book.source, book.source_id, book.title, book.author,
             book.url, book.download_url, json.dumps(book.formats),
             book.cover_url, book.description, json.dumps(book.subjects),
             book.language, book.pages, book.published_year, book.score,
             book.tier, json.dumps(book.tags), slug, nt, today, today),
        )
        conn.execute("INSERT OR IGNORE INTO seen_days (uid, day) VALUES (?,?)",
                     (book.uid, today))
        return "new", book.uid

    changed = (
        existing.title != book.title or existing.author != book.author
        or existing.score != book.score or existing.tier != book.tier
        or existing.tags != book.tags
        or existing.description != book.description
        or existing.formats != book.formats
    )
    conn.execute(
        """UPDATE books SET title=?, author=?, url=?, download_url=?,
            formats=?, cover_url=?, description=?, subjects=?, language=?,
            pages=?, published_year=?, score=?, tier=?, tags=?, slug=?,
            norm_title=?, last_seen=?, active=1 WHERE uid=?""",
        (book.title, book.author, book.url, book.download_url,
         json.dumps(book.formats), book.cover_url, book.description,
         json.dumps(book.subjects), book.language, book.pages,
         book.published_year, book.score, book.tier, json.dumps(book.tags),
         slug, nt, today, book.uid),
    )
    conn.execute("INSERT OR IGNORE INTO seen_days (uid, day) VALUES (?,?)",
                 (book.uid, today))
    return ("updated" if changed else "unchanged"), book.uid


def export_json(conn, path=EXPORT_PATH, include_dropped=False) -> int:
    where = "" if include_dropped else "WHERE tier!='drop'"
    rows = conn.execute(
        f"SELECT * FROM books {where} ORDER BY first_seen DESC, score DESC"
    ).fetchall()
    out = []
    for r in rows:
        b = _row_to_book(r)
        d = b.to_export()
        d["slug"] = slugify(b.title, b.author)
        d["active"] = bool(r["active"])
        out.append(d)
    path.write_text(json.dumps(out, indent=1, ensure_ascii=False))
    return len(out)
