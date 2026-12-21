# AI-Powered News Aggregation Platform

An early-stage research project exploring how to collect, organize, and summarize recent news from permitted sources while preserving source attribution and respecting media rights.

## Project status

**Prototype / initial scaffold.** This repository contains project documentation and a minimal RSS ingestion example. It is not a production news platform and does not claim to automatically determine whether every item is legally reusable.

## Goals

- Collect article metadata from public RSS feeds and approved APIs.
- Normalize titles, publishers, publication dates, canonical URLs, and summaries.
- Support search, topic categorization, and AI-assisted summarization in later iterations.
- Preserve attribution and link readers to the original publisher.
- Handle images and videos through source links, authorized embeds, or explicitly licensed assets rather than copying and rehosting copyrighted media without permission.

## Copyright and media-use principles

1. Prefer official publisher APIs and RSS feeds, and follow their terms.
2. Store metadata and short excerpts only where permitted.
3. Link to the original article and clearly identify its publisher.
4. Do not download or rehost images/videos unless the applicable license or written permission allows it.
5. Record license, attribution, and source information for any media that is included.
6. Treat automated checks as assistance, not as a legal guarantee. Review rights and terms before publication.

## Quick start

Requires Python 3.10+.

```bash
python -m venv .venv
# Windows PowerShell:
.venv\\Scripts\\Activate.ps1
# macOS/Linux:
source .venv/bin/activate

pip install -r requirements.txt
python -m src.main
```

The example reads the configured RSS feeds and prints normalized article metadata. It does not download media.

## Configuration

Edit `config/feeds.yaml` to add or remove RSS feed URLs. Use feeds you are authorized to access and respect each publisher's terms.

## Planned roadmap

- [x] Initial project structure and documentation
- [x] Basic RSS metadata ingestion example
- [ ] Persistent storage and deduplication
- [ ] Search and topic classification
- [ ] AI-assisted summaries with source citations
- [ ] Rights and attribution metadata workflow
- [ ] Web interface and review queue
- [ ] Tests, monitoring, and deployment

## Disclaimer

This project is for research and educational development. It is not legal advice. The project owner is responsible for checking source terms, copyright rules, and applicable laws before using or publishing content.
