"""fetch/__init__.py — shared HTTP helper + registry."""
from __future__ import annotations
import time
import logging
from typing import Iterable

import requests

from config import USER_AGENT, REQUEST_TIMEOUT, PER_REQUEST_DELAY
from models import Book

log = logging.getLogger("freebookbot.fetch")


class NotFound(Exception):
    pass


class Client:
    def __init__(self, delay: float = PER_REQUEST_DELAY,
                 timeout: int = REQUEST_TIMEOUT):
        self.session = requests.Session()
        self.session.headers.update({"User-Agent": USER_AGENT})
        self.delay = delay
        self.timeout = timeout
        self._last = 0.0

    def _wait(self) -> None:
        gap = time.monotonic() - self._last
        if gap < self.delay:
            time.sleep(self.delay - gap)
        self._last = time.monotonic()

    def get_json(self, url: str, params: dict | None = None) -> dict:
        self._wait()
        r = self.session.get(url, params=params, timeout=self.timeout)
        r.raise_for_status()
        return r.json()

    def get_text(self, url: str, params: dict | None = None) -> str:
        self._wait()
        r = self.session.get(url, params=params, timeout=self.timeout)
        r.raise_for_status()
        return r.text


FETCHERS: dict[str, callable] = {}


def register(name: str):
    def deco(fn):
        FETCHERS[name] = fn
        return fn
    return deco


def load_all() -> None:
    from . import gutenberg, archive_org, openlibrary, standardebooks, smashwords  # noqa: F401


def fetch_all(client: Client, enabled: dict[str, bool]) -> Iterable[Book]:
    for name, fn in FETCHERS.items():
        if not enabled.get(name):
            log.info("skipping source %s (disabled)", name)
            continue
        log.info("fetching source %s", name)
        try:
            for book in fn(client):
                yield book
        except Exception as exc:
            log.warning("source %s failed: %s", name, exc)
