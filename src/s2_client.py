"""Semantic Scholar API client with rate limiting."""

import asyncio
import time
from typing import Optional

import httpx

import config


class RateLimiter:
    """Token bucket rate limiter."""

    def __init__(self, rps: float):
        self.min_interval = 1.0 / rps if rps > 0 else 1.0
        self.last_request = 0.0
        self._lock = asyncio.Lock()

    async def acquire(self):
        async with self._lock:
            now = time.monotonic()
            wait = self.min_interval - (now - self.last_request)
            if wait > 0:
                await asyncio.sleep(wait)
            self.last_request = time.monotonic()


_limiter = RateLimiter(config.S2_RATE_LIMIT_RPS)


def _headers() -> dict:
    h = {"Accept": "application/json"}
    if config.S2_API_KEY:
        h["x-api-key"] = config.S2_API_KEY
    return h


async def _request_with_retry(method: str, url: str, max_retries: int = 3, **kwargs) -> dict:
    """Make an HTTP request with exponential backoff on 429."""
    for attempt in range(max_retries):
        await _limiter.acquire()
        async with httpx.AsyncClient(timeout=config.REQUEST_TIMEOUT) as client:
            if method == "GET":
                resp = await client.get(url, headers=_headers(), **kwargs)
            else:
                resp = await client.post(url, headers=_headers(), **kwargs)
            if resp.status_code == 429:
                wait = float(resp.headers.get("Retry-After", 2 ** (attempt + 1)))
                await asyncio.sleep(wait)
                continue
            resp.raise_for_status()
            return resp.json()
    raise httpx.HTTPStatusError("Rate limited after retries", request=resp.request, response=resp)


async def graph_get(endpoint: str, params: Optional[dict] = None) -> dict:
    """GET request to the Graph API."""
    url = f"{config.S2_GRAPH_BASE}/{endpoint}"
    return await _request_with_retry("GET", url, params=params)


async def graph_post(endpoint: str, json_body: dict, params: Optional[dict] = None) -> dict:
    """POST request to the Graph API."""
    url = f"{config.S2_GRAPH_BASE}/{endpoint}"
    return await _request_with_retry("POST", url, json=json_body, params=params)


async def recommend_get(endpoint: str, params: Optional[dict] = None) -> dict:
    """GET request to the Recommendations API."""
    url = f"{config.S2_RECOMMEND_BASE}/{endpoint}"
    return await _request_with_retry("GET", url, params=params)


async def recommend_post(endpoint: str, json_body: dict, params: Optional[dict] = None) -> dict:
    """POST request to the Recommendations API."""
    url = f"{config.S2_RECOMMEND_BASE}/{endpoint}"
    return await _request_with_retry("POST", url, json=json_body, params=params)
