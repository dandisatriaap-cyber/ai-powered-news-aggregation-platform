from src.article_media import extract_article_media


def test_rejects_non_web_article_urls():
    try:
        extract_article_media("file:///etc/passwd")
    except ValueError:
        pass
    else:
        raise AssertionError("Expected invalid article URL to be rejected")


def test_rejects_loopback_article_urls():
    try:
        extract_article_media("http://127.0.0.1/private")
    except ValueError:
        pass
    else:
        raise AssertionError("Expected loopback URL to be rejected")
