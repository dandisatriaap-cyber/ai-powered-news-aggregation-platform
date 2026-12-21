# Architecture (initial proposal)

```text
RSS feeds / approved publisher APIs
              |
              v
      Source connectors
              |
              v
   Metadata normalization
              |
              v
   Deduplication and storage
              |
       +------+------+
       |             |
       v             v
 Topic tagging   Rights metadata
       |             |
       +------+------+
              |
              v
   AI-assisted summaries
   (with source references)
              |
              v
       Search / web UI
              |
              v
   Original publisher links
```

## Design principles

- Keep canonical source URLs and publisher names attached to every record.
- Separate article metadata from media assets.
- Do not fetch or mirror protected media by default.
- Add AI summaries only with clear links to the underlying sources.
- Log ingestion errors and preserve publication timestamps where available.

This document describes a proposed architecture; components beyond the RSS example are not yet implemented.
