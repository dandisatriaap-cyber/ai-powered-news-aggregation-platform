# NewsScope — Global Affairs & Economic Intelligence

NewsScope is a source-first news research dashboard focused on international relations, geopolitical risk and the global economy. Its initial coverage priorities are Canada-US relations, trade policy, Russia-Ukraine and European security, macroeconomics, financial markets, and strategic sectors.

## Coverage priorities
- **Canada-US relations:** tariffs, CUSMA/USMCA, border policy, bilateral diplomacy, cross-border industries and supply chains.
- **Trade and supply chains:** trade agreements, protectionism, sanctions, imports/exports, logistics and industrial policy.
- **Geopolitics and security:** Russia-Ukraine, European security, NATO, diplomacy, sanctions and major-power relations.
- **Macroeconomy:** inflation, GDP, interest rates, central-bank decisions, employment, fiscal policy and public debt.
- **Strategic sectors:** energy, critical minerals, manufacturing, automotive, technology, banking, agriculture and climate.

## Features
- Curated RSS ingestion from Canadian, international and institutional sources
- SQLite persistence and URL-based duplicate prevention
- Keyword-based topic classification across policy and economic sectors
- Search by headline, publisher or feed excerpt
- Publisher and topic filters
- Optional OpenAI-compatible AI-assisted summaries and structured story analysis (actors, interests, developments, implications, uncertainties)
- Cross-sector impact analysis covering energy, automotive, manufacturing, technology, agriculture, finance, mining, defense, consumer sectors and construction
- Geopolitical watchlist for Canada-US trade/CUSMA, Russia-Ukraine, Russia-Europe, macroeconomy, energy security and China-US competition
- Multi-source Media Research workspace: global publisher-news search through GDELT, recent public X post search, Commons image/video discovery and license-filtered batch ZIP downloads
- Per-file JSON attribution sidecars and a CSV provenance manifest for downloaded Commons media
- YouTube Data API metadata search for government/institutional videos (watch links only; no audiovisual downloads)
- Query expansion for common sector terms such as farmers/agriculture, dairy, beef, wheat, trade and US/United States
- Source-first reading: each item links to its original publisher

## Run locally
Requires Python 3.10 or newer.

```bash
git clone https://github.com/dandisatriaap-cyber/ai-powered-news-aggregation-platform.git
cd ai-powered-news-aggregation-platform
python -m venv .venv
# Windows PowerShell
.venv\Scripts\Activate.ps1
# macOS/Linux
source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

Open the local URL printed by Streamlit (usually http://localhost:8501), then click **Fetch latest news**.

## Optional AI summaries
RSS ingestion and extractive summaries work without an API key. To enable model-generated summaries, set these environment variables before starting Streamlit. Never commit credentials.

PowerShell example:
```powershell
$env:OPENAI_API_KEY="your-api-key"
$env:OPENAI_MODEL="gpt-4o-mini"
streamlit run app.py
```

For an OpenAI-compatible provider, optionally set OPENAI_BASE_URL.

## Media research and bulk downloads

The Media Library tab can search Wikimedia Commons for images and video files. Batch downloads are restricted to files whose machine-readable license label matches CC0, Public Domain, CC BY or CC BY-SA variants supported by the allowlist. Each ZIP contains the media files, per-file attribution JSON and an attribution CSV manifest.

YouTube search is metadata/link-only. Set a YouTube Data API key before launching Streamlit:

PowerShell:
```powershell
$env:YOUTUBE_API_KEY="your-youtube-data-api-key"
streamlit run app.py
```

YouTube videos are opened on YouTube; NewsScope does not download or cache YouTube audiovisual files. Publisher news media and government-website files are not bulk-downloaded unless an approved license/permission is available. Some government portals contain third-party material, so government ownership alone is not treated as proof of reuse rights.

Downloaded files are written under `data/media/` and excluded from Git commits. Review each file's license page and attribution before publishing or redistributing it.

## Multi-source search and API keys

The Media Library's Multi-Source Search combines:
- **GDELT** for indexed publisher articles across news sites. It returns article URLs and publisher-provided image references; it does not grant permission to reuse those images. Search window can be 7, 30 or 90 days.
- **X API v2 Recent Search** for public posts, including posts with images/videos. It searches the most recent 7 days only. Set X_BEARER_TOKEN from an approved X Developer app. Search results are post text/metadata and original links; attached media is not bulk-downloaded.
- **Wikimedia Commons** for images that pass the configured license allowlist. These are the only media files currently supported by the batch downloader.
- **YouTube Data API** for video metadata and watch links only.

PowerShell (set keys in the same terminal before starting Streamlit):
```powershell
$env:X_BEARER_TOKEN="your-x-api-bearer-token"
$env:YOUTUBE_API_KEY="your-youtube-data-api-key"
streamlit run app.py
```

For a useful agriculture search, try Canada farmers US, Canadian dairy tariffs, Alberta beef exports United States, or Canada US wheat trade. Query expansion adds related terms to the GDELT news search. It is a transparent keyword expansion, not semantic AI search; results still depend on each source's index and API access.

X API access and pricing/limits depend on the developer plan. Recent Search covers only the previous seven days; full-archive search is a separate access tier. See the [X Search Posts documentation](https://docs.x.com/x-api/posts/search/introduction). GDELT is documented at [GDELT DOC API](https://blog.gdeltproject.org/gdelt-doc-2-0-api-debuts/).
## Configure feeds
Edit `config/feeds.yaml`. The current source mix includes CBC, BBC, The Guardian, NPR, the Federal Reserve, the Bank of Canada, Global Affairs Canada and NATO. RSS availability and publisher terms can change, so check feed health periodically and respect each publisher's terms.

## Copyright and media
NewsScope stores feed metadata and feed-provided excerpts, and links readers to original publisher pages. It does not download or rehost article images or videos. Only display or embed media when the publisher permits it or an applicable license/permission allows it. Attribution and a source link do not by themselves grant permission to republish copyrighted content.

## Project structure
- `app.py` — Streamlit research dashboard
- `config/feeds.yaml` — curated RSS sources
- `src/database.py` — SQLite persistence and search
- `src/ingest.py` — RSS parsing and topic classification
- `src/summarizer.py` — optional AI and extractive summaries
- `src/intelligence.py` — structured story analysis, sector exposure mapping and watchlist monitoring
- `src/media_library.py` — Wikimedia Commons discovery, license filtering, YouTube metadata search and batch downloads
- `src/multisource_search.py` — GDELT publisher search, X Recent Search and transparent query expansion
- `tests/` — topic-classification and database tests
- `data/` — local database created at runtime

## Current limitations
- RSS fields and feed availability vary by publisher.
- Topic classification is a transparent keyword baseline, not a trained classifier; an article may fit more than one sector.
- Feed coverage is not exhaustive and should not be treated as a complete or neutral account of world events.
- AI summaries and structured analysis require a separately configured API key. Without one, conservative rule-based fallbacks are shown.
- Sector exposure is a screening aid, not a causal model, forecast or investment signal.
- The monitor scans only the latest 500 articles stored locally and depends on feed refreshes; it is not a real-time alerting service.
- This is a local prototype, not a production service.

## Roadmap
- [x] RSS ingestion
- [x] SQLite storage and URL deduplication
- [x] Search and publisher/topic filters
- [x] Optional AI summarization integration
- [x] Initial focus on geopolitics and macroeconomics
- [ ] Feed health monitoring and expanded tests
- [x] Structured AI news analysis with cautious fallback
- [x] Cross-sector impact screening with AI-assisted and rule-based modes
- [x] Geopolitical and macroeconomic watchlist monitor
- [ ] Improved multi-label topic classification
- [x] Licensed Wikimedia Commons image/video search and bulk download with provenance manifests
- [x] YouTube metadata discovery without video downloading
- [x] GDELT publisher-news search and X recent public-post discovery (metadata/links only)
- [ ] Official government media portal adapters with per-source rights checks
- [ ] Article-level entity extraction and event timelines
- [ ] Deployment and multi-user support

## Disclaimer
For research and educational use. Check source terms, copyright rules and media licenses before reusing or publishing content. NewsScope is an aggregation and research prototype, not financial, investment or legal advice.

## Rights-cleared bulk downloader (new)

The Media Library includes an optional bulk URL downloader:
- **gallery-dl** handles image/gallery URLs from supported sites.
- **yt-dlp** handles video URLs from supported sites.
- One URL per line, up to 25 URLs per batch.
- The ZIP contains downloaded files and a CSV source manifest recording URL, downloader, result, file names, timestamp and the user's rights confirmation.
- YouTube and X URLs are blocked by this generic downloader. Their search results remain metadata, preview and original links only.
- Publisher domains are blocked by default. Official domains are not automatically assumed to be copyright-free: the user must confirm the rights and check the specific asset's terms.
- Default accepted domain suffixes are limited to official/institutional domains. To add a domain after checking its terms, set `NEWSCOPE_MEDIA_ALLOWED_DOMAINS` as a comma-separated list, for example `media.example.org,agency.example.net`.

Install/update downloader packages with:
```powershell
python -m pip install -r requirements.txt
```

The downloader is a user-triggered tool, not a background crawler. It does not attempt to bypass logins, paywalls, DRM, platform restrictions or access controls.

Newspaper4k is used to extract article metadata and discover image URL references from selected news articles. It does not download or grant reuse rights for publisher images. The extractor uses the project's SSRF protections; still review source URLs and publisher terms.

