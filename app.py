from __future__ import annotations

import streamlit as st

from src.database import init_db, list_articles, article_count
from src.ingest import refresh_all_feeds
from src.summarizer import summarize_text

st.set_page_config(page_title="NewsScope | Global Affairs Intelligence", page_icon="🌐", layout="wide")
init_db()

st.title("🌐 NewsScope")
st.caption(
    "Global affairs and economic intelligence: Canada-US relations, trade, "
    "geopolitics, conflict, macroeconomics and strategic industries."
)

with st.sidebar:
    st.header("News controls")
    if st.button("↻ Fetch latest news", type="primary", use_container_width=True):
        with st.spinner("Fetching configured international and economic news feeds..."):
            result = refresh_all_feeds()
        st.success(f"Added {result['added']} new articles. {result['skipped']} duplicates skipped.")
        if result["errors"]:
            with st.expander("Feed warnings"):
                for error in result["errors"]:
                    st.warning(error)

    st.divider()
    query = st.text_input("Search coverage", placeholder="e.g. Canada tariffs, Ukraine, inflation...")
    sources = ["All sources"] + list_articles(distinct="publishers")
    source = st.selectbox("Publisher", sources)
    categories = [
        "All topics",
        "Canada-US Relations",
        "Trade & Supply Chains",
        "Geopolitics & Diplomacy",
        "War & Defense",
        "Macroeconomy",
        "Global Economy & Business",
        "Energy & Resources",
        "Technology & Industry",
        "Finance & Banking",
        "Agriculture & Food",
        "Climate & Environment",
        "Other",
    ]
    category = st.selectbox("Topic / sector", categories)
    st.caption("Articles link to original publishers. News media is not copied or rehosted.")

total = article_count()
a, b, c = st.columns(3)
a.metric("Articles stored", total)
b.metric("Publisher filter", "All" if source == "All sources" else source)
c.metric("Coverage focus", "Global affairs + economy")

articles = list_articles(
    query=query or None,
    publisher=None if source == "All sources" else source,
    category=None if category == "All topics" else category,
    limit=100,
)

st.subheader("Latest coverage")
if not articles:
    st.info("No articles found yet. Click Fetch latest news in the sidebar.")
else:
    for article in articles:
        with st.container(border=True):
            left, right = st.columns([5, 1])
            with left:
                st.markdown(f"**{article['title']}**")
                st.caption(
                    f"{article['publisher']} · "
                    f"{article['published_at'] or 'Date unavailable'} · "
                    f"{article['category']}"
                )
            with right:
                st.link_button("Read original ↗", article["url"], use_container_width=True)
            if article.get("summary"):
                st.write(article["summary"][:650] + ("..." if len(article["summary"]) > 650 else ""))
            with st.expander("Research tools"):
                if st.button("Generate summary", key=f"summary_{article['id']}"):
                    with st.spinner("Preparing summary..."):
                        st.write(summarize_text(article.get("summary") or article["title"]))
                st.caption("AI summaries are assistive. Verify claims against the original article.")
