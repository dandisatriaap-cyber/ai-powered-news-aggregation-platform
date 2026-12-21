from __future__ import annotations

from pathlib import Path

import streamlit as st

from src.database import init_db, list_articles, article_count
from src.ingest import refresh_all_feeds
from src.intelligence import analyze_news, analyze_sector_impact, build_watchlist
from src.summarizer import summarize_text
from src.media_library import search_commons_media, search_youtube_videos, download_commons_batch
from src.multisource_search import search_global_news, search_x_posts, expand_news_query

st.set_page_config(page_title="NewsScope | Global Affairs Intelligence", page_icon="🌐", layout="wide")

# ── NewsScope visual system ────────────────────────────────────────────────
st.markdown("""
<style>
:root {
  --ns-bg: #0b1220; --ns-panel: #111c2e; --ns-panel-2: #152238;
  --ns-border: rgba(148, 163, 184, .16); --ns-text: #e8eef8;
  --ns-muted: #91a1b8; --ns-cyan: #42d6d0; --ns-blue: #5b9cff;
}
.stApp { background: radial-gradient(ellipse at 55% -15%, #1b3150 0%, #0b1220 48%); color: var(--ns-text); }
[data-testid="stHeader"] { background: rgba(11,18,32,.82); }
[data-testid="stToolbar"] { right: 1rem; }
.block-container { max-width: 1580px; padding-top: 2.1rem; padding-bottom: 4rem; }
[data-testid="stSidebar"] { background: linear-gradient(180deg,#101c2e 0%,#0c1524 100%); border-right: 1px solid var(--ns-border); }
[data-testid="stSidebar"] > div:first-child { padding-top: 1.8rem; }
[data-testid="stSidebar"] h2, [data-testid="stSidebar"] h3 { color: #f2f6fc; letter-spacing: -.02em; }
[data-testid="stSidebar"] label, [data-testid="stSidebar"] p { color: #b4c1d4; }
h1,h2,h3 { letter-spacing: -.035em; color: #f4f7fc; }
h1 { font-weight: 760 !important; }
p, li { color: #c1ccdc; }
small, [data-testid="stCaptionContainer"] { color: var(--ns-muted) !important; }
div[data-testid="stMetric"] { background: linear-gradient(145deg,rgba(22,38,61,.96),rgba(16,28,45,.96)); border: 1px solid var(--ns-border); border-radius: 16px; padding: 17px 20px; box-shadow: 0 10px 30px rgba(0,0,0,.12); }
[data-testid="stMetricLabel"] { color: #9eafc5 !important; font-size: .78rem !important; text-transform: uppercase; letter-spacing: .09em; }
[data-testid="stMetricValue"] { color: #f4f8ff !important; font-weight: 750; }
[data-testid="stTabs"] [data-baseweb="tab-list"] { gap: 8px; border-bottom: 1px solid var(--ns-border); }
[data-testid="stTabs"] button[role="tab"] { background: transparent; border-radius: 10px 10px 0 0; padding: 12px 15px; color: #9eafc5; font-weight: 600; }
[data-testid="stTabs"] button[role="tab"][aria-selected="true"] { color: #6ee7df; border-bottom: 2px solid #42d6d0; background: rgba(66,214,208,.07); }
.stButton > button, .stLinkButton > a, [data-testid="stDownloadButton"] button { border-radius: 10px; border: 1px solid rgba(91,156,255,.35); font-weight: 650; transition: all .18s ease; }
.stButton > button[kind="primary"] { background: linear-gradient(100deg,#167e91,#286ac2); border: 0; color: white; box-shadow: 0 7px 20px rgba(26,126,163,.2); }
.stButton > button:hover, .stLinkButton > a:hover { border-color: #42d6d0; transform: translateY(-1px); }
input, textarea, [data-baseweb="select"] > div { border-radius: 10px !important; }
[data-testid="stVerticalBlockBorderWrapper"] { border-color: var(--ns-border) !important; border-radius: 14px !important; background: rgba(17,28,46,.62); }
[data-testid="stExpander"] { border: 1px solid var(--ns-border); border-radius: 12px; background: rgba(17,28,46,.45); }
hr { border-color: var(--ns-border) !important; }
.ns-hero { position: relative; overflow: hidden; padding: 27px 30px 25px; margin: 0 0 22px; border: 1px solid rgba(117,160,210,.2); border-radius: 20px; background: linear-gradient(112deg,rgba(22,44,70,.98),rgba(15,29,48,.93) 62%,rgba(20,54,70,.88)); box-shadow: 0 18px 55px rgba(0,0,0,.18); }
.ns-hero:after { content:""; position:absolute; width:280px; height:280px; right:-85px; top:-145px; border:1px solid rgba(66,214,208,.18); border-radius:50%; box-shadow:0 0 0 28px rgba(66,214,208,.025),0 0 0 58px rgba(66,214,208,.02); }
.ns-kicker { color:#70e1dc; font-size:.72rem; font-weight:750; letter-spacing:.16em; text-transform:uppercase; margin-bottom:10px; }
.ns-title { color:#f7faff; font-size:2.45rem; line-height:1.08; font-weight:800; letter-spacing:-.055em; margin:0; }
.ns-subtitle { color:#b5c6da; font-size:.98rem; margin-top:10px; max-width:900px; line-height:1.6; }
.ns-status { display:inline-flex; align-items:center; gap:8px; color:#b9d5df; font-size:.75rem; border:1px solid rgba(66,214,208,.25); background:rgba(66,214,208,.08); border-radius:999px; padding:6px 11px; margin-top:17px; }
.ns-dot { width:7px; height:7px; background:#42d6d0; border-radius:50%; box-shadow:0 0 10px #42d6d0; }
.ns-section-kicker { color:#6edbd6; font-size:.7rem; font-weight:750; letter-spacing:.14em; text-transform:uppercase; margin-bottom:4px; }
@media (max-width: 800px) { .block-container { padding:1rem 1rem 3rem; } .ns-hero {padding:22px;} .ns-title {font-size:1.9rem;} }
</style>
""", unsafe_allow_html=True)

init_db()

st.markdown("""
<div class="ns-hero">
  <div class="ns-kicker">Global Affairs · Economics · Strategic Intelligence</div>
  <div class="ns-title">NewsScope <span style="color:#66d9d3">/</span> Intelligence</div>
  <div class="ns-subtitle">A unified intelligence workspace for tracking Canada–US relations, global trade, geopolitical developments, conflict, macroeconomic signals and strategic industries.</div>
  <div class="ns-status"><span class="ns-dot"></span> Research workspace <span style="opacity:.55">·</span> Source-first analysis</div>
</div>
""", unsafe_allow_html=True)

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
a, b, c = st.columns(3, gap="medium")
a.metric("Articles in library", total, help="Articles stored in your local NewsScope database")
b.metric("Active publisher scope", "All sources" if source == "All sources" else source)
c.metric("Intelligence modules", "03", help="AI analysis, sector impact and geopolitical monitoring")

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


    st.divider()
    st.subheader("🌐 Multi-Source Search")
    st.write(
        "Search news publishers worldwide and public X posts from one place. "
        "Results preserve original source links; publisher and social-platform media are not copied."
    )
    multi_query = st.text_input(
        "Specific topic / event",
        value="Canada farmers US",
        key="multi_source_query",
        help="Use concrete entities and sectors, e.g. Canada farmers US, Canadian dairy tariffs, Alberta beef exports, CUSMA agriculture.",
    )
    range_col, count_col = st.columns(2)
    with range_col:
        news_range = st.selectbox("News date range", ["7d", "30d", "90d"], index=1, key="multi_news_range")
    with count_col:
        result_limit = st.slider("Results per source", 10, 50, 25, 5, key="multi_result_limit")
    if st.button("Search news + X + media references", type="primary", key="run_multisource_search"):
        st.session_state["multi_news_results"] = []
        st.session_state["multi_x_results"] = []
        st.session_state["multi_commons_results"] = []
        st.session_state["multi_search_errors"] = []
        try:
            st.session_state["multi_news_results"] = search_global_news(multi_query, result_limit, news_range)
        except Exception as exc:
            st.session_state["multi_search_errors"].append(f"GDELT/news: {exc}")
        try:
            st.session_state["multi_x_results"] = search_x_posts(multi_query, result_limit, "all")
        except Exception as exc:
            st.session_state["multi_search_errors"].append(f"X: {exc}")
        # Commons often indexes captions/titles better with several sector-specific variants.
        commons_queries = [multi_query]
        lowered = multi_query.lower()
        if "farmer" in lowered or "agriculture" in lowered:
            commons_queries.extend(["Canadian agriculture", "Canadian farmers", "Canada farming"])
        commons_seen = set()
        for commons_query in commons_queries:
            try:
                for row in search_commons_media(commons_query, "image", min(result_limit, 40)):
                    if row["page_url"] not in commons_seen:
                        st.session_state["multi_commons_results"].append(row)
                        commons_seen.add(row["page_url"])
            except Exception as exc:
                st.session_state["multi_search_errors"].append(f"Wikimedia Commons ({commons_query}): {exc}")
    expanded = expand_news_query(multi_query)
    st.caption(f"Search expansion used for news indexing: {expanded}")
    for err in st.session_state.get("multi_search_errors", []):
        st.warning(err)
    news_results = st.session_state.get("multi_news_results", [])
    x_results = st.session_state.get("multi_x_results", [])
    commons_results = st.session_state.get("multi_commons_results", [])
    if news_results or x_results or commons_results:
        st.markdown(
            f"**Found:** {len(news_results)} news articles · {len(x_results)} X posts · "
            f"{len(commons_results)} eligible Commons images"
        )
    if news_results:
        with st.expander(f"📰 News publishers ({len(news_results)})", expanded=True):
            for item in news_results:
                with st.container(border=True):
                    st.markdown(f"**{item['title']}**")
                    st.caption(f"{item['publisher']} · {item['published_at']} · {item['source_country']} · {item['language']}")
                    st.link_button("Open original article ↗", item["url"], key="multi_news_" + str(abs(hash(item["url"]))))
                    if item.get("image_url"):
                        st.caption("Publisher article image reference (not downloaded; reuse rights must be checked).")
                        st.image(item["image_url"], width=260)
    if x_results:
        with st.expander(f"𝕏 Public posts ({len(x_results)})", expanded=True):
            for item in x_results:
                with st.container(border=True):
                    st.write(item["title"])
                    st.caption(f"{item['author_name']} {item['publisher']} · {item['published_at']} · {item['media_types'] or 'No attached media metadata'}")
                    st.link_button("Open original X post ↗", item["url"], key="multi_x_" + str(abs(hash(item["url"]))))
                    if item.get("preview_image"):
                        st.image(item["preview_image"], width=220)
    if commons_results:
        with st.expander(f"🖼️ Reusable Commons images ({len(commons_results)})", expanded=True):
            labels = {
                f"{i+1}. {item['title']} · {item['license']}": i
                for i, item in enumerate(commons_results)
            }
            selected_multi_images = st.multiselect(
                "Select eligible images for batch download",
                list(labels.keys()),
                key="multi_selected_commons",
            )
            for item in commons_results[:15]:
                st.markdown(f"- **{item['title']}** · {item['license']} · [license/source]({item['page_url']})")
            if selected_multi_images and st.button("Download selected Commons images + attribution", key="multi_download_commons"):
                selected_items = [commons_results[labels[label]] for label in selected_multi_images]
                try:
                    archive_path = download_commons_batch(selected_items)
                    with open(archive_path, "rb") as archive_file:
                        st.download_button(
                            "Download media ZIP + attribution manifest",
                            data=archive_file.read(),
                            file_name=Path(archive_path).name,
                            mime="application/zip",
                            key="multi_download_commons_zip",
                        )
                except Exception as exc:
                    st.error(f"Commons batch download failed: {exc}")
    if not (news_results or x_results or commons_results) and not st.session_state.get("multi_search_errors"):
        st.caption("Enter a topic and run the multi-source search to see results.")
    st.info(
        "Source boundaries: GDELT returns publisher article links and image references, not permission to reuse publisher media. "
        "X search returns public-post metadata and original links; attached media is not bulk-downloaded. "
        "Only eligible Wikimedia Commons assets are currently downloadable with attribution manifests. "
        "X search requires X_BEARER_TOKEN; YouTube metadata search remains in the section above."
    )


    st.divider()
    st.subheader("⬇️ Rights-Cleared Bulk Downloader")
    st.write(
        "Download a batch of image or video URLs from supported, explicitly approved domains. "
        "This tool is for media you own, have licensed, or have permission to download."
    )
    st.caption(
        "YouTube and X URLs are deliberately blocked in this downloader. Search results from those "
        "platforms remain metadata/preview/original links only. Publisher URLs are blocked by default."
    )
    download_type = st.radio(
        "Media type",
        ["image", "video"],
        horizontal=True,
        key="approved_media_type",
    )
    download_urls = st.text_area(
        "Source URLs (one URL per line)",
        height=130,
        placeholder="https://www.canada.ca/.../licensed-photo.jpg\\nhttps://www.canada.ca/.../licensed-video.mp4",
        key="approved_media_urls",
    )
    rights_confirmed = st.checkbox(
        "I confirm that I own these files or have checked the license/terms and have permission to download them.",
        key="approved_media_rights",
    )
    if st.button("Start approved bulk download", type="primary", key="run_approved_bulk_download"):
        try:
            from src.media_downloader import download_approved_batch, parse_media_urls
            urls = parse_media_urls(download_urls)
            with st.spinner(f"Downloading approved {download_type} batch..."):
                archive_path = download_approved_batch(urls, download_type, rights_confirmed)
            st.session_state["approved_media_archive"] = archive_path
            st.success(f"Batch package created: {Path(archive_path).name}")
        except Exception as exc:
            st.error(f"Bulk download could not be completed: {exc}")
    approved_archive = st.session_state.get("approved_media_archive")
    if approved_archive and Path(approved_archive).exists():
        with open(approved_archive, "rb") as archive_file:
            st.download_button(
                "Download media ZIP + source manifest",
                data=archive_file.read(),
                file_name=Path(approved_archive).name,
                mime="application/zip",
                key="approved_media_zip_download",
            )
    st.caption(
        "Install tools with: python -m pip install gallery-dl yt-dlp. "
        "By default, only official government/institutional domains are accepted "
        "(.gov, .gc.ca, .canada.ca, .europa.eu, .nato.int, .un.org and .gov.uk/.gov.au). "
        "Other domains require an explicit NEWSCOPE_MEDIA_ALLOWED_DOMAINS allowlist entry."
    )

    st.divider()
    st.subheader("🖼️ Extract images referenced by news articles")
    if news_results:
        article_options = {
            f"{i + 1}. {item['title'][:100]} — {item['publisher']}": item
            for i, item in enumerate(news_results[:30])
        }
        selected_article_media = st.selectbox(
            "Choose a news article to inspect for image references",
            list(article_options.keys()),
            key="article_media_choice",
        )
        if st.button("Extract article image references", key="extract_article_images"):
            try:
                from src.article_media import extract_article_media
                with st.spinner("Reading article metadata and image references..."):
                    st.session_state["article_media_extracted"] = extract_article_media(
                        article_options[selected_article_media]["url"]
                    )
                st.session_state["article_media_error"] = None
            except Exception as exc:
                st.session_state["article_media_error"] = str(exc)
        if st.session_state.get("article_media_error"):
            st.warning(st.session_state["article_media_error"])
        extracted = st.session_state.get("article_media_extracted")
        if extracted:
            st.caption(
                f"{extracted.get('title') or 'Article'} · "
                f"{', '.join(extracted.get('authors', [])) or 'Author unavailable'} · "
                f"{extracted.get('publish_date') or 'Date unavailable'}"
            )
            for image_url in extracted.get("images", []):
                st.markdown(f"- [Open image reference]({image_url})")
            st.info(extracted.get("note", "Check reuse rights before downloading."))
    else:
        st.caption("Run Multi-Source Search first to inspect images referenced by a news article.")

