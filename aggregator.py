import asyncio
from collections import OrderedDict
import re
import time
from urllib.parse import urlparse, urlunparse, parse_qsl, urlencode

from engines.ddg import search_ddg
from engines.wiki import search_wiki
from engines.github_engine import search_github

TRACKING_PARAMS = {
    "utm_source", "utm_medium", "utm_campaign", "utm_term", "utm_content",
    "fbclid", "gclid", "mc_cid", "mc_eid", "ref", "ref_src",
}

BANG_MAP = {
    "!w": "wiki",
    "!wiki": "wiki",
    "!gh": "code",
    "!git": "code",
    "!web": "web",
    "!ddg": "web",
    "!all": "all",
}

# Short-lived, RAM-only LRU cache (privacy-safe: no disk writes, no user data)
CACHE_TTL_SECONDS = 300
CACHE_MAX_ENTRIES = 200
ENGINE_TIMEOUT_SECONDS = 4.5
_search_cache: OrderedDict[tuple[str, str], tuple[float, dict]] = OrderedDict()


def parse_bang(raw_query: str, default_category: str = "all") -> tuple[str, str, str | None]:
    parts = raw_query.strip().split(maxsplit=1)
    if len(parts) == 2 and parts[0].lower() in BANG_MAP:
        bang = parts[0].lower()
        return parts[1].strip(), BANG_MAP[bang], bang
    return raw_query.strip(), default_category, None


def clean_text(text: str, max_len: int) -> str:
    cleaned = re.sub(r"\s+", " ", (text or "")).strip()
    if len(cleaned) <= max_len:
        return cleaned
    return cleaned[:max_len].rsplit(" ", 1)[0] + "..."


def strip_trackers(url: str) -> str:
    try:
        parsed = urlparse(url)
        clean_params = [
            (k, v) for k, v in parse_qsl(parsed.query, keep_blank_values=True)
            if k.lower() not in TRACKING_PARAMS
        ]
        cleaned = parsed._replace(query=urlencode(clean_params))
        return urlunparse(cleaned)
    except Exception:
        return url


def normalize_url(url: str) -> str:
    parsed = urlparse(url)
    host = parsed.netloc.lower().removeprefix("www.")
    path = parsed.path.rstrip("/")
    return f"{host}{path}"


async def _run_with_timeout(coro, timeout: float = ENGINE_TIMEOUT_SECONDS):
    try:
        return await asyncio.wait_for(coro, timeout=timeout)
    except Exception:
        return []


def _get_cached(cache_key: tuple[str, str]) -> dict | None:
    entry = _search_cache.get(cache_key)
    if not entry:
        return None
    expires_at, payload = entry
    if time.monotonic() > expires_at:
        _search_cache.pop(cache_key, None)
        return None
    _search_cache.move_to_end(cache_key)
    return payload


def _set_cached(cache_key: tuple[str, str], payload: dict) -> None:
    _search_cache[cache_key] = (time.monotonic() + CACHE_TTL_SECONDS, payload)
    _search_cache.move_to_end(cache_key)
    while len(_search_cache) > CACHE_MAX_ENTRIES:
        _search_cache.popitem(last=False)


async def aggregate_search(query: str, category: str = "all") -> dict:
    start = time.perf_counter()
    cache_key = (query.strip().lower(), category)

    cached = _get_cached(cache_key)
    if cached is not None:
        return {
            **cached,
            "elapsed": round(time.perf_counter() - start, 3),
            "cached": True,
        }

    tasks = []
    if category in ("all", "web"):
        tasks.append(_run_with_timeout(search_ddg(query, limit=10)))
    if category in ("all", "wiki"):
        tasks.append(_run_with_timeout(search_wiki(query, limit=5)))
    if category in ("all", "code"):
        tasks.append(_run_with_timeout(search_github(query, limit=6)))

    batches = await asyncio.gather(*tasks, return_exceptions=True)

    merged: dict[str, dict] = {}
    engine_counts: dict[str, int] = {}

    for batch in batches:
        if isinstance(batch, Exception) or not isinstance(batch, list):
            continue
        for idx, item in enumerate(batch):
            clean_url = strip_trackers(item.get("url", ""))
            if not clean_url:
                continue

            norm = normalize_url(clean_url)
            engine_name = item.get("engine", "Web")
            engine_counts[engine_name] = engine_counts.get(engine_name, 0) + 1

            position_score = max(1.0, 10.0 - idx)
            if engine_name == "Wikipedia" and idx == 0:
                position_score += 2.5

            clean_title = clean_text(item.get("title", "Untitled"), 110)
            clean_snippet = clean_text(item.get("snippet", ""), 240)

            if norm not in merged:
                merged[norm] = {
                    "title": clean_title,
                    "url": clean_url,
                    "domain": urlparse(clean_url).netloc.removeprefix("www."),
                    "snippet": clean_snippet,
                    "engines": [engine_name],
                    "category": item.get("category", "web"),
                    "score": position_score,
                }
            else:
                if engine_name not in merged[norm]["engines"]:
                    merged[norm]["engines"].append(engine_name)
                    merged[norm]["score"] += 5.0
                if len(clean_snippet) > len(merged[norm]["snippet"]):
                    merged[norm]["snippet"] = clean_snippet

    ranked = sorted(merged.values(), key=lambda x: x["score"], reverse=True)
    elapsed = round(time.perf_counter() - start, 2)

    response = {
        "results": ranked,
        "count": len(ranked),
        "elapsed": elapsed,
        "engine_counts": engine_counts,
        "cached": False,
    }

    if ranked:
        _set_cached(cache_key, response)

    return response