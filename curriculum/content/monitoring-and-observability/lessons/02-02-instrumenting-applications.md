---
title: Instrumenting applications
module: 2
position: 2
minutes: 35
objectives:
  - Add RED metrics to a web service with a Prometheus client library
  - Choose metric types, names, units and labels well
  - Instrument background jobs, queues and business events
  - Use OpenTelemetry metrics as a vendor-neutral alternative
skills: [metrics-monitoring]
sources:
  - title: "Prometheus documentation: Instrumentation best practices"
    url: https://prometheus.io/docs/practices/instrumentation/
  - title: "Prometheus documentation: Metric and label naming"
    url: https://prometheus.io/docs/practices/naming/
  - title: "prometheus/client_python"
    url: https://prometheus.github.io/client_python/
---

## Why this matters

Exporters show how servers and databases behave, but only your code knows whether a checkout succeeded, how long a PDF took to generate, or how many messages are waiting. Instrumenting your own application turns "the server looks fine" into "payments via provider X fail 12% of the time".

## RED metrics in a Python web app

With `pip install prometheus-client` (Flask here; FastAPI and Django work the same way):

```python
import time
from flask import Flask, request, g
from prometheus_client import Counter, Histogram, Gauge, generate_latest, CONTENT_TYPE_LATEST

app = Flask(__name__)

REQUESTS = Counter("http_requests_total", "HTTP requests", ["method", "route", "status"])
LATENCY = Histogram("http_request_duration_seconds", "Request duration", ["method", "route"],
                    buckets=(0.05, 0.1, 0.25, 0.5, 1, 2.5, 5))
IN_PROGRESS = Gauge("http_requests_in_progress", "Requests being handled")

@app.before_request
def start_timer():
    g.start = time.perf_counter()
    IN_PROGRESS.inc()

@app.after_request
def record(response):
    route = request.url_rule.rule if request.url_rule else "unmatched"   # template like /orders/<id>
    LATENCY.labels(request.method, route).observe(time.perf_counter() - g.start)
    REQUESTS.labels(request.method, route, str(response.status_code)).inc()
    IN_PROGRESS.dec()
    return response

@app.get("/metrics")
def metrics():
    return generate_latest(), 200, {"Content-Type": CONTENT_TYPE_LATEST}

@app.get("/orders/<order_id>")
def get_order(order_id):
    return {"id": order_id}
```

Key details:

- Label by the **route template** (`/orders/<order_id>`), not the actual path, to keep cardinality low.
- Unmatched paths (404 scanners) go into one `unmatched` bucket.
- Choose histogram **buckets** around your latency goals.
- Many frameworks have ready-made middleware (for example `prometheus-fastapi-instrumentator`, `django-prometheus`), and OpenTelemetry auto-instrumentation (lesson 3.2) produces standard HTTP metrics too.

## Naming and units

- `snake_case`, a prefix for the application or domain, and the **unit** as a suffix in base units: `_seconds`, `_bytes`, `_total` for counters (`payments_processed_total`, `report_generation_seconds`, `upload_size_bytes`).
- Don't put label values in the name (`http_requests_500_total` ✗); use labels (`status="500"`).
- Labels: few, bounded values; the same names across services (`service`, `route`, `status`, `method`). Status classes (`2xx`, `5xx`) are often enough.
- Initialise known label combinations (for example with zero) so `rate()` doesn't see a missing series as "no errors".

## Beyond HTTP

```python
from prometheus_client import Counter, Histogram, Gauge

JOBS = Counter("report_jobs_total", "Report jobs processed", ["result"])          # result: success | failure
JOB_TIME = Histogram("report_job_duration_seconds", "Report job duration")
QUEUE = Gauge("report_queue_depth", "Jobs waiting in the queue")
LAST_SUCCESS = Gauge("report_last_success_timestamp_seconds", "Unix time of last successful run")
PAYMENTS = Counter("payments_total", "Payments", ["provider", "result"])

def process(job):
    with JOB_TIME.time():                    # measures the block's duration
        try:
            build_report(job)
            JOBS.labels("success").inc()
            LAST_SUCCESS.set_to_current_time()
        except Exception:
            JOBS.labels("failure").inc()
            raise
```

- **Queues:** depth (gauge) and age of the oldest message tell you about backlog.
- **Batch jobs:** a "last success timestamp" gauge allows an alert like "the nightly import hasn't succeeded for 26 hours": `time() - report_last_success_timestamp_seconds > 26 * 3600`. Short-lived jobs that can't be scraped can push to a **Pushgateway**.
- **Business events:** orders, sign-ups, payments by provider and result.
- **Dependencies:** latency and errors of calls to databases and external APIs (from the caller's side).

## OpenTelemetry metrics

OpenTelemetry has its own metrics API (counters, histograms, gauges) and SDKs for most languages; the **OpenTelemetry Collector** can expose them to Prometheus or send them via OTLP to any backend. Prometheus 3 accepts OTLP directly. Use OpenTelemetry if you want one vendor-neutral way to produce metrics, traces and logs; use the Prometheus client for simple Prometheus-only setups.

## Common mistakes

- **Raw URLs, user IDs or error messages as label values.**
- **Inconsistent names** across services (`latency_ms` here, `request_time` there).
- **Milliseconds in one service, seconds in another.**
- **Only measuring success**, so failures are invisible.

## Try it

1. Name the metrics (type, name, labels) you'd add to a service that sends SMS through two providers.
2. How do you alert if a nightly backup job hasn't succeeded in the last 26 hours?

Possible answers: 1. Counter `sms_sent_total{provider, result}` (result: delivered/failed/rejected), histogram `sms_send_duration_seconds{provider}`, gauge `sms_queue_depth`, and maybe counter `sms_retries_total{provider}`. 2. Export a gauge `backup_last_success_timestamp_seconds` set when the job succeeds (via Pushgateway or a textfile collector), and alert on `time() - backup_last_success_timestamp_seconds > 26 * 3600` (plus an alert if the metric is absent).

## Summary

- Instrument RED for every endpoint, labelled by route template, method and status.
- Name metrics in snake_case with base units and `_total` for counters; keep labels few and consistent.
- Instrument jobs (duration, result, last success), queues (depth, age), dependencies and business events.
- OpenTelemetry offers vendor-neutral metrics alongside traces and logs.

## Key terms

- **Instrumentation:** Code that records telemetry about an application.
- **Client library:** A library for defining and exposing metrics.
- **Route template:** The pattern of an endpoint, such as `/orders/<id>`.
- **Pushgateway:** A component that holds metrics pushed by short-lived jobs.
- **OTLP:** The OpenTelemetry protocol for sending telemetry.
