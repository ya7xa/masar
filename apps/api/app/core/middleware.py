import json
import logging
import time
import uuid
from collections import defaultdict

from fastapi import Request
from starlette.middleware.base import BaseHTTPMiddleware, RequestResponseEndpoint
from starlette.responses import Response
from starlette.types import ASGIApp

from app.core.config import get_settings
from app.core.errors import problem
from app.core.metrics import LATENCY, REQUESTS

log = logging.getLogger("masar.access")


class JsonFormatter(logging.Formatter):
    def format(self, record: logging.LogRecord) -> str:
        payload = {
            "ts": self.formatTime(record, "%Y-%m-%dT%H:%M:%S%z"),
            "level": record.levelname,
            "logger": record.name,
            "msg": record.getMessage(),
        }
        extra = getattr(record, "fields", None)
        if isinstance(extra, dict):
            payload.update(extra)
        if record.exc_info:
            payload["exc"] = self.formatException(record.exc_info)
        return json.dumps(payload, ensure_ascii=False)


def configure_logging() -> None:
    handler = logging.StreamHandler()
    handler.setFormatter(JsonFormatter())
    root = logging.getLogger()
    root.handlers = [handler]
    root.setLevel(get_settings().log_level)


class RateLimiter:
    """Fixed one-minute window. Uses Valkey when configured so limits hold across workers."""

    def __init__(self) -> None:
        self._local: dict[str, int] = defaultdict(int)
        self._window = 0
        self._client = None
        url = get_settings().valkey_url
        if url:
            import redis.asyncio as redis

            self._client = redis.from_url(url)

    async def hit(self, key: str) -> int:
        window = int(time.time() // 60)
        if self._client is not None:
            k = f"rl:{window}:{key}"
            try:
                count = await self._client.incr(k)
                if count == 1:
                    await self._client.expire(k, 70)
                return int(count)
            except Exception:  # noqa: BLE001 - fail open if the cache is down, but log it
                log.warning("rate limiter unavailable; using local counts")
        if window != self._window:
            self._local.clear()
            self._window = window
        self._local[key] += 1
        return self._local[key]


class GuardMiddleware(BaseHTTPMiddleware):
    def __init__(self, app: ASGIApp) -> None:
        super().__init__(app)
        self.limiter = RateLimiter()

    async def dispatch(self, request: Request, call_next: RequestResponseEndpoint) -> Response:
        s = get_settings()
        request_id = request.headers.get("x-request-id") or uuid.uuid4().hex
        started = time.perf_counter()

        length = request.headers.get("content-length")
        if length and length.isdigit() and int(length) > s.max_request_bytes:
            return problem(request, 413, "payload_too_large")

        if request.url.path.startswith("/api/") and s.environment != "test":
            client = request.client.host if request.client else "unknown"
            if await self.limiter.hit(client) > s.rate_limit_per_minute:
                resp = problem(request, 429, "rate_limited")
                resp.headers["Retry-After"] = "60"
                return resp

        response = await call_next(request)
        route = request.scope.get("route")
        route_path = getattr(route, "path", "unmatched")  # template, never raw IDs
        elapsed = time.perf_counter() - started
        REQUESTS.labels(request.method, route_path, str(response.status_code)).inc()
        LATENCY.labels(request.method, route_path).observe(elapsed)
        response.headers["X-Request-ID"] = request_id
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers.setdefault("Cache-Control", "no-store")
        if not request.url.path.startswith("/api/docs"):
            response.headers["Content-Security-Policy"] = (
                "default-src 'none'; frame-ancestors 'none'"
            )
        log.info(
            "request",
            extra={
                "fields": {
                    "request_id": request_id,
                    "method": request.method,
                    "path": request.url.path,
                    "status": response.status_code,
                    "ms": round(elapsed * 1000, 1),
                }
            },
        )
        return response
