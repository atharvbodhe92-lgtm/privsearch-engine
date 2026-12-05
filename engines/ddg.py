import asyncio
import xml.etree.ElementTree as ET
import httpx

try:
    from ddgs import DDGS
except ImportError:
    DDGS = None


def _fetch_ddg_sync(query: str, limit: int) -> list[dict]:
    if DDGS is None:
        return []
    raw = list(DDGS().text(query, max_results=limit) or [])
    results = []
    for item in raw:
        link = item.get("href") or item.get("link") or ""
        if not link.startswith("http"):
            continue
        results.append({
            "title": item.get("title", "Untitled"),
            "url": link,
            "snippet": item.get("body") or item.get("snippet") or "",
            "engine": "DuckDuckGo",
            "category": "web",
        })
    return results


async def _fetch_bing_rss(query: str, limit: int) -> list[dict]:
    url = "https://www.bing.com/search"
    params = {"q": query, "format": "rss"}
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36",
        "Accept-Language": "en-US,en;q=0.9",
    }
    results = []
    async with httpx.AsyncClient(timeout=8.0, follow_redirects=True) as client:
        resp = await client.get(url, params=params, headers=headers)
        resp.raise_for_status()

    root = ET.fromstring(resp.text)
    for item in root.findall(".//item")[:limit]:
        title = (item.findtext("title") or "").strip()
        link = (item.findtext("link") or "").strip()
        snippet = (item.findtext("description") or "").strip()
        if not link.startswith("http"):
            continue
        results.append({
            "title": title or "Untitled",
            "url": link,
            "snippet": snippet,
            "engine": "Bing Web",
            "category": "web",
        })
    return results


async def search_ddg(query: str, limit: int = 10) -> list[dict]:
    # 1. Try DuckDuckGo first
    try:
        ddg_results = await asyncio.to_thread(_fetch_ddg_sync, query, limit)
        if ddg_results:
            return ddg_results
    except Exception as e:
        print(f"[DuckDuckGo fallback triggered]: {e}")

    # 2. Fallback to Bing Web RSS if DDG blocks/rate-limits
    try:
        return await _fetch_bing_rss(query, limit)
    except Exception as e:
        print(f"[Bing Web RSS error]: {e}")
        return []