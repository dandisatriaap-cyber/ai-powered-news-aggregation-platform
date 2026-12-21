from src.media_downloader import parse_media_urls, validate_media_url


def test_parse_media_urls_deduplicates_and_ignores_comments():
    assert parse_media_urls("https://www.canada.ca/a.jpg\n# note\nhttps://www.canada.ca/a.jpg\n") == [
        "https://www.canada.ca/a.jpg"
    ]


def test_rejects_non_https_and_private_style_inputs():
    assert not validate_media_url("http://www.canada.ca/a.jpg")[0]
    assert not validate_media_url("file:///C:/secret.jpg")[0]


def test_blocks_youtube_and_x_even_if_allowlisted():
    allowed = {"youtube.com", "x.com"}
    assert not validate_media_url("https://www.youtube.com/watch?v=abc", allowed)[0]
    assert not validate_media_url("https://x.com/user/status/123", allowed)[0]


def test_allows_official_domains_and_explicit_allowlist():
    assert validate_media_url("https://www.canada.ca/media/photo.jpg")[0]
    assert validate_media_url("https://media.example.org/video.mp4", {"example.org"})[0]


def test_rejects_unapproved_publisher_domain():
    assert not validate_media_url("https://www.reuters.com/world/story.jpg")[0]


def test_rejects_private_ip_and_local_hostnames():
    assert not validate_media_url("https://127.0.0.1/file.jpg", {"127.0.0.1"})[0]
    assert not validate_media_url("https://media.local/file.jpg", {"media.local"})[0]
