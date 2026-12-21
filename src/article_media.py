from __future__ import annotations

from urllib.parse import urlparse


def extract_article_media(article_url: str, max_images: int = 30) -> dict:
    """Extract article metadata and image URL references; does not download article media."""
    parsed = urlparse((article_url or "").strip())
    if parsed.scheme not in {"http", "https"} or not parsed.hostname:
        raise ValueError("Provide a valid public article URL.")
    if parsed.hostname.lower() in {"localhost", "127.0.0.1", "::1"}:
        raise ValueError("Local and loopback article URLs are not accepted.")

    try:
        from newspaper import Article
    except ImportError as exc:
        raise RuntimeError("Install newspaper4k with: python -m pip install newspaper4k") from exc

    article = Article(article_url)
    article.download()
    article.parse()
    images = []
    seen = set()
    candidates = [article.top_image, *sorted(article.images)]
    for image_url in candidates:
        if not image_url or image_url in seen:
            continue
        image_parsed = urlparse(image_url)
        if image_parsed.scheme != "https" or not image_parsed.hostname:
            continue
        seen.add(image_url)
        images.append(image_url)
        if len(images) >= max(1, min(int(max_images), 100)):
            break

    return {
        "title": article.title or "",
        "authors": article.authors or [],
        "publish_date": article.publish_date.isoformat() if article.publish_date else "",
        "top_image": article.top_image or "",
        "images": images,
        "source_url": article_url,
        "note": "Image URLs are references only. Check the original publisher's reuse terms before downloading or republishing.",
    }
