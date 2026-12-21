from __future__ import annotations

from pathlib import Path

import streamlit as st

from src.database import init_db, list_articles, article_count
from src.ingest import refresh_all_feeds
from src.intelligence import analyze_news, analyze_sector_impact, build_watchlist
from src.summarizer import summarize_text
from src.media_library import search_commons_media, search_youtube_videos, download_commons_batch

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
        "All topics", "Canada-US Relations", "Trade & Supply Chains",
        "Geopolitics & Diplomacy", "War & Defense", "Macroeconomy",
        "Global Economy & Business", "Energy & Resources",
        "Technology & Industry", "Finance & Banking", "Agriculture & Food",
        "Climate & Environment", "Other",
    ]
    category = st.selectbox("Topic / sector", categories)
    st.caption("Articles link to original publishers. News media is not copied or rehosted.")

total = article_count()
a, b, c = st.columns(3)
a.metric("Articles stored", total)
b.metric("Publisher filter", "All" if source == "All sources" else source)
c.metric("Intelligence modules", "3")

articles = list_articles(
    query=query or None,
    publisher=None if source == "All sources" else source,
    category=None if category == "All topics" else category,
    limit=100,
)
all_articles = list_articles(limit=500)

tab_news, tab_analysis, tab_impact, tab_monitor, tab_media = st.tabs([
    "📰 News feed", "🧠 AI News Analysis", "🏭 Cross-Sector Impact", "📡 Geopolitical Monitor", "🎞️ Media Library"
])

with tab_news:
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
                with st.expander("Quick summary"):
                    if st.button("Generate summary", key=f"summary_{article['id']}"):
                        with st.spinner("Preparing summary..."):
                            st.write(summarize_text(article.get("summary") or article["title"]))
                    st.caption("Summaries are assistive. Verify claims against the original article.")

with tab_analysis:
    st.subheader("AI News Analysis")
    st.write("Break down a story into its summary, actors, interests, key developments, implications and uncertainties.")
    if not all_articles:
        st.info("Fetch news first to enable article analysis.")
    else:
        selected = st.selectbox(
            "Choose an article",
            all_articles,
            format_func=lambda x: f"{x['title']} — {x['publisher']}",
            key="analysis_article",
        )
        st.caption(f"Source: {selected['publisher']} · {selected['published_at'] or 'Date unavailable'}")
        st.link_button("Open original article ↗", selected["url"])
        if st.button("Analyze selected story", type="primary", key="run_news_analysis"):
            with st.spinner("Analyzing the available headline and RSS excerpt..."):
                st.session_state["news_analysis_result"] = analyze_news(
                    selected["title"], selected.get("summary") or ""
                )
        result = st.session_state.get("news_analysis_result")
        if result:
            st.info(f"Analysis mode: {result.get('mode', 'AI-assisted / fallback')} · Confidence: {result.get('confidence', 'Not rated')}")
            st.markdown("**Executive summary**")
            st.write(result.get("summary", "No summary returned."))
            for key, heading in [
                ("actors", "Actors involved"),
                ("interests", "Possible interests"),
                ("developments", "Key developments"),
                ("implications", "Potential implications"),
                ("uncertainties", "Uncertainties and information gaps"),
            ]:
                values = result.get(key, [])
                if values:
                    st.markdown(f"**{heading}**")
                    for item in values:
                        st.markdown(f"- {item}")
            st.caption("The model only sees the headline and RSS excerpt, not necessarily the full article. Verify every material claim against original reporting.")

with tab_impact:
    st.subheader("Cross-Sector Impact Analysis")
    st.write("Explore how a geopolitical or economic event could transmit through industries and macroeconomic channels.")
    topic = st.text_area(
        "Describe the event or scenario",
        value="A deterioration in Canada-US trade relations, including new tariffs and uncertainty around CUSMA.",
        height=100,
        key="impact_topic",
    )
    impact_articles = all_articles
    if st.button("Analyze sector exposure", type="primary", key="run_impact"):
        with st.spinner("Mapping potential sector and macroeconomic transmission channels..."):
            st.session_state["impact_result"] = analyze_sector_impact(topic, impact_articles)
    impact = st.session_state.get("impact_result")
    if impact:
        st.caption(f"Analysis mode: {impact.get('mode', 'Unknown')}")
        st.markdown("**Event overview**")
        st.write(impact.get("event_overview", ""))
        for key, heading in [
            ("direct_channels", "Direct transmission channels"),
            ("macro_channels", "Macroeconomic channels"),
            ("watch_indicators", "Indicators to monitor"),
            ("caveats", "Limitations and caveats"),
        ]:
            values = impact.get(key, [])
            if values:
                st.markdown(f"**{heading}**")
                for item in values:
                    st.markdown(f"- {item}")
        sector_rows = impact.get("sector_impacts", [])
        if sector_rows:
            st.markdown("**Potential sector exposure**")
            for item in sector_rows:
                with st.container(border=True):
                    st.markdown(f"**{item.get('sector', 'Sector')}** · {item.get('direction', 'Unclear')} · {item.get('time_horizon', 'Unspecified')}")
                    st.write(item.get("mechanism", ""))
                    if item.get("evidence"):
                        st.caption(f"Signals/evidence: {item['evidence']}")

with tab_monitor:
    st.subheader("Geopolitical & Macroeconomic Monitor")
    st.write("A lightweight watchlist that scans the articles currently stored in your local NewsScope database.")
    watchlist = build_watchlist(all_articles)
    cols = st.columns(3)
    for i, item in enumerate(watchlist):
        with cols[i % 3]:
            with st.container(border=True):
                st.markdown(f"**{item['topic']}**")
                st.metric("Matching articles", item["count"])
                if item["latest"]:
                    st.caption(f"Latest match: {item['latest']['title'][:105]}")
                    st.link_button("Open latest ↗", item["latest"]["url"], key=f"monitor_{i}")
                else:
                    st.caption("No matching stories in the stored dataset yet.")
    st.caption("Counts reflect keyword matches in the latest 500 locally stored articles, not a complete real-time event feed. Fetch news regularly to refresh the monitor.")


with tab_media:
    st.subheader("Media Research & Bulk Downloader")
    st.write("Find relevant images and video files with source and license metadata. Bulk downloads are restricted to eligible openly licensed Wikimedia Commons files.")
    media_query = st.text_input(
        "Media search topic",
        value=query or "Canada US trade summit",
        key="media_search_query",
        help="Try topics such as Canada US tariff, NATO summit, Ukraine reconstruction, oil pipeline, or central bank.",
    )
    media_col1, media_col2 = st.columns(2)
    with media_col1:
        if st.button("Search licensed images", type="primary", key="search_commons_images"):
            with st.spinner("Searching Wikimedia Commons..."):
                try:
                    st.session_state["commons_images"] = search_commons_media(media_query, "image", 40)
                    st.session_state["commons_image_error"] = None
                except Exception as exc:
                    st.session_state["commons_image_error"] = str(exc)
        if st.session_state.get("commons_image_error"):
            st.error(st.session_state["commons_image_error"])
        image_rows = st.session_state.get("commons_images", [])
        if image_rows:
            st.success(f"{len(image_rows)} eligible image candidates found.")
            image_labels = {
                f"{i+1}. {item['title']} | {item['license']} | {item.get('artist','')[:45]}": i
                for i, item in enumerate(image_rows)
            }
            chosen_labels = st.multiselect(
                "Select images for batch download",
                list(image_labels.keys()),
                key="selected_commons_images",
            )
            for label, idx in list(image_labels.items())[:12]:
                item = image_rows[idx]
                st.markdown(f"- **{item['title']}** · {item['license']} · [source page]({item['page_url']})")
            if chosen_labels and st.button("Download selected images + attribution", key="download_commons_images"):
                chosen = [image_rows[image_labels[label]] for label in chosen_labels]
                try:
                    archive = download_commons_batch(chosen)
                    with open(archive, "rb") as handle:
                        st.download_button(
                            "Download ZIP with media and source manifest",
                            data=handle.read(),
                            file_name=Path(archive).name,
                            mime="application/zip",
                            key="download_images_zip",
                        )
                except Exception as exc:
                    st.error(f"Batch download failed: {exc}")
        else:
            st.caption("Search for images to see candidates.")
    with media_col2:
        if st.button("Search Commons video files", key="search_commons_videos"):
            with st.spinner("Searching Wikimedia Commons video files..."):
                try:
                    st.session_state["commons_videos"] = search_commons_media(media_query, "video", 40)
                    st.session_state["commons_video_error"] = None
                except Exception as exc:
                    st.session_state["commons_video_error"] = str(exc)
        if st.session_state.get("commons_video_error"):
            st.error(st.session_state["commons_video_error"])
        video_rows = st.session_state.get("commons_videos", [])
        if video_rows:
            st.success(f"{len(video_rows)} eligible video candidates found.")
            video_labels = {
                f"{i+1}. {item['title']} | {item['license']}": i
                for i, item in enumerate(video_rows)
            }
            chosen_video_labels = st.multiselect(
                "Select videos for batch download",
                list(video_labels.keys()),
                key="selected_commons_videos",
            )
            for item in video_rows[:12]:
                st.markdown(f"- **{item['title']}** · {item['license']} · [source page]({item['page_url']})")
            if chosen_video_labels and st.button("Download selected videos + attribution", key="download_commons_videos"):
                chosen = [video_rows[video_labels[label]] for label in chosen_video_labels]
                try:
                    archive = download_commons_batch(chosen)
                    with open(archive, "rb") as handle:
                        st.download_button(
                            "Download ZIP with videos and source manifest",
                            data=handle.read(),
                            file_name=archive.split("/")[-1].split("\\\\")[-1],
                            mime="application/zip",
                            key="download_videos_zip",
                        )
                except Exception as exc:
                    st.error(f"Batch download failed: {exc}")
        else:
            st.caption("Search for openly licensed video files to see candidates.")

    st.divider()
    st.markdown("**Government and institutional YouTube channels**")
    st.write("Search official-channel video metadata and open the original YouTube video. NewsScope does not download YouTube audiovisual files.")
    yt_query = st.text_input(
        "YouTube search",
        value="Canada government trade policy",
        key="youtube_media_query",
    )
    if st.button("Find YouTube videos", key="search_youtube_media"):
        try:
            st.session_state["youtube_results"] = search_youtube_videos(yt_query, 15)
            st.session_state["youtube_error"] = None
        except Exception as exc:
            st.session_state["youtube_error"] = str(exc)
    if st.session_state.get("youtube_error"):
        st.warning(st.session_state["youtube_error"])
        st.caption("Set YOUTUBE_API_KEY in your environment to enable YouTube Data API search.")
    for item in st.session_state.get("youtube_results", []):
        with st.container(border=True):
            st.markdown(f"**{item['title']}**")
            st.caption(f"{item['channel']} · {item['published_at']}")
            st.write(item["description"])
            st.link_button("Watch on YouTube ↗", item["url"])

    st.info(
        "Copyright guardrails: publisher news photos/videos are not automatically copied. "
        "YouTube results are links/metadata only. Commons downloads are limited to recognized "
        "CC0, Public Domain, CC BY and CC BY-SA licenses; verify each file's license and attribution "
        "before reuse. Other government media portals can be added as separate adapters after their "
        "download and reuse terms are checked."
    )
