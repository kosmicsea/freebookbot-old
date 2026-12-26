"""config.py — single place for tunables."""
from __future__ import annotations
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DATA_DIR = ROOT / "data"
DATA_DIR.mkdir(exist_ok=True)

DB_PATH = DATA_DIR / "books.sqlite3"
EXPORT_PATH = DATA_DIR / "books.json"

LANGUAGES = ("en",)
REGION = "us"

USER_AGENT = os.environ.get(
    "FBB_USER_AGENT",
    "FreeBookBot/1.0 (+https://your-domain.example; you@example.com)",
)
REQUEST_TIMEOUT = 30
PER_REQUEST_DELAY = 1.0
MAX_PAGES_PER_SOURCE = 8

KEYWORD_WEIGHTS: dict[str, int] = {
    "prepper": 3, "prepping": 3, "survivalist": 3, "survival skills": 3,
    "self-sufficiency": 3, "self sufficient": 3, "self-sufficient": 3,
    "homestead": 3, "homesteading": 3, "off-grid": 3, "off grid": 3,
    "doomsday": 2, "bug out": 2, "bugout": 2, "emergency preparedness": 3,
    "prepare for disaster": 3, "disaster preparedness": 3,
    "canning": 2, "food preservation": 2, "food storage": 2, "dehydrat": 2,
    "smokehouse": 2, "root cellar": 2, "ferment": 2, "pickling": 2,
    "foraging": 2, "wild edible": 2, "herbal medicine": 2, "herbal": 1,
    "medicinal plant": 2, "first aid": 2, "water purification": 2,
    "water filter": 2, "rainwater": 2, "well digging": 2, "cistern": 2,
    "solar power": 2, "solar": 1, "wind turbine": 1, "off-grid power": 2,
    "wood stove": 1, "heating with wood": 2, "beekeep": 2, "poultry": 1,
    "chickens": 1, "goat": 1, "livestock": 1, "gardening": 1,
    "vegetable garden": 2, "seed saving": 2, "permaculture": 2,
    "composting": 1, "trapping": 2, "hunting": 1, "fishing": 1,
    "blacksmith": 2, "farrier": 1, "leathercraft": 1, "knife making": 1,
    "soap making": 2, "soapmaking": 2, "candle": 1, "basket weaving": 1,
    "weaving": 1, "spinning wool": 1, "woodworking": 1, "carpentry": 1,
    "masonry": 1, "knot": 1, "map and compass": 2, "navigation": 1,
    "ham radio": 2, "amateur radio": 2, "shortwave": 1, "cb radio": 1,
    "shelter building": 2, "wilderness survival": 3,
    "homemade": 1, "diy": 1, "how to make": 1, "handmade": 1,
    "farm": 1, "farming": 1, "agriculture": 1, "rural": 1, "country living": 1,
    "pioneer": 1, "frontier": 1, "homesteader": 2, "backyard": 1,
    "preserv": 1, "drying food": 1, "herbs": 1, "herb": 1,
    "wilderness": 2, "outdoor": 1, "camping": 1, "bushcraft": 2,
    "military manual": 1, "army field manual": 2, "field manual": 2,
    "hardtack": 1, "water": 1,
    "post-apocalyptic": 1, "apocalypse": 1, "emp survival": 1,
    "grid down": 2, "zombie": 1, "conspiracy": 1, "government collapse": 1,
}

NEGATIVE_KEYWORDS: dict[str, int] = {
    "romance": 2, "coloring book": 3, "puzzle": 2, "word search": 3,
    "sudoku": 3, "children's": 1, "juvenile": 1, "cookbook": 0,
    "poetry": 1, "vidhan sabha": 3, "cricket": 2, "board exam": 3,
}

MIN_SCORE_KEEP = 3
MIN_SCORE_FEATURE = 5
MIN_TITLE_CHARS = 4
MIN_PAGES = 40

SPAM_PATTERNS = (
    "learn how to make money fast",
    "get rich quick",
    "click here",
    "free download now",
    "best ebook ever",
)

SOURCES_ENABLED = {
    "gutenberg": True,
    "archiveorg": True,
    "openlibrary": False,
    "standardebooks": True,
    "smashwords": False,
}

GUTENBERG_QUERIES = (
    "gardening", "canning", "cooking", "agriculture", "beekeeping",
    "herbal", "first aid", "medicine", "survival", "camping", "fishing",
    "hunting", "trapping", "blacksmithing", "soap", "candlemaking",
    "woodworking", "farming", "food preservation", "homesteading",
    "wilderness", "water", "solar", "emergency", "disaster",
)

ARCHIVE_QUERIES = (
    "homesteading", "canning", "food preservation", "beekeeping",
    "herbal medicine", "first aid", "survival skills", "preparedness",
    "agriculture extension", "farmers bulletin", "smokehouse",
    "poultry raising", "water purification", "blacksmithing",
    "emergency preparedness", "wilderness survival",
)

ARCHIVE_FILTERS = "mediatype:texts AND (lending:false OR loan:false)"
