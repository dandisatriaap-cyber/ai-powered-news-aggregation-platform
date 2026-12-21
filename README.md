# NewsScope — AI-Powered News Aggregation Platform

NewsScope is a local news research dashboard that collects article metadata from configured RSS feeds, stores records in SQLite, prevents duplicate URLs, and provides search, publisher/category filters, and optional AI-assisted summaries.

## Features
- RSS ingestion from configurable sources
- SQLite persistence
- URL-based duplicate prevention
- Keyword-based topic categorization
- Search by title, publisher, or feed excerpt
- Optional OpenAI-compatible summarization API
- Source-first reading: each item links to its original publisher

## Run locally
Requires Python 3.10 or newer.

```bash
git clone https://github.com/dandisatriaap-cyber/ai-powered-news-aggregation-platform.git
cd ai-powered-news-aggregation-platform
python -m venv .venv
# Windows PowerShell
.venv\\Scripts\\Activate.ps1
# macOS/Linux
source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

Open the local URL printed by Streamlit (usually http://localhost:8501), then click Fetch latest news.

## Optional AI summaries
RSS ingestion and extractive summaries work without an API key. To enable model-generated summaries, set these environment variables before starting Streamlit. Never commit credentials.

PowerShell example:
```powershell
$env:OPENAI_API_KEY="your-api-key"
$env:OPENAI_MODEL="gpt-4o-mini"
streamlit run app.py
```

For an OpenAI-compatible provider, optionally set OPENAI_BASE_URL.

## Configure feeds
Edit config/feeds.yaml. Use official RSS feeds or APIs you are authorized to access, and follow publisher terms.

## Copyright and media
NewsScope stores feed metadata and feed-provided excerpts, and links readers to original publisher pages. It does not download or rehost article images or videos. Only display or embed media when the publisher permits it or an applicable license/permission allows it. Attribution and a source link do not by themselves grant permission to republish copyrighted content.

## Project structure
- app.py — Streamlit interface
- config/feeds.yaml — RSS sources
- src/database.py — SQLite persistence and search
- src/ingest.py — RSS parsing and categorization
- src/summarizer.py — optional AI and extractive summaries
- tests/ — basic classification tests
- data/ — local database created at runtime

## Current limitations
- RSS fields vary; some feeds may not provide excerpts or publication dates.
- Categorization is a keyword baseline, not a trained classifier.
- AI summaries require a separately configured API key and must be verified.
- This is a local prototype, not a production service.

## Roadmap
- [x] RSS ingestion
- [x] SQLite storage and URL deduplication
- [x] Search and basic category filters
- [x] Optional AI summarization integration
- [ ] Feed health monitoring and expanded tests
- [ ] Improved topic classification
- [ ] Deployment and multi-user support

## Disclaimer
For research and educational use. Check source terms, copyright rules, and media licenses before reusing or publishing content. This project is not legal advice.
