"""Reusable async HTTP client with session lifecycle management."""

from __future__ import annotations

import asyncio
from typing import Any

import aiohttp

DEFAULT_HEADERS = {"User-Agent": "async-api-aggregator/0.1.0"}
DEFAULT_TIMEOUT = aiohttp.ClientTimeout(total=10)


class APIClient:
    """Async HTTP client that reuses a single aiohttp session."""

    def __init__(self, timeout: aiohttp.ClientTimeout = DEFAULT_TIMEOUT) -> None:
        self._timeout = timeout
        self._session: aiohttp.ClientSession | None = None

    async def __aenter__(self) -> APIClient:
        self._session = aiohttp.ClientSession(
            timeout=self._timeout,
            headers=DEFAULT_HEADERS,
        )
        return self

    async def __aexit__(
        self,
        exc_type: type[BaseException] | None,
        exc_val: BaseException | None,
        exc_tb: Any,
    ) -> None:
        if self._session is not None:
            await self._session.close()
            self._session = None

    async def get_json(self, url: str) -> dict[str, Any] | list[Any]:
        """Fetch JSON from *url*, returning an error payload on failure."""
        if self._session is None:
            raise RuntimeError("Session not initialized. Use 'async with APIClient()'.")

        try:
            async with self._session.get(url) as response:
                response.raise_for_status()
                data = await response.json()
                if not isinstance(data, (dict, list)):
                    return {"error": "unexpected response type", "url": url}
                return data
        except asyncio.TimeoutError:
            return {"error": "request timed out", "url": url}
        except aiohttp.ClientResponseError as exc:
            return {"error": f"HTTP {exc.status}: {exc.message}", "url": url}
        except aiohttp.ClientError as exc:
            return {"error": str(exc), "url": url}
