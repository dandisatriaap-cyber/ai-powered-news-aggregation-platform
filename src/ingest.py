from __future__ import annotations
from datetime import datetime, timezone
from pathlib import Path
from typing import Any
import feedparser
import yaml
from src.database import save_article

ROOT = Path(__file__).resolve().parents[1]
FEEDS_FILE = ROOT / "config" / "feeds.yaml"
CATEGORY_KEYWORDS = {
    "Technology": ("technology", "artificial intelligence", "software", "cyber", "semiconductor"),
    "Business": ("business", "market", "economy", "finance", "company", "trade"),
    "Science": ("science", "research", "space", "climate", "study"),
    "Health": ("health", "medical", "hospital", "disease", "medicine"),
    "Politics": ("politics", "government", "election", "president", "parliament"),
    "World": ("world", "international", "war", "diplomacy"),
}

def load_feeds() -> list[dict[str, str]]:
    with FEEDS_FILE.open("r", encoding="utf-8") as f:
        return (yaml.safe_load(f) or {}).get("feeds", [])

def published_iso(entry: Any) -> str | None:
    parsed = getattr(entry, "published_parsed", None) or getattr(entry, "updated_parsed", None)
    return datetime(*parsed[:6], tzinfo=timezone.utc).isoformat() if parsed else None

def classify(title: str, summary: str) -> str:
    text = f" {title} {summary} ".lower()
    for category, keywords in CATEGORY_KEYWORDS.items():
        if any(word in text for word in keywords):
            return category
    return "Other"

def parse_feed(name: str, url: str) -> list[dict[str, Any]]:
    parsed = feedparser.parse(url, request_headers={"User-Agent": "NewsScope/0.1 RSS research reader"})
    if parsed.bozo and not parsed.entries:
        raise ValueError(str(parsed.bozo_exception))
    result = []
    for entry in parsed.entries:
        link = getattr(entry, "link", None)
        title = getattr(entry, "title", "").strip()
        if not link or not title:
            continue
        summary = getattr(entry, "summary", "") or ""
        result.append({"title": title, "publisher": name, "published_at": published_iso(entry),
                       "url": link, "summary": summary, "category": classify(title, summary)})
    return result

def refresh_all_feeds() -> dict[str, Any]:
    added = skipped = 0
    errors = []
    for feed in load_feeds():
        try:
            for article in parse_feed(feed["name"], feed["url"]):
                if save_article(article):
                    added += 1
                else:
                    skipped += 1
        except Exception as exc:
            errors.append(f"{feed.get('name', 'Unknown source')}: {exc}")
    return {"added": added, "skipped": skipped, "errors": errors}
