---
title: Metrics, logs and traces
module: 1
position: 2
minutes: 30
objectives:
  - Describe metrics, logs and traces and what each is good at
  - Explain labels, cardinality and sampling
  - Choose the right signal for an operational question
skills: [metrics-monitoring, logging-tracing]
sources:
  - title: "OpenTelemetry: Signals"
    url: https://opentelemetry.io/docs/concepts/signals/
  - title: "Prometheus documentation: Data model"
    url: https://prometheus.io/docs/concepts/data_model/
  - title: "OpenTelemetry: Traces"
    url: https://opentelemetry.io/docs/concepts/signals/traces/
---

## Why this matters

Each kind of telemetry answers different questions at a different cost. Metrics tell you **that** something is wrong cheaply; logs tell you **what** happened in detail; traces show **where** in a chain of services time was spent. Using the right one saves time during incidents and money on storage.

## Metrics

A **metric** is a number measured over time, identified by a name and **labels**:

```text
http_requests_total{service="checkout", method="POST", status="500"}  1027
node_filesystem_avail_bytes{mountpoint="/"}                            8.2e9
http_request_duration_seconds_bucket{le="0.5"}                         9840
```

- **Cheap** to store and query (a few bytes per sample), kept for months.
- Great for **dashboards, trends and alerts**: rates, error ratios, percentiles, saturation.
- **Aggregated**: they tell you 2% of checkouts fail, not which customer or why.

**Cardinality** is the number of distinct label combinations. `status` has a handful of values; `user_id` has millions. Every combination is a separate time series, so high-cardinality labels can overload metric systems. Keep labels bounded (service, route template, status class, region), never IDs, emails or full URLs.

## Logs

A **log** is a timestamped record of an event:

```json
{"time":"2026-03-14T09:12:03.412Z","level":"error","service":"checkout","trace_id":"4bf92f3577b34da6a3ce929d0e0e4736","order_id":"A-1043","msg":"payment declined","provider":"mpay","http_status":402,"duration_ms":812}
```

- **Rich detail** about individual events: errors with context, audit records, business events.
- Can have any number of fields, including high-cardinality ones like order IDs.
- **Expensive** at scale (every request can produce several lines); usually kept for days or weeks.
- Best when **structured** (JSON) so they can be filtered and aggregated (module 3).

## Traces

A **trace** follows one request through all the services it touches. It's made of **spans**: timed operations with a name, start, duration, attributes and a parent.

```text
trace 4bf92f35…   POST /checkout                       920 ms
├── api-gateway   authenticate                          15 ms
├── checkout      create_order                         880 ms
│   ├── postgres  INSERT orders                         12 ms
│   ├── inventory reserve_items (HTTP)                  40 ms
│   └── payments  charge (HTTP)                        812 ms   ← here
│       └── mpay  POST /v2/charges (external)          805 ms
└── notification  enqueue_email                          3 ms
```

- Shows **where time goes** and how services depend on each other.
- Needs **context propagation**: each service passes the trace ID to the next (W3C `traceparent` HTTP header).
- High volume, so usually **sampled** (keep, say, 10% of normal requests and all errors or slow ones).

## Other signals

- **Events/changes:** deployments, configuration changes, feature flags; overlaid on dashboards they explain many incidents ("errors started at the 14:02 deploy").
- **Profiles:** continuous profiling shows which functions use CPU and memory (Pyroscope, Parca).
- **Real user monitoring and synthetics** (module 5).

## Which signal for which question?

| Question | Signal |
| --- | --- |
| Is the error rate higher than normal? | Metrics |
| Is the disk going to fill up this week? | Metrics |
| Why did order A-1043 fail? | Logs (find by order ID), then its trace |
| Which service makes checkout slow? | Traces |
| Did latency change after the 14:02 release? | Metrics + deployment events |
| Who changed this user's permissions? | Audit logs |

A typical investigation goes **metrics → traces → logs**: a dashboard shows the problem, an example trace shows where, the logs of that span show why.

## Common mistakes

- **User IDs or full URLs as metric labels**, exploding cardinality.
- **Unstructured log lines** that can't be filtered.
- **Logging everything at debug level** in production.
- **Traces without propagation**, so each service shows a separate, useless fragment.

## Try it

1. Which label set is safer for `http_requests_total`: `{route="/orders/:id", status="2xx"}` or `{url="/orders/98123?ref=sms", user="sara@example.com"}`? Why?
2. Customers report that "sometimes checkout is slow". Which signals do you use, in which order?

Possible answers: 1. The first: route templates and status classes have few values; full URLs and user emails create a new time series for almost every request (high cardinality) and put personal data in metrics. 2. Metrics first (latency percentiles for checkout over time: how often and when), then traces of slow checkouts (which span takes the time), then logs from that service and time (why: errors, retries, timeouts).

## Summary

- Metrics: cheap numbers over time with labels, for dashboards and alerts; watch cardinality.
- Logs: detailed event records, best structured; more expensive.
- Traces: request paths as spans across services, with context propagation and sampling.
- Investigate from metrics to traces to logs, and overlay change events.

## Key terms

- **Metric / time series:** A measurement over time / one metric name with one set of label values.
- **Label:** A key/value dimension on a metric.
- **Cardinality:** The number of distinct label combinations.
- **Structured log:** A log record with named fields, such as JSON.
- **Trace / span:** A request's whole journey / one timed operation within it.
- **Sampling:** Keeping only a portion of traces.
