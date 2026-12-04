"""Capture normal HTTP responses for the offline ZAP job in Jenkins."""

from datetime import datetime, timezone
from http.client import HTTPConnection
import json
from pathlib import Path
from time import perf_counter


HOST = "app:5000"
BASE_URL = f"http://{HOST}"


def capture(route, query):
    connection = HTTPConnection("app", 5000, timeout=10)
    started = datetime.now(timezone.utc).isoformat(timespec="milliseconds")
    clock = perf_counter()
    try:
        connection.request("GET", route, headers={"Accept-Encoding": "identity"})
        sent = perf_counter()
        response = connection.getresponse()
        received = perf_counter()
        body = response.read()
        finished = perf_counter()
        if response.status != 200:
            raise RuntimeError(f"GET {route}: HTTP {response.status}")

        return {
            "startedDateTime": started,
            "time": (finished - clock) * 1000,
            "request": {
                "method": "GET",
                "url": BASE_URL + route,
                "httpVersion": "HTTP/1.1",
                "headers": [
                    {"name": "Host", "value": HOST},
                    {"name": "Accept-Encoding", "value": "identity"},
                ],
                "queryString": query,
                "cookies": [],
                "headersSize": -1,
                "bodySize": 0,
            },
            "response": {
                "status": response.status,
                "statusText": response.reason,
                "httpVersion": {10: "HTTP/1.0", 11: "HTTP/1.1"}[response.version],
                "headers": [
                    {"name": name, "value": value}
                    for name, value in response.getheaders()
                    if name.lower() not in {"set-cookie", "authorization", "proxy-authorization"}
                ],
                "cookies": [],
                "content": {
                    "size": len(body),
                    "mimeType": response.getheader("Content-Type"),
                    "text": body.decode("utf-8"),
                },
                "redirectURL": "",
                "headersSize": -1,
                "bodySize": len(body),
            },
            "cache": {},
            "timings": {
                "send": (sent - clock) * 1000,
                "wait": (received - sent) * 1000,
                "receive": (finished - received) * 1000,
            },
        }
    finally:
        connection.close()


def main():
    output = Path("reportes/zap").resolve()
    output.mkdir(parents=True, exist_ok=True)
    har = output / "trafico.har"
    entries = [capture("/health", []), capture("/hello?name=TEST", [{"name": "name", "value": "TEST"}])]
    archive = {"log": {"version": "1.2", "creator": {"name": "EV3 Jenkins", "version": "1"}, "entries": entries}}
    har.write_text(json.dumps(archive, indent=2) + "\n", encoding="utf-8")

    plan = {
        "env": {"contexts": [{"name": "Flask local", "urls": [BASE_URL]}]},
        "jobs": [
            {"type": "import", "parameters": {"type": "har", "fileName": str(har), "sendRequests": False}},
            {"type": "passiveScan-wait", "parameters": {"maxDuration": 2}},
            {"type": "report", "parameters": {
                "template": "traditional-html", "reportDir": str(output), "reportFile": "zap.html",
                "reportTitle": "EV3 Flask - Análisis pasivo de ZAP",
            }},
        ],
    }
    (output / "plan.json").write_text(json.dumps(plan, indent=2) + "\n", encoding="utf-8")
    print("HAR generado con 2 respuestas HTTP 200 de Flask.")


if __name__ == "__main__":
    main()
