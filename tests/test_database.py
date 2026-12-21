from src.database import init_db, save_article, list_articles, article_count


def test_database_insert_and_deduplicate(tmp_path, monkeypatch):
    import src.database as database
    monkeypatch.setattr(database, "DB_PATH", tmp_path / "test.db")
    init_db()
    article = {
        "title": "Example headline",
        "publisher": "Example News",
        "published_at": "2026-12-21T10:00:00+00:00",
        "url": "https://example.com/story",
        "summary": "An example summary.",
        "category": "World",
    }
    assert save_article(article) is True
    assert save_article(article) is False
    assert article_count() == 1
    assert list_articles(query="Example")[0]["publisher"] == "Example News"
