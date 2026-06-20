"""Entry point: concurrently fetch public APIs and print an aggregated summary."""

from __future__ import annotations

import asyncio
import time
from dataclasses import dataclass
from typing import Any

from client import APIClient

GITHUB_API_BASE = "https://api.github.com/repos"
POKEAPI_BASE = "https://pokeapi.co/api/v2/pokemon"
JSONPLACEHOLDER_API = "https://jsonplaceholder.typicode.com/posts"

API_TARGETS: list[tuple[str, str]] = [
    ("github", f"{GITHUB_API_BASE}/python/cpython"),
    ("github", f"{GITHUB_API_BASE}/golang/go"),
    ("github", f"{GITHUB_API_BASE}/rust-lang/rust"),
    ("pokeapi", f"{POKEAPI_BASE}/pikachu"),
    ("posts", f"{JSONPLACEHOLDER_API}/1"),
]


@dataclass(frozen=True)
class AggregatedResult:
    """Normalized view of a single API response."""

    source: str
    name: str
    detail: str
    url: str
    error: str | None = None


def parse_response(
    source: str, url: str, data: dict[str, Any] | list[Any]
) -> AggregatedResult:
    """Map raw JSON into a consistent summary shape."""
    if isinstance(data, dict) and "error" in data:
        return AggregatedResult(
            source=source,
            name="(failed)",
            detail=data["error"],
            url=url,
            error=data["error"],
        )

    if source == "github" and isinstance(data, dict):
        return AggregatedResult(
            source=source,
            name=data.get("full_name", "unknown"),
            detail=f"{data.get('stargazers_count', 0):,} stars",
            url=url,
        )

    if source == "pokeapi" and isinstance(data, dict):
        name = str(data.get("name", "unknown")).replace("-", " ").title()
        return AggregatedResult(
            source=source,
            name=name,
            detail=f"height {data.get('height', 0)} dm, weight {data.get('weight', 0)} hg",
            url=url,
        )

    if source == "posts" and isinstance(data, dict):
        return AggregatedResult(
            source=source,
            name=data.get("title", "unknown")[:60],
            detail=f"post id {data.get('id', '?')}",
            url=url,
        )

    return AggregatedResult(
        source=source,
        name="unknown",
        detail="unrecognized source",
        url=url,
        error="unrecognized source",
    )


async def fetch_one(client: APIClient, source: str, url: str) -> AggregatedResult:
    data = await client.get_json(url)
    return parse_response(source, url, data)


async def fetch_all(client: APIClient) -> list[AggregatedResult]:
    tasks = [fetch_one(client, source, url) for source, url in API_TARGETS]
    return list(await asyncio.gather(*tasks))


async def fetch_all_sequential(client: APIClient) -> list[AggregatedResult]:
    results: list[AggregatedResult] = []
    for source, url in API_TARGETS:
        results.append(await fetch_one(client, source, url))
    return results


def print_summary(results: list[AggregatedResult], elapsed: float, label: str) -> None:
    print(f"\n{label} ({elapsed:.3f}s)")
    print("-" * 72)
    for item in results:
        status = "ERROR" if item.error else "OK"
        print(f"[{status:5}] {item.source:10} | {item.name} | {item.detail}")
    print("-" * 72)


async def run() -> None:
    async with APIClient() as client:
        start = time.perf_counter()
        sequential_results = await fetch_all_sequential(client)
        sequential_elapsed = time.perf_counter() - start

    async with APIClient() as client:
        start = time.perf_counter()
        concurrent_results = await fetch_all(client)
        concurrent_elapsed = time.perf_counter() - start

    print_summary(sequential_results, sequential_elapsed, "Sequential (for comparison)")
    print_summary(concurrent_results, concurrent_elapsed, "Concurrent (asyncio.gather)")

    if sequential_elapsed > 0:
        speedup = sequential_elapsed / concurrent_elapsed
        print(
            f"\nConcurrent batch was {speedup:.1f}x faster "
            f"({concurrent_elapsed:.3f}s vs {sequential_elapsed:.3f}s)"
        )


def main() -> None:
    asyncio.run(run())


if __name__ == "__main__":
    main()
