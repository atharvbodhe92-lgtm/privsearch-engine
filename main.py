from fastapi import FastAPI, Request, Query
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.templating import Jinja2Templates

from aggregator import aggregate_search, parse_bang

app = FastAPI(title="Private Meta-Search Engine", docs_url="/api/docs")
templates = Jinja2Templates(directory="templates")


@app.middleware("http")
async def add_privacy_headers(request: Request, call_next):
    response = await call_next(request)
    response.headers["Referrer-Policy"] = "no-referrer"
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    return response


@app.get("/", response_class=HTMLResponse)
async def home(
    request: Request,
    q: str = Query(default=""),
    category: str = Query(default="all"),
):
    raw_query = q.strip()
    valid_category = category if category in ("all", "web", "wiki", "code") else "all"

    clean_query, active_category, active_bang = parse_bang(raw_query, valid_category)

    search_data = None
    if clean_query:
        search_data = await aggregate_search(clean_query, active_category)

    return templates.TemplateResponse(
        request=request,
        name="index.html",
        context={
            "query": clean_query,
            "category": active_category,
            "active_bang": active_bang,
            "search_data": search_data,
        },
    )


@app.get("/api/search", response_class=JSONResponse)
async def api_search(
    q: str = Query(..., min_length=1),
    category: str = Query(default="all"),
):
    valid_category = category if category in ("all", "web", "wiki", "code") else "all"
    clean_query, active_category, active_bang = parse_bang(q.strip(), valid_category)
    data = await aggregate_search(clean_query, active_category)
    return {
        "query": clean_query,
        "category": active_category,
        "bang": active_bang,
        **data,
    }