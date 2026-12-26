"""classify.py — score a Book against the keyword tiers and assign tags."""
from __future__ import annotations
import re
from functools import lru_cache

from config import (
    KEYWORD_WEIGHTS, NEGATIVE_KEYWORDS, MIN_SCORE_KEEP, MIN_SCORE_FEATURE,
    MIN_TITLE_CHARS, MIN_PAGES, SPAM_PATTERNS,
)
from models import Book

TAG_MAP: dict[str, str] = {
    "water": "water", "water purification": "water",
    "solar": "energy", "solar power": "energy", "wind turbine": "energy",
    "wood stove": "energy", "heating with wood": "energy",
    "off-grid power": "energy",
    "canning": "food-preservation", "food preservation": "food-preservation",
    "food storage": "food-preservation", "dehydrat": "food-preservation",
    "smokehouse": "food-preservation", "root cellar": "food-preservation",
    "ferment": "food-preservation", "pickling": "food-preservation",
    "preserv": "food-preservation", "drying food": "food-preservation",
    "herbal": "health", "herbal medicine": "health",
    "medicinal plant": "health", "first aid": "health", "herbs": "health",
    "herb": "health",
    "gardening": "growing", "vegetable garden": "growing",
    "seed saving": "growing", "permaculture": "growing", "composting": "growing",
    "farm": "growing", "farming": "growing", "agriculture": "growing",
    "beekeep": "livestock", "poultry": "livestock", "chickens": "livestock",
    "goat": "livestock", "livestock": "livestock",
    "trapping": "hunting-fishing", "hunting": "hunting-fishing",
    "fishing": "hunting-fishing",
    "blacksmith": "crafts", "soap making": "crafts", "soapmaking": "crafts",
    "woodworking": "crafts", "carpentry": "crafts", "candle": "crafts",
    "leathercraft": "crafts", "knife making": "crafts", "weaving": "crafts",
    "basket weaving": "crafts", "spinning wool": "crafts", "soap": "crafts",
    "candlemaking": "crafts", "masonry": "crafts",
    "knot": "skills", "map and compass": "skills", "navigation": "skills",
    "bushcraft": "skills", "wilderness survival": "skills",
    "shelter building": "skills", "survival skills": "skills",
    "ham radio": "comms", "amateur radio": "comms", "shortwave": "comms",
    "cb radio": "comms",
    "prepper": "preparedness", "prepping": "preparedness",
    "survivalist": "preparedness", "emergency preparedness": "preparedness",
    "disaster preparedness": "preparedness",
    "prepare for disaster": "preparedness", "doomsday": "preparedness",
    "bug out": "preparedness", "grid down": "preparedness",
    "homestead": "homesteading", "homesteading": "homesteading",
    "homesteader": "homesteading", "self-sufficiency": "homesteading",
    "self sufficient": "homesteading", "self-sufficient": "homesteading",
    "off-grid": "homesteading", "off grid": "homesteading",
    "pioneer": "homesteading", "frontier": "homesteading",
    "rural": "homesteading", "country living": "homesteading",
    "how to make": "diy", "diy": "diy", "homemade": "diy",
    "handmade": "diy", "military manual": "diy", "field manual": "diy",
    "army field manual": "diy", "hardtack": "diy",
}


@lru_cache(maxsize=1)
def _compiled():
    neg = [(re.compile(re.escape(k), re.I), v) for k, v in NEGATIVE_KEYWORDS.items()]
    pos = [(re.compile(re.escape(k), re.I), k, v) for k, v in KEYWORD_WEIGHTS.items()]
    spam = [re.compile(p, re.I) for p in SPAM_PATTERNS]
    return neg, pos, spam


def _haystack(book: Book) -> str:
    parts = [book.title or "", book.description or "",
             " ".join(book.subjects or [])]
    return " \n ".join(parts).lower()


def score_book(book: Book) -> Book:
    neg, pos, spam = _compiled()
    text = _haystack(book)
    title_l = (book.title or "").lower()

    hits: dict[str, int] = {}
    for rx, key, weight in pos:
        if rx.search(text):
            hits[key] = weight

    total = sum(hits.values())

    for key, weight in list(hits.items()):
        if key in title_l:
            total += weight

    for rx, weight in neg:
        if rx.search(text):
            total -= weight

    for rx in spam:
        if rx.search(text):
            total -= 10

    if len((book.title or "").strip()) < MIN_TITLE_CHARS:
        total -= 5
    if book.pages is not None and book.pages < MIN_PAGES:
        total -= 3

    book.score = total
    book.matched_keywords = sorted(hits, key=lambda k: -hits[k])[:12]
    book.tags = sorted({TAG_MAP[k] for k in hits if k in TAG_MAP})

    if total >= MIN_SCORE_FEATURE:
        book.tier = "feature"
    elif total >= MIN_SCORE_KEEP:
        book.tier = "keep"
    else:
        book.tier = "drop"

    return book
