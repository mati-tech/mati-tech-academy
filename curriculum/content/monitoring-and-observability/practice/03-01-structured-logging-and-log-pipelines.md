---
title: Logs and traces for two services
kind: homework
submit: [link, text]
points: 25
minutes: 180
---

## Task

Build two small services (for example `frontend` calling `orders` over HTTP) in any language:

1. Emit **structured JSON logs** to stdout with time, level, service, version, trace_id, span_id and at least one domain field. No secrets.
2. Instrument both with **OpenTelemetry** (auto-instrumentation plus at least one manual span with attributes), sending traces through an **OpenTelemetry Collector** to Jaeger or Tempo.
3. Ship logs to **Loki** (with Grafana Alloy, Fluent Bit or Promtail) and query them with LogQL.
4. Show one request as a single trace spanning both services, then find its log lines in Loki by trace ID.
5. Add a Collector processor that removes an attribute you consider sensitive (for example an `Authorization` header or user email) and show it's gone.
6. Make one call fail and show the span's error status and the matching error log.

## What to hand in

A link to the repository (Compose file, services, Collector and agent configuration) and a text answer with screenshots or output for steps 3–6.

## How it's graded

| Criterion | Points |
| --- | --- |
| Structured logs with consistent fields and no secrets | 5 |
| Traces propagate across both services | 6 |
| Logs shipped and queried with LogQL | 4 |
| Trace-to-logs correlation demonstrated | 4 |
| Sensitive attribute scrubbed in the Collector | 3 |
| Error visible in trace and logs | 3 |
