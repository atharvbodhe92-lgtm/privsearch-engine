# PrivSearch — Private Meta-Search Engine

A fast, tracker-free meta-search engine built with **FastAPI**, **Async Python**, and **Tailwind CSS**. Aggregates results concurrently from DuckDuckGo (with Bing Web RSS fallback), Wikipedia, and GitHub without logging queries or tracking users.

## Features
- **Zero Tracking:** Strips `utm_*`, `fbclid`, `gclid`, and ad tracking parameters; enforces `Referrer-Policy: no-referrer`.
- **Async Aggregation:** Queries multiple search sources in parallel with deduplication and multi-engine ranking.
- **Bang Shortcuts:** Use `!w` (Wikipedia), `!gh` (GitHub), and `!web` (Web) directly from the search bar.
- **Open JSON API:** Programmatic search endpoint at `/api/search?q=your-query`.

## Run Locally
```bash
python -m venv venv
.\venv\Scripts\activate
pip install -r requirements.txt
uvicorn main:app --reload