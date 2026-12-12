---
title: Prometheus and PromQL
module: 2
position: 1
minutes: 40
objectives:
  - Explain how Prometheus discovers, scrapes and stores metrics
  - Distinguish counters, gauges, histograms and summaries
  - Write PromQL queries with rate, sum by, ratios and histogram_quantile
  - Run Prometheus locally and explore its targets
skills: [metrics-monitoring]
sources:
  - title: "Prometheus documentation: Getting started"
    url: https://prometheus.io/docs/prometheus/latest/getting_started/
  - title: "Prometheus documentation: Querying basics"
    url: https://prometheus.io/docs/prometheus/latest/querying/basics/
  - title: "Prometheus documentation: Metric types"
    url: https://prometheus.io/docs/concepts/metric_types/
  - title: "Prometheus documentation: Histograms and summaries"
    url: https://prometheus.io/docs/practices/histograms/
---

## Why this matters

Prometheus is the most widely used open-source metrics system, the standard in Kubernetes, and its query language **PromQL** is also used by Grafana Mimir, Thanos, VictoriaMetrics, Amazon Managed Prometheus and others. Being able to write a correct PromQL query is a core skill for anyone running services.

## How Prometheus works

- Applications and **exporters** expose metrics as text on an HTTP endpoint, usually `/metrics`.
- Prometheus **scrapes** (pulls) every target at an interval (often 15–30 s), found through static lists or **service discovery** (Kubernetes, cloud APIs, DNS, Consul).
- Samples are stored in a local time-series database (days to weeks); long-term storage uses remote write to Mimir, Thanos or a managed service.
- **Rules** precompute queries (recording rules) and evaluate **alerts**, sent to **Alertmanager** (module 4).

Run it locally:

```yaml
# compose.yaml
services:
  prometheus:
    image: prom/prometheus:v3.1.0
    ports: ["9090:9090"]
    volumes: ["./prometheus.yml:/etc/prometheus/prometheus.yml:ro"]
  node-exporter:
    image: prom/node-exporter:v1.8.2
```

```yaml
# prometheus.yml
global:
  scrape_interval: 15s
scrape_configs:
  - job_name: prometheus
    static_configs: [{ targets: ["localhost:9090"] }]
  - job_name: node
    static_configs: [{ targets: ["node-exporter:9100"] }]
```

`docker compose up`, then open http://localhost:9090: **Status → Targets** shows each target's health; the query page runs PromQL. Every target also gets a synthetic `up` metric (1 or 0).

## The exposition format and metric types

```text
# HELP http_requests_total Total HTTP requests.
# TYPE http_requests_total counter
http_requests_total{route="/checkout",status="200"} 10231
http_requests_total{route="/checkout",status="500"} 37
# TYPE queue_jobs_waiting gauge
queue_jobs_waiting 12
# TYPE http_request_duration_seconds histogram
http_request_duration_seconds_bucket{le="0.1"} 8120
http_request_duration_seconds_bucket{le="0.25"} 9790
http_request_duration_seconds_bucket{le="0.5"} 9990
http_request_duration_seconds_bucket{le="1"} 10220
http_request_duration_seconds_bucket{le="+Inf"} 10268
http_request_duration_seconds_sum 1532.4
http_request_duration_seconds_count 10268
```

- **Counter:** only goes up (resets to 0 on restart). Requests, errors, bytes sent. Never graph it raw; use `rate()`.
- **Gauge:** goes up and down. Temperature, queue length, memory in use.
- **Histogram:** counts observations into cumulative buckets (`le` = "less than or equal"), plus `_sum` and `_count`. Lets Prometheus compute percentiles across many instances. (Prometheus 3 also supports **native histograms** with automatic buckets.)
- **Summary:** percentiles computed in the client; can't be aggregated across instances, so prefer histograms.

## PromQL essentials

```promql
up                                              # instant vector: one value per series
http_requests_total{route="/checkout"}          # filter by labels (=, !=, =~ regex, !~)
rate(http_requests_total[5m])                   # per-second rate over 5 minutes (handles resets)
sum by (route) (rate(http_requests_total[5m]))  # requests/s per route, summed over instances

# error ratio for checkout
sum(rate(http_requests_total{route="/checkout", status=~"5.."}[5m]))
/
sum(rate(http_requests_total{route="/checkout"}[5m]))

# p95 latency per route from a histogram
histogram_quantile(0.95, sum by (le, route) (rate(http_request_duration_seconds_bucket[5m])))

# memory available as a percentage, per host
100 * node_memory_MemAvailable_bytes / node_memory_MemTotal_bytes

# predict whether the disk fills within 24 hours
predict_linear(node_filesystem_avail_bytes{mountpoint="/"}[6h], 24 * 3600) < 0
```

Key rules:

- **`rate()` first, then `sum`**: `sum(rate(x[5m]))`, never `rate(sum(x))` (summing raw counters breaks reset detection).
- Keep `le` in the `by` clause for `histogram_quantile`.
- Range windows should be at least 4× the scrape interval (for 15 s scrapes, `[1m]` minimum; `[5m]` is common).
- `increase(x[1h])` is rate × time: "how many in the last hour".

## How histogram_quantile estimates

It finds the bucket containing the requested rank and **interpolates linearly** inside it. With the buckets above:

```python
buckets = [(0.1, 8120), (0.25, 9790), (0.5, 9990), (1.0, 10220), (float("inf"), 10268)]

def histogram_quantile(q, buckets):
    total = buckets[-1][1]
    rank = q * total
    prev_le, prev_count = 0.0, 0
    for le, count in buckets:
        if count >= rank:
            if le == float("inf"):
                return prev_le                     # can't interpolate into +Inf
            return prev_le + (le - prev_le) * (rank - prev_count) / (count - prev_count)
        prev_le, prev_count = le, count

for q in (0.5, 0.95, 0.99):
    print(f"p{int(q*100)} ≈ {histogram_quantile(q, buckets):.3f} s")
```

```text
p50 ≈ 0.063 s
p95 ≈ 0.247 s
p99 ≈ 0.881 s
```

The estimate is only as good as the buckets: put bucket boundaries around your latency **targets** (for example 0.1, 0.25, 0.5, 1, 2.5 s).

## Common mistakes

- **Graphing raw counters** instead of `rate()`.
- **`rate()` after `sum()`**, or dropping `le` before `histogram_quantile`.
- **Summaries** when you need to aggregate across instances.
- **High-cardinality labels** (lesson 1.2) that slow or crash Prometheus.

## Try it

1. Write a query for the number of 5xx responses per second, per service.
2. Write a query for the p99 latency of all requests across all instances.

Possible answers: 1. `sum by (service) (rate(http_requests_total{status=~"5.."}[5m]))`. 2. `histogram_quantile(0.99, sum by (le) (rate(http_request_duration_seconds_bucket[5m])))`.

## Summary

- Prometheus scrapes `/metrics` endpoints found by service discovery, stores time series and evaluates rules.
- Counters (use `rate`), gauges, histograms (aggregatable percentiles) and summaries.
- PromQL: label filters, `rate`, `sum by`, ratios, `histogram_quantile` (keep `le`), `predict_linear`.
- Choose histogram buckets around your targets.

## Key terms

- **Scrape:** Prometheus fetching metrics from a target.
- **Exporter:** A program exposing metrics for a system that doesn't do it natively.
- **Counter / gauge / histogram:** Monotonic count / up-and-down value / bucketed distribution.
- **PromQL:** The Prometheus query language.
- **rate():** The per-second increase of a counter over a time window.
- **histogram_quantile():** Estimates a percentile from histogram buckets.
