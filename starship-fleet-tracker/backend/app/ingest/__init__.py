"""Collectors: small jobs that fetch outside signals and store them.

Run one by hand:   python -m app.ingest.run starbase_access --dry-run
Later, run them on a schedule (a cron job, or APScheduler inside the app).

House rules for every collector:
  - identify yourself with a clear User-Agent and fetch rarely (every 15-60 min)
  - respect robots.txt and each source's terms; prefer official feeds and APIs
  - keep what the source said in `raw`, so you can re-parse it after a parser fix
  - never scrape and republish other people's photos or articles: link to them
"""
