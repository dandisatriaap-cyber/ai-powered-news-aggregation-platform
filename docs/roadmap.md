# Development roadmap

## Phase 1 — ingestion foundation
- Read RSS feeds from YAML configuration.
- Normalize title, publisher, publication time, URL, and summary.
- Add tests and robust error handling.

## Phase 2 — data management
- Add a database layer.
- Deduplicate articles using canonical URLs and normalized titles.
- Track ingestion timestamps and source status.

## Phase 3 — discovery and AI
- Add topic classification and keyword search.
- Generate concise summaries that cite source URLs.
- Provide human review for sensitive or uncertain outputs.

## Phase 4 — rights-aware media workflow
- Store media references and license/permission metadata.
- Prefer authorized embeds and original-source links.
- Require a rights review before any media is copied or republished.

## Phase 5 — user experience
- Build a searchable web interface.
- Add saved topics and configurable feeds.
- Add monitoring, tests, and deployment automation.
