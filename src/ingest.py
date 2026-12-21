from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import feedparser
import yaml

from src.database import save_article

ROOT = Path(__file__).resolve().parents[1]
FEEDS_FILE = ROOT / "config" / "feeds.yaml"

# Ordered from more specific themes to broader sectors. This remains a
# transparent keyword baseline; it is not a machine-learning classifier.
CATEGORY_KEYWORDS = {
    "Canada-US Relations": (
        "canada-us", "canada-u.s.", "u.s.-canada", "us-canada",
        "canada and the united states", "united states and canada",
        "cusma", "usmca", "cross-border", "canadian border",
        "canada-u.s. trade", "canada-us trade",
    ),
    "Trade & Supply Chains": (
        "tariff", "tariffs", "trade agreement", "trade deal", "trade war",
        "import", "imports", "export", "exports", "customs", "wto",
        "supply chain", "supply chains", "reshoring", "friend-shoring",
        "sanction", "sanctions", "global trade",
    ),
    "War & Defense": (
        "war", "warfare", "military", "defense", "defence", "weapon",
        "weapons", "missile", "missiles", "drone", "drones", "invasion",
        "front line", "frontline", "ceasefire", "airstrike", "air strikes", "attack", "attacks", "strike", "strikes",
        "arms", "nato", "troops",
    ),
    "Geopolitics & Diplomacy": (
        "geopolitic", "diplomacy", "diplomatic", "foreign policy",
        "international relations", "russia", "ukraine", "kremlin",
        "european union", "europe", "china", "taiwan", "middle east",
        " nato ", "summit", "ambassador", "territorial", "sovereignty",
        "sanctions", "security council",
    ),
    "Macroeconomy": (
        "macroeconomic", "macroeconomy", "inflation", "consumer prices",
        "interest rate", "interest rates", "central bank", "monetary policy",
        "federal reserve", "bank of canada", "gdp", "gross domestic product",
        "recession", "unemployment", "jobs report", "labour market",
        "labor market", "economic growth", "economic outlook", "fiscal policy",
        "government debt", "budget deficit",
    ),
    "Energy & Resources": (
        "oil", "crude", "natural gas", "lng", "energy", "electricity",
        "renewable", "uranium", "critical minerals", "lithium", "copper",
        "mining", "pipeline", "opec",
    ),
    "Technology & Industry": (
        "artificial intelligence", "semiconductor", "chipmaker", "chips",
        "technology", "technology sector", "automotive", "automaker",
        "manufacturing", "industrial", "electric vehicle", "ev industry",
        "cybersecurity", "data centre", "data center",
    ),
    "Finance & Banking": (
        "banking", "banks", "financial system", "credit market",
        "bond market", "treasury yields", "stock market", "stocks",
        "equities", "currency", "currencies", "exchange rate",
        "exchange rates", "financial markets", " Wall Street ",
    ),
    "Agriculture & Food": (
        "agriculture", "farmer", "farmers", "wheat", "corn", "soybean",
        "food security", "food prices", "fertilizer", "livestock",
        "agri-food", "grain",
    ),
    "Climate & Environment": (
        "climate", "emissions", "carbon", "wildfire", "wildfires",
        "climate change", "environment", "carbon pricing",
    ),
    "Global Economy & Business": (
        "economy", "economic", "business", "businesses", "market",
        "markets", "corporate", "company", "companies", "industry",
        "industries", "investment", "investor", "investors", "growth",
        "revenue", "profit", "profits",
    ),
}


def load_feeds() -> list[dict[str, str]]:
    with FEEDS_FILE.open("r", encoding="utf-8") as f:
        return (yaml.safe_load(f) or {}).get("feeds", [])


def published_iso(entry: Any) -> str | None:
    parsed = getattr(entry, "published_parsed", None) or getattr(entry, "updated_parsed", None)
    return datetime(*parsed[:6], tzinfo=timezone.utc).isoformat() if parsed else None


def classify(title: str, summary: str) -> str:
    text = f" {title} {summary} ".lower()
    scores = {
        category: sum(text.count(keyword) for keyword in keywords)
        for category, keywords in CATEGORY_KEYWORDS.items()
    }

    # Detect bilateral coverage even when publishers phrase it without
    # the exact "Canada-US" label.
    if "canada" in text and ("united states" in text or "u.s." in text or " u.s " in text):
        bilateral_terms = ("border", "tariff", "trade", "cusma", "usmca", "diplomat")
        if any(term in text for term in bilateral_terms):
            scores["Canada-US Relations"] += 2

    best_category = max(scores, key=scores.get)
    return best_category if scores[best_category] > 0 else "Other"


def parse_feed(name: str, url: str) -> list[dict[str, Any]]:
    parsed = feedparser.parse(
        url,
        request_headers={"User-Agent": "NewsScope/0.2 RSS research reader"},
    )
    if parsed.bozo and not parsed.entries:
        raise ValueError(str(parsed.bozo_exception))

    result = []
    for entry in parsed.entries:
        link = getattr(entry, "link", None)
        title = getattr(entry, "title", "").strip()
        if not link or not title:
            continue
        summary = getattr(entry, "summary", "") or ""
        result.append({
            "title": title,
            "publisher": name,
            "published_at": published_iso(entry),
            "url": link,
            "summary": summary,
            "category": classify(title, summary),
        })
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
