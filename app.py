import json
import os
from datetime import datetime, timezone
from pathlib import Path
from time import perf_counter

from flask import Flask, Response, g, request
from prometheus_client import CONTENT_TYPE_LATEST, Counter, Histogram, generate_latest

app = Flask(__name__)
requests_total = Counter("lab_http_requests_total", "Solicitudes HTTP", ["route", "status"])
duration = Histogram("lab_http_request_duration_seconds", "Duración HTTP", ["route"])


@app.before_request
def start_request():
    g.started = perf_counter()


@app.after_request
def record_response(response):
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["Content-Security-Policy"] = "default-src 'none'; frame-ancestors 'none'; base-uri 'none'"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Referrer-Policy"] = "no-referrer"
    route = request.endpoint or "not_found"
    if route not in {"metrics", "health"}:
        elapsed = perf_counter() - g.started
        status = response.status_code
        requests_total.labels(route, status).inc()
        duration.labels(route).observe(elapsed)
        destination = os.environ.get("LAB_LOG_PATH")
        if destination:
            event = {
                "@timestamp": datetime.now(timezone.utc).isoformat(),
                "service": "flask-lab",
                "route": route,
                "method": request.method,
                "status": status,
                "duration_ms": round(elapsed * 1000, 2),
            }
            with Path(destination).open("a", encoding="utf-8") as log:
                log.write(json.dumps(event) + "\n")
    return response


@app.get("/")
@app.get("/hello")
def hello():
    name = request.args.get("name", "World")
    return Response(f"Hello, {name}!", content_type="text/plain; charset=utf-8")


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/metrics")
def metrics():
    return Response(generate_latest(), content_type=CONTENT_TYPE_LATEST)
