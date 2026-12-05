import httpx


async def search_github(query: str, limit: int = 6) -> list[dict]:
    url = "https://api.github.com/search/repositories"
    params = {
        "q": query,
        "sort": "stars",
        "order": "desc",
        "per_page": limit,
    }
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": "PrivateMetaSearch/1.0",
    }
    results = []
    try:
        async with httpx.AsyncClient(timeout=6.0) as client:
            resp = await client.get(url, params=params, headers=headers)
            resp.raise_for_status()
            data = resp.json()

        for repo in data.get("items", []):
            stars = repo.get("stargazers_count", 0)
            lang = repo.get("language") or "Code"
            desc = repo.get("description") or "No description provided."

            results.append({
                "title": repo.get("full_name", ""),
                "url": repo.get("html_url", ""),
                "snippet": f"⭐ {stars:,} | {lang} — {desc}",
                "engine": "GitHub",
                "category": "code",
            })
    except Exception:
        pass
    return results