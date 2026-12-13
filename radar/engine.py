"""Pure logic: matching, categorising, scoring. No network, easy to test."""
import hashlib
import re
from datetime import datetime, timezone

from . import config

_LATIN = re.compile(r"[a-z]")


def _norm(text: str) -> str:
    text = (text or "").lower()
    # unify common Arabic letter variants so أ/إ/آ match ا, ة matches ه, ى matches ي
    for a, b in (("أ", "ا"), ("إ", "ا"), ("آ", "ا"), ("ة", "ه"), ("ى", "ي")):
        text = text.replace(a, b)
    text = re.sub(r"\s+", " ", text)
    return f" {text} "


def _has(text: str, word: str) -> bool:
    w = _norm(word).strip()
    if _LATIN.search(w):  # English: whole word, so "bp" never hits "bpd"; "recruit*" = any ending
        stem = w.endswith("*")
        w = re.escape(w.rstrip("*"))
        return re.search(rf"(?<![a-z0-9]){w}" + ("" if stem else r"(?![a-z0-9])"), text) is not None
    return w in text      # Arabic: substring (prefixes like ال / و are common)


def item_id(link: str) -> str:
    return hashlib.sha1(link.strip().encode()).hexdigest()[:20]


def match_company(text: str):
    t = _norm(text)
    best = None
    for name, group, aliases in config.COMPANIES:
        if any(_has(t, a) for a in aliases):
            w = config.GROUP_WEIGHT[group]
            if best is None or w > best[2]:
                best = (name, group, w)
    return best


def categorise(text: str):
    t = _norm(text)
    label, points = None, 0
    for cat, pts, words in config.CATEGORIES:
        if any(_has(t, w) for w in words):
            points += pts
            label = label or cat
    return label, points


def mentions_iraq(text: str) -> bool:
    t = _norm(text)
    return any(_has(t, w) for w in config.IRAQ_WORDS)


def is_noise(text: str, category) -> bool:
    t = _norm(text)
    return category is None and any(_has(t, w) for w in config.NOISE_WORDS)


def score_item(title: str, summary: str, published: datetime, now: datetime):
    """Return a dict with company/category/score, or None to drop the item."""
    text = f"{title} {summary}"
    company = match_company(text)
    category, cat_points = categorise(text)
    iraq = mentions_iraq(text)

    if is_noise(text, category):
        return None
    # keep: a tracked company in Iraq, OR any Iraq oil item about hiring
    if not ((company and (iraq or company[1] == "ioc")) or (iraq and category == "hiring")):
        return None

    age_h = max(0.0, (now - published).total_seconds() / 3600)
    if age_h > config.MAX_AGE_HOURS:
        return None

    score = cat_points + (company[2] if company else 0) + (1 if iraq else 0)
    score += 2 if age_h <= 12 else (1 if age_h <= 36 else 0)
    return {
        "company": company[0] if company else "",
        "group": company[1] if company else "",
        "category": category or "general",
        "score": score,
    }


def now_utc() -> datetime:
    return datetime.now(timezone.utc)
