from src.multisource_search import expand_news_query, search_global_news, search_x_posts


def test_expand_farmers_query_adds_agriculture_synonyms():
    expanded = expand_news_query("Canada farmers US")
    assert "Canada" in expanded
    assert "agriculture" in expanded
    assert "farmers" in expanded
    assert "United States" in expanded


def test_expand_dairy_query_adds_sector_terms():
    expanded = expand_news_query("Canadian dairy tariffs")
    assert "dairy farmers" in expanded
    assert "milk" in expanded
    assert "tariffs" in expanded


def test_empty_news_query_returns_empty_without_request():
    assert search_global_news("   ") == []


def test_empty_x_query_returns_empty_without_token(monkeypatch):
    monkeypatch.delenv("X_BEARER_TOKEN", raising=False)
    assert search_x_posts("   ") == []
