"""OpenAlex API client with rate limiting."""

import asyncio
import time
from typing import Optional
import httpx
import config


class RateLimiter:
    def __init__(self, rps: float):
        self.min_interval = 1.0 / rps if rps > 0 else 0.1
        self.last_request = 0.0
        self._lock = asyncio.Lock()

    async def acquire(self):
        async with self._lock:
            now = time.monotonic()
            wait = self.min_interval - (now - self.last_request)
            if wait > 0:
                await asyncio.sleep(wait)
            self.last_request = time.monotonic()


_limiter = RateLimiter(config.OPENALEX_RATE_LIMIT_RPS)


def _params_base() -> dict:
    """Base params for polite pool access."""
    p = {}
    if config.OPENALEX_API_KEY:
        p["api_key"] = config.OPENALEX_API_KEY
    if config.OPENALEX_EMAIL:
        p["mailto"] = config.OPENALEX_EMAIL
    return p


async def _get(endpoint: str, params: Optional[dict] = None, max_retries: int = 3) -> dict:
    """GET request with retry on 429."""
    base_params = _params_base()
    if params:
        base_params.update(params)
    url = f"{config.OPENALEX_BASE}/{endpoint}"
    for attempt in range(max_retries):
        await _limiter.acquire()
        async with httpx.AsyncClient(timeout=config.REQUEST_TIMEOUT) as client:
            resp = await client.get(url, params=base_params)
            if resp.status_code == 429:
                wait = float(resp.headers.get("Retry-After", 2 ** (attempt + 1)))
                await asyncio.sleep(wait)
                continue
            resp.raise_for_status()
            return resp.json()
    raise httpx.HTTPStatusError("Rate limited after retries", request=resp.request, response=resp)


async def search_works(query: str, filters: Optional[dict] = None, sort: str = "", per_page: int = 25, page: int = 1) -> dict:
    """Search OpenAlex works."""
    params = {"search": query, "per_page": min(per_page, 200), "page": page}
    if filters:
        filter_parts = [f"{k}:{v}" for k, v in filters.items()]
        params["filter"] = ",".join(filter_parts)
    if sort:
        params["sort"] = sort
    return await _get("works", params)


async def get_work(work_id: str) -> dict:
    """Get a single work by OpenAlex ID, DOI, or other identifier."""
    return await _get(f"works/{work_id}")


async def search_authors(query: str, per_page: int = 25, page: int = 1) -> dict:
    """Search OpenAlex authors."""
    params = {"search": query, "per_page": min(per_page, 200), "page": page}
    return await _get("authors", params)


async def get_author(author_id: str) -> dict:
    """Get a single author by OpenAlex ID."""
    return await _get(f"authors/{author_id}")


async def get_work_citations(work_id: str, per_page: int = 25, page: int = 1) -> dict:
    """Get works that cite a given work."""
    params = {"filter": f"cites:{work_id}", "per_page": min(per_page, 200), "page": page}
    return await _get("works", params)


async def get_work_references(work_id: str, per_page: int = 25, page: int = 1) -> dict:
    """Get works referenced by a given work."""
    params = {"filter": f"cited_by:{work_id}", "per_page": min(per_page, 200), "page": page}
    return await _get("works", params)
