from __future__ import annotations

import csv
import io
import json
import os
import re
import zipfile
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlparse

import requests

COMMONS_API = "https://commons.wikimedia.org/w/api.php"
YOUTUBE_API = "https://www.googleapis.com/youtube/v3"
ALLOWED_HOST = "upload.wikimedia.org"
MAX_FILE_BYTES = 100 * 1024 * 1024

# Only licenses suitable for redistribution with attribution/share-alike or public-domain status.
ALLOWED_LICENSES = (
    "cc0", "public domain", "cc by 4.0", "cc-by-4.0", "cc by-sa 4.0",
    "cc-by-sa-4.0", "cc by 3.0", "cc-by-3.0", "cc by-sa 3.0",
    "cc-by-sa-3.0", "cc by 2.0", "cc-by-2.0", "cc by-sa 2.0",
    "cc-by-sa-2.0",
)


def _ext(meta: dict, key: str) -> str:
    value = meta.get(key, {})
    return str(value.get("value", "")) if isinstance(value, dict) else str(value or "")


def _license_allowed(label: str) -> bool:
    normalized = re.sub(r"\s+", " ", (label or "").strip().lower())
    return any(normalized == allowed or normalized.startswith(allowed + " ") for allowed in ALLOWED_LICENSES)


def search_commons_media(query: str, media_type: str = "image", limit: int = 30) -> list[dict]:
    """Search Commons and return only items with machine-readable reuse-friendly licenses."""
    if not query.strip():
        return []
    params = {
        "action": "query",
        "format": "json",
        "generator": "search",
        "gsrsearch": query,
        "gsrnamespace": 6,
        "gsrlimit": min(max(int(limit), 1), 50),
        "prop": "imageinfo",
        "iiprop": "url|size|mime|extmetadata",
    }
    response = requests.get(COMMONS_API, params=params, timeout=30, headers={"User-Agent": "NewsScope/0.3 (research media catalog)"})
    response.raise_for_status()
    pages = response.json().get("query", {}).get("pages", {})
    results = []
    for page in pages.values():
        info = (page.get("imageinfo") or [{}])[0]
        mime = info.get("mime", "")
        is_video = mime.startswith("video/")
        if media_type == "video" and not is_video:
            continue
        if media_type == "image" and (not mime.startswith("image/") or is_video):
            continue
        metadata = info.get("extmetadata", {})
        license_name = _ext(metadata, "LicenseShortName")
        if not _license_allowed(license_name):
            continue
        file_url = info.get("url", "")
        if urlparse(file_url).hostname != ALLOWED_HOST:
            continue
        results.append({
            "title": page.get("title", "").removeprefix("File:"),
            "url": file_url,
            "page_url": "https://commons.wikimedia.org/wiki/" + page.get("title", "").replace(" ", "_"),
            "license": license_name,
            "license_url": _ext(metadata, "LicenseUrl"),
            "artist": _ext(metadata, "Artist"),
            "credit": _ext(metadata, "Credit"),
            "description": re.sub(r"<[^>]+>", " ", _ext(metadata, "ImageDescription"))[:1000],
            "mime": mime,
            "size_bytes": int(info.get("size", 0) or 0),
            "width": info.get("width"),
            "height": info.get("height"),
            "source": "Wikimedia Commons",
        })
    return results


def search_youtube_videos(query: str, max_results: int = 15, channel_id: str | None = None) -> list[dict]:
    """Search YouTube metadata only. Never downloads or caches audiovisual content."""
    api_key = os.getenv("YOUTUBE_API_KEY")
    if not api_key:
        raise RuntimeError("Set YOUTUBE_API_KEY to enable YouTube search.")
    params = {
        "part": "snippet",
        "q": query,
        "type": "video",
        "maxResults": min(max(int(max_results), 1), 25),
        "key": api_key,
        "order": "date",
    }
    if channel_id:
        params["channelId"] = channel_id
    response = requests.get(f"{YOUTUBE_API}/search", params=params, timeout=30)
    response.raise_for_status()
    rows = []
    for item in response.json().get("items", []):
        snippet = item.get("snippet", {})
        video_id = item.get("id", {}).get("videoId")
        if not video_id:
            continue
        rows.append({
            "title": snippet.get("title", ""),
            "channel": snippet.get("channelTitle", ""),
            "published_at": snippet.get("publishedAt", ""),
            "description": snippet.get("description", "")[:500],
            "url": f"https://www.youtube.com/watch?v={video_id}",
            "source": "YouTube (metadata/link only)",
        })
    return rows


def download_commons_batch(items: list[dict], output_dir: str = "data/media") -> str:
    """Download approved Commons assets and write per-file attribution plus batch manifest."""
    if not items:
        raise ValueError("Select at least one eligible media item.")
    root = Path(output_dir)
    root.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
    batch_dir = root / f"commons_batch_{stamp}"
    batch_dir.mkdir(parents=True, exist_ok=True)
    manifest = []
    used_names = set()
    for index, item in enumerate(items, start=1):
        if not _license_allowed(item.get("license", "")):
            continue
        url = item.get("url", "")
        if urlparse(url).hostname != ALLOWED_HOST:
            continue
        response = requests.get(url, stream=True, timeout=60, headers={"User-Agent": "NewsScope/0.3 media downloader"})
        response.raise_for_status()
        content_length = int(response.headers.get("Content-Length", "0") or 0)
        if content_length > MAX_FILE_BYTES:
            continue
        data = bytearray()
        for chunk in response.iter_content(chunk_size=1024 * 256):
            if chunk:
                data.extend(chunk)
                if len(data) > MAX_FILE_BYTES:
                    data.clear()
                    break
        if not data:
            continue
        raw_name = Path(urlparse(url).path).name or f"media_{index}"
        safe_name = re.sub(r"[^A-Za-z0-9._-]+", "_", raw_name)[:140] or f"media_{index}"
        candidate = safe_name
        suffix = 1
        while candidate.lower() in used_names:
            stem, ext = os.path.splitext(safe_name)
            candidate = f"{stem}_{suffix}{ext}"
            suffix += 1
        used_names.add(candidate.lower())
        file_path = batch_dir / candidate
        file_path.write_bytes(data)
        row = {
            "filename": candidate,
            "title": item.get("title", ""),
            "source": item.get("source", "Wikimedia Commons"),
            "source_page": item.get("page_url", ""),
            "direct_file_url": url,
            "creator": item.get("artist", ""),
            "credit": item.get("credit", ""),
            "license": item.get("license", ""),
            "license_url": item.get("license_url", ""),
            "downloaded_at_utc": datetime.now(timezone.utc).isoformat(),
            "bytes": len(data),
        }
        manifest.append(row)
        (batch_dir / f"{candidate}.attribution.json").write_text(json.dumps(row, ensure_ascii=False, indent=2), encoding="utf-8")
    if not manifest:
        raise RuntimeError("No files were downloaded. The selected assets may exceed the size limit or have invalid URLs/licenses.")
    csv_path = batch_dir / "attribution_manifest.csv"
    with csv_path.open("w", newline="", encoding="utf-8-sig") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(manifest[0].keys()))
        writer.writeheader()
        writer.writerows(manifest)
    zip_path = root / f"newsscope_media_{stamp}.zip"
    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as archive:
        for path in batch_dir.rglob("*"):
            if path.is_file():
                archive.write(path, path.relative_to(batch_dir))
    return str(zip_path)
