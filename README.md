# PrivSearch — Private Meta-Search Engine

A fast, tracker-free meta-search engine built with **Python**, **FastAPI**, and **Tailwind CSS**. PrivSearch aggregates search results asynchronously from **DuckDuckGo** (with Bing fallback), **Wikipedia**, and **GitHub** without logging queries or tracking users.

**Live Demo:** [https://privsearch-engine.onrender.com](https://privsearch-engine.onrender.com)  
*(Hosted on Render Free Tier — first load after inactivity may take 30–50 seconds to wake up.)*

## Key Features
- **Zero Tracking & Privacy First:** Automatically strips tracking parameters (`utm_*`, `fbclid`, `gclid`) from outbound URLs and enforces `Referrer-Policy: no-referrer`.
- **Async Multi-Engine Aggregation:** Queries multiple search sources concurrently using Python `asyncio` and `httpx` with deduplication and source badges.
- **Instant Bang Shortcuts:** Filter engines directly from the search bar:
  - `!gh <query>` — Search GitHub repositories
  - `!w <query>` — Search Wikipedia articles
  - `!web <query>` — Search the Web only
- **Open JSON API:** Programmatic search endpoint available at `/api/search`.

## Tech Stack
- **Backend:** Python, FastAPI, Uvicorn, HTTPX, BeautifulSoup4, `ddgs`
- **Frontend:** Jinja2 Templates, Tailwind CSS
- **Deployment:** Render (Auto-Deploy via GitHub)

## API Usage
Query the open JSON endpoint directly:

```bash
GET [https://privsearch-engine.onrender.com/api/search?q=fastapi](https://privsearch-engine.onrender.com/api/search?q=fastapi)
```

Example response structure:
```json
{
  "query": "fastapi",
  "category": "all",
  "count": 10,
  "results": [
    {
      "title": "fastapi/fastapi",
      "url": "[https://github.com/fastapi/fastapi](https://github.com/fastapi/fastapi)",
      "snippet": "FastAPI framework, high performance, easy to learn...",
      "source": "GitHub"
    }
  ]
}
```

## Run Locally
```bash
git clone [https://github.com/atharvbodhe92-lgtm/privsearch-engine.git](https://github.com/atharvbodhe92-lgtm/privsearch-engine.git)
cd privsearch-engine
python -m venv venv
.\venv\Scripts\activate
pip install -r requirements.txt
uvicorn main:app --reload
```

---
Built by **Atharv Bodhe** | *Student Web Solutions*