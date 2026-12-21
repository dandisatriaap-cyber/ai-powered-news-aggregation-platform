from __future__ import annotations

import os
from urllib.parse import quote

import requests

GDELT_API = "https://api.gdeltproject.org/api/v2/doc/doc"
X_SEARCH_API = "https://api.x.com/2/tweets/search/recent"

# Search expansion is intentionally transparent and editable.
TERM_GROUPS = {
    "farmers": '("farmer" OR "farmers" OR "farming" OR "agriculture" OR "agricultural" OR "farm sector" OR "farm groups")',
    "farmer": '("farmer" OR "farmers" OR "farming" OR "agriculture" OR "agricultural" OR "farm sector" OR "farm groups")',
    "agriculture": '("agriculture" OR "agricultural" OR "farmers" OR "farming" OR "farm sector")',
    "dairy": '("dairy" OR "milk" OR "cheese" OR "dairy farmers" OR "dairy industry")',
    "beef": '("beef" OR "cattle" OR "livestock" OR "ranchers" OR "meat producers")',
    "wheat": '("wheat" OR "grain" OR "canola" OR "oilseed" OR "crop exports")',
    "trade": '("trade" OR "tariff" OR "tariffs" OR "exports" OR "imports" OR "CUSMA" OR "USMCA")',
    "us": '("US" OR "U.S." OR "United States" OR "American")',
    "usa": '("US" OR "U.S." OR "United States" OR "American")',
}


def expand_news_query(query: str) -> str:
    """Expand common policy/sector terms without turning the whole query into an exact phrase."""
    tokens = query.strip().split()
    if not tokens:
        return ""
    expanded = []
    seen_groups = set()
    for token in tokens:
        key = token.lower().strip(" ,.;:")
        group = TERM_GROUPS.get(key)
        if group:
            if group not in seen_groups:
                expanded.append(group)
                seen_groups.add(group)
        else:
            expanded.append(f'"{token}"' if " " in token else token)
    return " ".join(expanded)


def search_global_news(query: str, limit: int = 30, timespan: str = "30d") -> list[dict]:
    """Search indexed public news coverage via GDELT. Returns article links and publisher image URLs."""
    if not query.strip():
        return []
    params = {
        "query": expand_news_query(query),
        "mode": "artlist",
        "format": "json",
        "maxrecords": min(max(int(limit), 1), 250),
        "sort": "datedesc",
        "timespan": timespan,
    }
    response = requests.get(GDELT_API, params=params, timeout=45, headers={"User-Agent": "NewsScope/0.4 (news research)"})
    response.raise_for_status()
    payload = response.json()
    rows = []
    for article in payload.get("articles", []):
        url = article.get("url", "")
        if not url.startswith(("https://", "http://")):
            continue
        rows.append({
            "title": article.get("title", ""),
            "url": url,
            "published_at": article.get("seendate", ""),
            "publisher": article.get("domain", ""),
            "language": article.get("language", ""),
            "source_country": article.get("sourcecountry", ""),
            "image_url": article.get("socialimage", ""),
            "source": "GDELT / publisher article",
            "media_policy": "Article/image link only; publisher copyright and terms apply.",
        })
    return rows


def search_x_posts(query: str, limit: int = 30, media_type: str = "all") -> list[dict]:
    """Search recent public X posts. Requires an X API bearer token; returns metadata/links only."""
    if not query.strip():
        return []
    token = os.getenv("X_BEARER_TOKEN")
    if not token:
        raise RuntimeError("Set X_BEARER_TOKEN to enable X search. Create an app in the X Developer portal.")
    x_query = query.strip()
    if media_type == "video":
        x_query += " has:videos"
    elif media_type == "image":
        x_query += " has:images"
    else:
        x_query += " (has:images OR has:videos)"
    params = {
        "query": x_query + " -is:retweet",
        "max_results": min(max(int(limit), 10), 100),
        "sort_order": "relevancy",
        "tweet.fields": "created_at,public_metrics,attachments,lang,author_id",
        "expansions": "attachments.media_keys,author_id",
        "media.fields": "type,url,preview_image_url,duration_ms,alt_text",
        "user.fields": "name,username,verified",
    }
    response = requests.get(X_SEARCH_API, params=params, timeout=45, headers={"Authorization": f"Bearer {token}"})
    response.raise_for_status()
    payload = response.json()
    users = {u.get("id"): u for u in payload.get("includes", {}).get("users", [])}
    media = {m.get("media_key"): m for m in payload.get("includes", {}).get("media", [])}
    rows = []
    for post in payload.get("data", []):
        author = users.get(post.get("author_id"), {})
        attachments = post.get("attachments", {}).get("media_keys", [])
        media_items = [media[key] for key in attachments if key in media]
        rows.append({
            "title": (post.get("text") or "")[:500],
            "url": f"https://x.com/i/web/status/{post.get('id')}",
            "published_at": post.get("created_at", ""),
            "publisher": "@" + author.get("username", "unknown"),
            "author_name": author.get("name", ""),
            "verified": author.get("verified", False),
            "language": post.get("lang", ""),
            "media_types": ", ".join(sorted({m.get("type", "media") for m in media_items})),
            "preview_image": next((m.get("preview_image_url") or m.get("url", "") for m in media_items if m.get("type") == "photo"), ""),
            "source": "X public post (metadata/link only)",
            "media_policy": "Open original post; do not bulk-download or republish X media without rights/permission.",
        })
    return rows
