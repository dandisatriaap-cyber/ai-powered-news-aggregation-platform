from __future__ import annotations
import sqlite3
from pathlib import Path
from typing import Any

DB_PATH = Path(__file__).resolve().parents[1] / "data" / "newsscope.db"

def connect() -> sqlite3.Connection:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    con = sqlite3.connect(DB_PATH)
    con.row_factory = sqlite3.Row
    return con

def init_db() -> None:
    with connect() as con:
        con.execute("""
            CREATE TABLE IF NOT EXISTS articles (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                publisher TEXT NOT NULL,
                published_at TEXT,
                url TEXT NOT NULL UNIQUE,
                summary TEXT,
                category TEXT NOT NULL DEFAULT 'Other',
                fetched_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            )
        """)
        con.execute("CREATE INDEX IF NOT EXISTS idx_articles_published ON articles(published_at)")
        con.execute("CREATE INDEX IF NOT EXISTS idx_articles_publisher ON articles(publisher)")

def save_article(article: dict[str, Any]) -> bool:
    with connect() as con:
        cur = con.execute("""INSERT OR IGNORE INTO articles
            (title, publisher, published_at, url, summary, category)
            VALUES (?, ?, ?, ?, ?, ?)""",
            (article["title"], article["publisher"], article.get("published_at"),
             article["url"], article.get("summary"), article.get("category", "Other")))
        return cur.rowcount == 1

def list_articles(query: str | None = None, publisher: str | None = None,
                  category: str | None = None, limit: int = 100,
                  distinct: str | None = None) -> list[Any]:
    with connect() as con:
        if distinct == "publishers":
            return [r["publisher"] for r in con.execute(
                "SELECT DISTINCT publisher FROM articles ORDER BY publisher").fetchall()]
        sql = "SELECT * FROM articles WHERE 1=1"
        params: list[Any] = []
        if query:
            sql += " AND (title LIKE ? OR summary LIKE ? OR publisher LIKE ?)"
            term = f"%{query}%"
            params.extend([term, term, term])
        if publisher:
            sql += " AND publisher = ?"
            params.append(publisher)
        if category:
            sql += " AND category = ?"
            params.append(category)
        sql += " ORDER BY COALESCE(published_at, fetched_at) DESC LIMIT ?"
        params.append(limit)
        return [dict(r) for r in con.execute(sql, params).fetchall()]

def article_count() -> int:
    with connect() as con:
        return int(con.execute("SELECT COUNT(*) FROM articles").fetchone()[0])
