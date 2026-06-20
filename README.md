# async-api-aggregator

A minimal Python project that demonstrates **asynchronous I/O** by concurrently fetching data from multiple public REST APIs and aggregating the results into a readable summary.

## Why asyncio?

Network requests are **I/O-bound**: most of the time your program waits for a remote server to respond rather than using the CPU. Running requests one after another means that wait time adds up linearly.

`asyncio` lets a single thread start many requests, pause while each waits on the network, and resume as responses arrive. With `aiohttp` and `asyncio.gather()`, independent API calls overlap instead of blocking each other, which reduces total wall-clock time for the batch.

This project fetches from three different public APIs (GitHub, PokéAPI, JSONPlaceholder) to show the pattern in a realistic, portfolio-friendly way.

## Project structure

```
async-api-aggregator/
├── client.py          # Reusable async HTTP client (session lifecycle)
├── main.py            # Entry point and aggregation logic
├── pyproject.toml     # Project metadata (uv-compatible)
├── requirements.txt   # Pinned dependency list
└── README.md
```

## Setup (uv)

Install [uv](https://docs.astral.sh/uv/) if you do not have it yet.

```bash
# Create a virtual environment
uv venv

# Activate the environment
# Windows (PowerShell):
.venv\Scripts\Activate.ps1
# macOS / Linux:
source .venv/bin/activate

# Install dependencies (either approach works)
uv pip install -r requirements.txt
# or
uv sync
```

## Run

```bash
python main.py
```

## Example output

```
Sequential (for comparison) (1.856s)
------------------------------------------------------------------------
[OK   ] github     | python/cpython | 62,145 stars
[OK   ] github     | golang/go | 127,890 stars
[OK   ] github     | rust-lang/rust | 98,234 stars
[OK   ] pokeapi    | Pikachu | height 4 dm, weight 60 hg
[OK   ] posts      | sunt aut facere repellat provident occaecati excep | post id 1
------------------------------------------------------------------------

Concurrent (asyncio.gather) (0.412s)
------------------------------------------------------------------------
[OK   ] github     | python/cpython | 62,145 stars
...
------------------------------------------------------------------------

Concurrent batch was 4.5x faster (0.412s vs 1.856s)
```

*(Timings vary with network conditions.)*

## Design notes

- **`APIClient`** uses `__aenter__` / `__aexit__` to open and close a single `aiohttp.ClientSession`, avoiding the cost of a new session per request.
- **`asyncio.gather()`** runs all fetches concurrently within one event loop.
- **Error handling** catches timeouts and HTTP/client errors; failures are reported in the summary instead of crashing the run.
- **Type hints** are used throughout for clarity and maintainability.

## Requirements

- Python 3.11+
- [aiohttp](https://docs.aiohttp.org/)

## License

MIT
