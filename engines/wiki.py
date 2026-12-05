from urllib.parse import quote
import httpx
from bs4 import BeautifulSoup


async def search_wiki(query: str, limit: int = 5) -> list[dict]:
    url = "https://en.wikipedia.org/w/api.php"
    params = {
        "action": "query",
        "list": "search",
        "srsearch": query,
        "srlimit": limit,
        "format": "json",
        "utf8": 1,
    }
    headers = {
        "User-Agent": "PrivateMetaSearch/1.0 (StudentWebSolutions; educational project)"
    }
    results = []
    try:
        async with httpx.AsyncClient(timeout=6.0) as client:
            resp = await client.get(url, params=params, headers=headers)
            resp.raise_for_status()
            data = resp.json()

        for item in data.get("query", {}).get("search", []):
            title = item.get("title", "")
            raw_snippet = item.get("snippet", "")
            clean_snippet = BeautifulSoup(raw_snippet, "html.parser").get_text()
            page_url = f"https://en.wikipedia.org/wiki/{quote(title.replace(' ', '_'))}"

            results.append({
                "title": f"{title} - Wikipedia",
                "url": page_url,
                "snippet": f"{clean_snippet}...",
                "engine": "Wikipedia",
                "category": "wiki",
            })
    except Exception:
        pass
    return results