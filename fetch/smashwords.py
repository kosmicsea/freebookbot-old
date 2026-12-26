"""fetch/smashwords.py — offline by default; terms not checked."""
from __future__ import annotations
import logging

from . import Client

log = logging.getLogger("freebookbot.fetch.smashwords")


def fetch(client: Client):
    log.warning("Smashwords fetcher is a stub; check terms before enabling.")
    return iter(())
