---
title: Distributed tracing with OpenTelemetry
module: 3
position: 2
minutes: 35
objectives:
  - Explain traces, spans, attributes, status and context propagation
  - Instrument a Python service automatically and manually with OpenTelemetry
  - Run the OpenTelemetry Collector and a trace backend
  - Choose a sampling strategy
skills: [logging-tracing]
sources:
  - title: "OpenTelemetry: Python getting started"
    url: https://opentelemetry.io/docs/languages/python/getting-started/
  - title: "OpenTelemetry: Collector"
    url: https://opentelemetry.io/docs/collector/
  - title: "W3C Trace Context"
    url: https://www.w3.org/TR/trace-context/
  - title: "OpenTelemetry: Sampling"
    url: https://opentelemetry.io/docs/concepts/sampling/
---

## Why this matters

In a system of many services, a slow request might be slow because of any of them, or because of a database or external API several hops away. Metrics say "checkout p99 doubled"; a **trace** shows the one span in the chain that takes 800 ms. Tracing turns guessing into looking.

## Concepts

- A **trace** has a 128-bit **trace ID**; it's a tree of **spans**.
- A **span** has a name (`POST /checkout`, `SELECT orders`), start and end time, a **parent span ID**, **attributes** (`http.route`, `db.system`, `order.id`), **events** (an exception at a point in time) and a **status** (OK or ERROR).
- **Span kinds:** server, client, internal, producer, consumer.
- **Context propagation:** the caller sends the trace context to the next service, over HTTP in the W3C `traceparent` header:

```text
traceparent: 00-4bf92f3577b34da6a3ce929d0e0e4736-00f067aa0ba902b7-01
             version-trace-id-------------------parent-span-id--flags (01 = sampled)
```

Through message queues, the context goes in message headers.

- **Semantic conventions** standardise attribute names (`http.request.method`, `http.response.status_code`, `db.system`, `service.name`) so tools understand them.

## Automatic instrumentation

OpenTelemetry can instrument common libraries (web frameworks, HTTP clients, database drivers) without code changes:

```bash
pip install opentelemetry-distro opentelemetry-exporter-otlp
opentelemetry-bootstrap -a install          # installs instrumentations for the libraries you use

export OTEL_SERVICE_NAME=checkout
export OTEL_RESOURCE_ATTRIBUTES=service.version=1.4.0,deployment.environment=prod
export OTEL_EXPORTER_OTLP_ENDPOINT=http://otel-collector:4317
export OTEL_TRACES_SAMPLER=parentbased_traceidratio
export OTEL_TRACES_SAMPLER_ARG=0.1
opentelemetry-instrument python app.py
```

Every incoming request, outgoing HTTP call and database query now produces spans, and the `traceparent` header is added to outgoing calls automatically. Similar agents exist for Java, .NET, Node.js and Go (via eBPF or libraries).

## Manual spans for your own logic

```python
from opentelemetry import trace

tracer = trace.get_tracer("checkout")

def place_order(cart, customer):
    with tracer.start_as_current_span("place_order") as span:
        span.set_attribute("order.items", len(cart.items))
        span.set_attribute("customer.tier", customer.tier)       # low-cardinality is fine; avoid personal data
        try:
            reserve_stock(cart)                                   # auto-instrumented HTTP call: child span
            charge(customer, cart.total)
        except PaymentDeclined as exc:
            span.record_exception(exc)
            span.set_status(trace.Status(trace.StatusCode.ERROR, "payment declined"))
            raise
```

Add spans around meaningful steps (pricing, fraud checks, PDF generation), not every function.

## The Collector and backends

The **OpenTelemetry Collector** receives telemetry (OTLP and many other formats), processes it (batching, filtering, adding attributes, removing sensitive data, sampling) and exports it to one or more backends:

```yaml
# otel-collector.yaml
receivers:
  otlp:
    protocols:
      grpc: { endpoint: 0.0.0.0:4317 }
      http: { endpoint: 0.0.0.0:4318 }
processors:
  batch: {}
  attributes/scrub:
    actions:
      - { key: http.request.header.authorization, action: delete }
exporters:
  otlp/jaeger:
    endpoint: jaeger:4317
    tls: { insecure: true }
service:
  pipelines:
    traces:
      receivers: [otlp]
      processors: [attributes/scrub, batch]
      exporters: [otlp/jaeger]
```

Backends: **Jaeger** and **Grafana Tempo** (open source), or commercial platforms. Run Jaeger locally with `docker run -p 16686:16686 -p 4317:4317 jaegertracing/jaeger:2.1.0` and open http://localhost:16686 to search traces by service, duration or attributes.

## Sampling

Tracing every request is expensive at high traffic.

- **Head sampling:** decide at the start of the trace (for example 10% with `parentbased_traceidratio`, so all services follow the root's decision). Simple and cheap, but may drop the interesting traces.
- **Tail sampling** (in the Collector): wait until the trace is complete, then keep all errors and slow traces and a percentage of the rest. Better results; the Collector needs memory and all spans of a trace must reach the same Collector.

## Common mistakes

- **Broken propagation** (a proxy or queue drops `traceparent`), giving disconnected fragments.
- **No `service.name`**, so everything appears as "unknown_service".
- **Personal data in span attributes.**
- **Spans for every tiny function**, making traces unreadable and costly.

## Try it

1. A trace shows `api-gateway` and `checkout` spans, but calls from `checkout` to `payments` appear as separate traces. What's the likely cause?
2. You get 2,000 requests per second and can store about 5% of traces. Which sampling would you choose, and what would you always keep?

Possible answers: 1. Context isn't propagated on that call: the HTTP client used by checkout isn't instrumented (or a proxy strips the header), so payments starts a new trace. Instrument the client library or inject the context manually. 2. Tail sampling in the Collector: keep 100% of traces with errors and those above the latency target, plus a probabilistic share of the rest so the total stays around 5%. (Head sampling at 5% is the simpler fallback.)

## Summary

- Traces are trees of spans with IDs, attributes, events and status, linked across services by propagated context (W3C traceparent).
- OpenTelemetry auto-instrumentation covers frameworks and clients; add manual spans for key business steps.
- The Collector receives, processes, scrubs and exports telemetry to Jaeger, Tempo or others.
- Sample with head or tail strategies; keep errors and slow traces.

## Key terms

- **Span:** A timed operation in a trace.
- **Trace context / traceparent:** The identifiers passed between services.
- **Auto-instrumentation:** Telemetry added to libraries without code changes.
- **OpenTelemetry Collector:** A service that receives, processes and exports telemetry.
- **Head / tail sampling:** Deciding at the start / after completion which traces to keep.
- **Semantic conventions:** Standard attribute names in OpenTelemetry.
