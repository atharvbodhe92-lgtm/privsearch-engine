from urllib.parse import quote
import httpx
from bs4 import BeautifulSoup

WIKI_HEADERS = {
    "User-Agent": "PrivSearch/1.0 (https://privsearch-engine.onrender.com; https://github.com/atharvbodhe92-lgtm/privsearch-engine)",
    "Accept": "application/json",
}


async def search_wiki(query: str, limit: int = 5) -> list[dict]:
    results = []
    try:
        async with httpx.AsyncClient(timeout=4.0, follow_redirects=True, headers=WIKI_HEADERS) as client:
            # Primary: MediaWiki Action API
            resp = await client.get(
                "https://en.wikipedia.org/w/api.php",
                params={
                    "action": "query",
                    "list": "search",
                    "srsearch": query,
                    "srlimit": limit,
                    "format": "json",
                    "utf8": 1,
                },
            )
            if resp.status_code == 200:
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

            # Fallback: Wikimedia REST Search API
            if not results:
                fallback = await client.get(
                    "https://en.wikipedia.org/w/rest.php/v1/search/page",
                    params={"q": query, "limit": limit},
                )
                if fallback.status_code == 200:
                    for item in fallback.json().get("pages", []):
                        title = item.get("title", "")
                        key = item.get("key", title.replace(" ", "_"))
                        raw_excerpt = item.get("excerpt") or item.get("description") or ""
                        clean_snippet = BeautifulSoup(raw_excerpt, "html.parser").get_text()
                        results.append({
                            "title": f"{title} - Wikipedia",
                            "url": f"https://en.wikipedia.org/wiki/{quote(key)}",
                            "snippet": f"{clean_snippet}..." if clean_snippet else "Wikipedia article",
                            "engine": "Wikipedia",
                            "category": "wiki",
                        })
    except Exception as e:
        print(f"[Wikipedia error]: {e}")
    return results