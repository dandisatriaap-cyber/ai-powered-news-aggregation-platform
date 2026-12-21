from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import feedparser
import yaml


ROOT = Path(__file__).resolve().parents[1]
FEEDS_FILE = ROOT / "config" / "feeds.yaml"


def load_feeds() -> list[dict[str, str]]:
    with FEEDS_FILE.open("r", encoding="utf-8") as file:
        config = yaml.safe_load(file) or {}
    return config.get("feeds", [])


def parse_published(entry: Any) -> str | None:
    parsed = getattr(entry, "published_parsed", None)
    if not parsed:
        return None
    return datetime(*parsed[:6], tzinfo=timezone.utc).isoformat()


def fetch_feed(name: str, url: str) -> list[dict[str, str | None]]:
    parsed_feed = feedparser.parse(url)
    articles = []

    for entry in parsed_feed.entries:
        articles.append(
            {
                "title": getattr(entry, "title", None),
                "publisher": name,
                "published_at": parse_published(entry),
                "url": getattr(entry, "link", None),
                "summary": getattr(entry, "summary", None),
            }
        )

    return articles


def main() -> None:
    for feed in load_feeds():
        print(f"\\n## {feed['name']}")
        try:
            articles = fetch_feed(feed["name"], feed["url"])
            for article in articles[:10]:
                print(f"- {article['title']}")
                print(f"  Published: {article['published_at'] or 'Unknown'}")
                print(f"  Source: {article['publisher']}")
                print(f"  URL: {article['url']}")
        except Exception as exc:
            print(f"Could not read feed {feed.get('name', 'Unknown')}: {exc}")


if __name__ == "__main__":
    main()
