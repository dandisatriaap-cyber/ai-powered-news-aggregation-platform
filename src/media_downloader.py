from __future__ import annotations

import csv
import ipaddress
import os
import re
import shutil
import subprocess
import zipfile
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlparse


BLOCKED_HOSTS = {"youtube.com", "www.youtube.com", "youtu.be", "m.youtube.com",
                 "x.com", "www.x.com", "twitter.com", "www.twitter.com", "t.co"}
DEFAULT_ALLOWED_SUFFIXES = (
    ".gov", ".gov.uk", ".gov.au", ".gc.ca", ".canada.ca",
    ".europa.eu", ".nato.int", ".un.org",
)
MAX_URLS_PER_BATCH = 25
PROCESS_TIMEOUT_SECONDS = 900


def _host_allowed(host: str, allowed_domains: set[str]) -> bool:
    host = host.lower().rstrip(".")
    if (
        not host
        or host in BLOCKED_HOSTS
        or host in {"localhost", "metadata.google.internal"}
        or host.endswith((".localhost", ".local", ".internal"))
        or any(host.endswith("." + blocked) for blocked in BLOCKED_HOSTS)
    ):
        return False
    try:
        address = ipaddress.ip_address(host)
        if not address.is_global:
            return False
    except ValueError:
        pass
    if host in allowed_domains or any(host.endswith("." + domain) for domain in allowed_domains):
        return True
    return any(host == suffix.lstrip(".") or host.endswith(suffix) for suffix in DEFAULT_ALLOWED_SUFFIXES)


def validate_media_url(url: str, allowed_domains: set[str] | None = None) -> tuple[bool, str]:
    """Restrict generic downloaders to HTTPS sources explicitly allowlisted or official domains."""
    parsed = urlparse((url or "").strip())
    if parsed.scheme != "https" or not parsed.hostname or parsed.username or parsed.password:
        return False, "Only public HTTPS URLs are accepted."
    domains = allowed_domains if allowed_domains is not None else {
        item.strip().lower().lstrip(".")
        for item in os.getenv("NEWSCOPE_MEDIA_ALLOWED_DOMAINS", "").split(",")
        if item.strip()
    }
    if not _host_allowed(parsed.hostname, domains):
        return False, (
            "Source domain is not allowlisted. Add its domain to NEWSCOPE_MEDIA_ALLOWED_DOMAINS "
            "only after checking its terms and the media reuse rights."
        )
    return True, ""


def parse_media_urls(raw_text: str) -> list[str]:
    """Parse one URL per line, remove duplicates, and cap batch size."""
    urls = []
    seen = set()
    for line in (raw_text or "").splitlines():
        url = line.strip()
        if not url or url.startswith("#") or url in seen:
            continue
        seen.add(url)
        urls.append(url)
    if len(urls) > MAX_URLS_PER_BATCH:
        raise ValueError(f"Batch limit is {MAX_URLS_PER_BATCH} URLs.")
    return urls



def download_approved_batch(
    urls: list[str],
    media_type: str,
    rights_confirmed: bool,
    output_dir: str = "data/media",
) -> str:
    """Download rights-cleared image/video URLs with gallery-dl or yt-dlp and create a provenance ZIP.

    This generic adapter deliberately blocks YouTube and X. Their platform-specific policies
    require separate handling; NewsScope only provides metadata/links for those platforms.
    """
    if not rights_confirmed:
        raise PermissionError("Confirm that you own, licensed, or have permission to download these files.")
    if media_type not in {"image", "video"}:
        raise ValueError("media_type must be 'image' or 'video'.")
    if not urls:
        raise ValueError("Paste at least one source URL.")
    if len(urls) > MAX_URLS_PER_BATCH:
        raise ValueError(f"Batch limit is {MAX_URLS_PER_BATCH} URLs.")

    validated = []
    errors = []
    for url in urls:
        ok, reason = validate_media_url(url)
        if ok:
            validated.append(url)
        else:
            errors.append({"url": url, "status": "blocked", "message": reason})
    if not validated:
        raise ValueError("No eligible URLs. " + " ".join(row["message"] for row in errors))

    tool = "gallery-dl" if media_type == "image" else "yt-dlp"
    executable = shutil.which(tool)
    if not executable:
        raise RuntimeError(f"{tool} is not installed. Install it with: python -m pip install {tool}")

    stamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
    batch_name = f"approved_{media_type}_{stamp}"
    batch_dir = Path(output_dir) / batch_name
    target_dir = batch_dir / ("images" if media_type == "image" else "videos")
    target_dir.mkdir(parents=True, exist_ok=True)
    manifest_rows = list(errors)

    for url in validated:
        before = {p.resolve() for p in target_dir.rglob("*") if p.is_file()}
        if media_type == "image":
            command = [executable, "--dest", str(target_dir), "--no-mtime", url]
        else:
            command = [
                executable, "--no-playlist", "--no-overwrites",
                "--write-info-json",
                "--output", str(target_dir / f"%(title).120B_%(id)s.%(ext)s"),
                url,
            ]
        try:
            completed = subprocess.run(
                command, capture_output=True, text=True, timeout=PROCESS_TIMEOUT_SECONDS, check=False
            )
            after = {p.resolve() for p in target_dir.rglob("*") if p.is_file()}
            new_files = sorted(str(p.relative_to(batch_dir)) for p in after - before)
            manifest_rows.append({
                "url": url,
                "media_type": media_type,
                "downloader": tool,
                "status": "downloaded" if any(
                    not p.endswith(".json") for p in new_files
                ) else "no_file_or_failed",
                "files": "; ".join(new_files),
                "return_code": completed.returncode,
                "message": (completed.stderr or completed.stdout or "")[-1200:],
                "rights_confirmed_by_user": True,
                "downloaded_at_utc": datetime.now(timezone.utc).isoformat(),
            })
        except subprocess.TimeoutExpired:
            manifest_rows.append({
                "url": url, "media_type": media_type, "downloader": tool,
                "status": "timeout", "files": "", "return_code": "",
                "message": f"Timed out after {PROCESS_TIMEOUT_SECONDS} seconds.",
                "rights_confirmed_by_user": True,
                "downloaded_at_utc": datetime.now(timezone.utc).isoformat(),
            })

    manifest_path = batch_dir / "source_manifest.csv"
    fields = sorted({key for row in manifest_rows for key in row})
    with manifest_path.open("w", newline="", encoding="utf-8-sig") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(manifest_rows)

    zip_path = Path(output_dir) / f"newsscope_{batch_name}.zip"
    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as archive:
        for path in batch_dir.rglob("*"):
            if path.is_file():
                archive.write(path, path.relative_to(batch_dir))
    return str(zip_path)
