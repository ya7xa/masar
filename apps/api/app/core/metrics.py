"""Prometheus metrics. /metrics is served on the API container only; the edge proxy never
routes it, so it is reachable from the monitoring network and not from the internet."""

from prometheus_client import CONTENT_TYPE_LATEST, Counter, Histogram, generate_latest
from starlette.responses import Response

REQUESTS = Counter("masar_http_requests_total", "HTTP requests", ["method", "route", "status"])
LATENCY = Histogram(
    "masar_http_request_seconds",
    "HTTP request latency",
    ["method", "route"],
    buckets=(0.01, 0.025, 0.05, 0.1, 0.2, 0.3, 0.5, 1, 2, 5),
)


def metrics_response() -> Response:
    return Response(generate_latest(), media_type=CONTENT_TYPE_LATEST)
