"""run.py — the daily job. Fetch -> classify -> store -> export."""
from __future__ import annotations
import argparse
import logging
import sys
from datetime import date

from config import SOURCES_ENABLED
from classify import score_book
from models import Book, norm_title
from store import init_db, connect, upsert, export_json
from fetch import Client, load_all, fetch_all

log = logging.getLogger("freebookbot")


def setup_logging(verbose: bool) -> None:
    logging.basicConfig(
        level=logging.DEBUG if verbose else logging.INFO,
        format="%(asctime)s %(levelname)-7s %(name)s: %(message)s",
        stream=sys.stdout,
    )


def cross_source_dedupe(conn, book: Book):
    nt = norm_title(book.title)
    if not nt:
        return book
    row = conn.execute(
        "SELECT uid, author FROM books WHERE norm_title=? AND uid!=? LIMIT 1",
        (nt, book.uid),
    ).fetchone()
    if row is None:
        return book
    if book.author and row["author"]:
        a = (book.author or "").lower()
        b = (row["author"] or "").lower()
        if a not in b and b not in a:
            return book
    return None


def main() -> int:
    ap = argparse.ArgumentParser(description="FreeBookBot daily run")
    ap.add_argument("--verbose", "-v", action="store_true")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--sources", nargs="*", default=None)
    ap.add_argument("--limit", type=int, default=0)
    args = ap.parse_args()

    setup_logging(args.verbose)
    log.info("run starting %s", date.today().isoformat())

    init_db()
    load_all()

    enabled = dict(SOURCES_ENABLED)
    if args.sources:
        enabled = {k: (k in args.sources) for k in SOURCES_ENABLED}

    client = Client()
    counts = {"new": 0, "updated": 0, "unchanged": 0, "drop": 0, "dupe": 0}
    seen = set()

    with connect() as conn:
        for i, book in enumerate(fetch_all(client, enabled)):
            if args.limit and i >= args.limit:
                break
            if book.uid in seen:
                continue
            seen.add(book.uid)
            if not book.title:
                continue

            score_book(book)

            if book.tier == "drop":
                counts["drop"] += 1
                continue

            if cross_source_dedupe(conn, book) is None:
                counts["dupe"] += 1
                continue

            if args.dry_run:
                print(f"[{book.tier:7}] {book.score:3} {book.source:14} {book.title[:60]}")
                counts["new"] += 1
                continue

            status, uid = upsert(conn, book)
            counts[status] += 1

        if not args.dry_run:
            n = export_json(conn)
            log.info("exported %d records to books.json", n)

    log.info(
        "done: new=%(new)d updated=%(updated)d unchanged=%(unchanged)d "
        "dropped=%(drop)d dupes=%(dupe)d", counts,
    )
    log.info("total seen this run: %d", len(seen))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
