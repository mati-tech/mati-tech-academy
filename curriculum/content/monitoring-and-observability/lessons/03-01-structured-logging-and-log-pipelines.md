---
title: Structured logging and log pipelines
module: 3
position: 1
minutes: 30
objectives:
  - Write structured logs with useful fields and levels
  - Avoid logging secrets and personal data
  - Collect, ship and store logs centrally
  - Query logs efficiently with LogQL
skills: [logging-tracing]
sources:
  - title: "Grafana Loki documentation: LogQL"
    url: https://grafana.com/docs/loki/latest/query/
  - title: "OWASP Logging Cheat Sheet"
    url: https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html
  - title: "The Twelve-Factor App: Logs"
    url: https://12factor.net/logs
---

## Why this matters

When a customer says "my payment failed at 9:14", logs are where you find out what happened to **that** request. But logs that are unstructured, scattered across servers, or full of noise are nearly useless under pressure, and logs containing passwords or ID numbers become a security incident of their own.

## Structured logs

Write each event as **key/value fields** (usually JSON, one object per line) to **stdout**, and let the platform collect it:

```python
import json, logging, sys, time, uuid

class JsonFormatter(logging.Formatter):
    def format(self, record):
        entry = {
            "time": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(record.created)),
            "level": record.levelname.lower(),
            "service": "checkout",
            "msg": record.getMessage(),
        }
        entry.update(getattr(record, "fields", {}))
        return json.dumps(entry)

handler = logging.StreamHandler(sys.stdout)
handler.setFormatter(JsonFormatter())
log = logging.getLogger("checkout")
log.addHandler(handler)
log.setLevel(logging.INFO)

request_id = uuid.UUID(int=0x4bf92f3577b34da6a3ce929d0e0e4736).hex      # normally from the trace context
log.warning("payment declined", extra={"fields": {
    "trace_id": request_id, "order_id": "A-1043", "provider": "mpay",
    "http_status": 402, "duration_ms": 812}})
log.debug("this is not shown at INFO level")
```

```text
{"time": "2026-12-12T11:28:19Z", "level": "warning", "service": "checkout", "msg": "payment declined", "trace_id": "4bf92f3577b34da6a3ce929d0e0e4736", "order_id": "A-1043", "provider": "mpay", "http_status": 402, "duration_ms": 812}
```

(The time is the moment you run it.) Libraries such as **structlog** (Python), **zap**/**slog** (Go), **pino** (Node.js) and **Serilog** (.NET) do this well.

Good fields: timestamp (UTC, ISO 8601), level, service, version, environment, **trace_id/span_id**, request or correlation ID, route, status, duration, and domain IDs (order, account) that help you find events. Use the **same field names** across services.

## Levels

- `error`: something failed and needs attention.
- `warn`: unexpected but handled (retry succeeded, fallback used).
- `info`: important business or lifecycle events (started, order placed).
- `debug`: detail for development; off in production or enabled temporarily for one service.

Don't log every successful request at `info` from every layer: metrics count those more cheaply. Log errors with enough context to act on them, once.

## Never log

Passwords, tokens, API keys, session cookies, full card numbers, national ID numbers, health information, or full request bodies with personal data. Mask or omit them (`card_last4`), and remember that logs are often kept longer and accessed by more people than the database. Data protection law applies to logs too.

## The pipeline

```text
apps (stdout) ─► node agent (Fluent Bit, Vector, Grafana Alloy, OTel Collector)
                  parse, add labels (host, namespace, pod), drop noise, mask secrets
              ─► storage (Loki, Elasticsearch/OpenSearch, cloud logging)
              ─► query and alert (Grafana, Kibana)
```

- **Loki** indexes only labels (service, namespace, level) and stores log lines compressed, which makes it cheap; you filter content at query time.
- **Elasticsearch/OpenSearch** index every field for fast full-text search, at higher cost.
- Set **retention** per log type (for example 14 days for application logs, a year or more for audit logs) and archive to object storage if needed.

## Querying with LogQL

```logql
{service="checkout", env="prod"} |= "payment declined"
{service="checkout"} | json | http_status >= 500 | line_format "{{.order_id}} {{.msg}}"
{service="checkout"} | json | trace_id="4bf92f3577b34da6a3ce929d0e0e4736"
sum by (provider) (count_over_time({service="checkout"} | json | msg="payment declined" [5m]))
```

The last one turns logs into a metric, useful for exploration; for permanent alerting, prefer real metrics in the code.

## Common mistakes

- **Plain text with inconsistent formats** in every service.
- **Writing log files inside containers** instead of stdout.
- **Secrets and personal data in logs.**
- **Logging so much** that storage costs explode and real errors drown.

## Try it

1. Rewrite this log line as a structured log: `ERROR 2026-03-14 09:14 Payment for order A-1043 failed (mpay returned 402) after 812ms`.
2. Which fields would you add to every log line so you can jump from a trace to its logs?

Possible answers: 1. `{"time":"2026-03-14T09:14:00Z","level":"error","service":"checkout","msg":"payment failed","order_id":"A-1043","provider":"mpay","http_status":402,"duration_ms":812}`. 2. `trace_id` and `span_id` (from the OpenTelemetry context), plus `service` and `version`; Grafana can then link a span to logs with the same trace ID.

## Summary

- Write structured JSON logs to stdout with consistent fields, including trace IDs.
- Use levels deliberately; let metrics count routine events.
- Never log secrets or unnecessary personal data.
- Ship logs with an agent to Loki, Elasticsearch or a cloud service, set retention, and query with LogQL or similar.

## Key terms

- **Structured logging:** Logging events as named fields.
- **Log level:** The severity of a log event.
- **Correlation ID:** An identifier linking all events of one request.
- **Log shipper/agent:** A program that collects and forwards logs.
- **Retention:** How long logs are kept.
- **LogQL:** Loki's query language.
