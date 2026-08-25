# API Timeout & Resilience Tester

A polished local demonstration tool for observing how an asynchronous HTTP client responds to transient external API failures. It includes a deliberately flaky API, real `httpx` timeouts and retry logic, structured per-attempt logs, configurable exponential backoff/jitter, `Retry-After`, and fallback data.

## Architecture

```text
Web UI → FastAPI /api/test → Request service → ResilientAPIClient → Flaky /mock-api/data
                                      │                │
                                      └── logs/result ← timeout · retry · backoff · fallback
```

## Run locally

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
python run.py
```

Open `http://localhost:8000`. Run tests with `pytest -v`.

## Demonstrations

Use the scenario buttons for `200`, `503,200`, `429,200`, `timeout,200`, persistent `503` exhaustion with fallback, and immediate `400` failure. Sequence mode is deterministic: `503,503,200` maps one outcome to each attempt. Random mode supports a seed internally for reproducible automated tests.

`max_retries=3` means one initial request plus three retries: at most four requests. Retryable failures are timeout/network errors and HTTP 429, 500, 502, 503, and 504. HTTP 400, 401, 403, 404, 405, and 422 stop immediately. The backoff is `initial_backoff * 2^(retry_number - 1)`, capped at `max_backoff`; jitter is ±20%. For 429 the server's numeric `Retry-After` overrides ordinary backoff, still capped by `max_backoff`.

Fallback JSON is returned only after retryable attempts have been exhausted. Payload contents are not emitted by the application logger; each operation receives a request ID and every attempt records status/error, classification, decision and waiting duration.

## Endpoints

- `GET /health` → `{"status":"healthy"}`
- `POST /mock-api/data` — the deterministic unreliable service; mock settings are added by `/api/test`.
- `POST /api/test` — accepts URL, payload, timeout, retry/backoff configuration, optional fallback, and mock configuration. The response includes final status, attempts, retries, duration, HTTP status, request ID, logs, and response/fallback.

Safety limits reject invalid URLs, timeouts outside 0–30 seconds, retries above 8, oversized configuration values and malformed JSON at the API/UI boundary. The tester is intended for local development; do not point it at untrusted or sensitive services.

## Troubleshooting

If port 8000 is in use, stop the process using it or run Uvicorn on a different port. A connection-refused/DNS target is classified as a retryable network error. ASGI test transports do not themselves enforce real socket read timeouts; the application runtime uses `httpx.Timeout` and the mock timeout scenario is exercised when running the server normally.
