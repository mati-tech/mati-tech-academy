---
title: Observability and operability
module: 4
position: 3
minutes: 30
objectives:
  - Design logs, metrics and traces
  - Define SLOs as architecture requirements
  - Plan deployment and operability
skills: [architecture-quality-tradeoffs]
sources:
  - title: "OpenTelemetry documentation"
    url: https://opentelemetry.io/docs/
  - title: "Google SRE workbook: Implementing SLOs"
    url: https://sre.google/workbook/implementing-slos/
  - title: "The Twelve-Factor App"
    url: https://12factor.net/
---

## Why this matters

An architecture that can't be observed can't be operated: when users report "it's slow", someone must find which of twenty components is responsible, at 3 a.m., quickly. Observability, deployability and operability are **architecture characteristics**: they're cheap to design in and expensive to retrofit.

## Three signals, one context

| Signal | Answers | Design choices |
|---|---|---|
| **Logs** | What exactly happened in this request? | Structured (JSON), with request/trace IDs, levels, no sensitive data |
| **Metrics** | How is the system behaving overall? | RED for services (Rate, Errors, Duration), USE for resources (Utilisation, Saturation, Errors), business metrics (orders per minute) |
| **Traces** | Where did the time go across services? | Distributed tracing with context propagated through HTTP headers (W3C `traceparent`) and message metadata |

**OpenTelemetry** has become the standard for instrumenting all three with vendor-neutral APIs and exporters (to Prometheus, Grafana, Jaeger, Elastic, Datadog and others). Architects decide the conventions: required attributes, correlation IDs through events, sampling strategies, retention and cost.

## SLOs as requirements

Turn quality attributes (lesson 1.2) into **service level objectives** measured from real traffic:

- **SLI** (indicator): for example the proportion of checkout requests that succeed in under 1 s.
- **SLO** (objective): 99.5% over 28 days.
- **Error budget**: the 0.5% allowed failure, which guides trade-offs between shipping features and reliability work.

```python
requests_28d = 4_200_000
slo = 0.995
budget = requests_28d * (1 - slo)
bad_so_far, days_elapsed = 15_400, 10
burn_rate = (bad_so_far / budget) / (days_elapsed / 28)
print(f"error budget: {budget:,.0f} bad requests in 28 days")
print(f"used after {days_elapsed} days: {bad_so_far / budget:.0%} of budget; burn rate {burn_rate:.2f}x")
print("action:", "freeze risky launches, focus on reliability" if burn_rate > 1 else "on track, keep shipping")
```

```text
error budget: 21,000 bad requests in 28 days
used after 10 days: 73% of budget; burn rate 2.05x
action: freeze risky launches, focus on reliability
```

Alert on **SLO burn rates** (budget being consumed too fast) rather than on every CPU spike: alerts should mean users are affected or soon will be.

## Operability by design

- **Health endpoints** (liveness and readiness) and graceful shutdown.
- **Configuration** from the environment, the same artefact in every environment (Twelve-Factor).
- **Deployability**: automated pipelines, small frequent releases, **feature flags**, blue-green or canary deployments, and database migrations that are backwards compatible (expand–contract) so code and schema can change independently.
- **Runbooks** and dashboards per service, owned by the team that builds it ("you build it, you run it").
- **Capacity planning** and load tests for the scenarios in the utility tree.

## Common mistakes

- **Unstructured logs** without correlation IDs.
- **No tracing** across asynchronous hops.
- **Alerting on causes** (CPU) instead of symptoms (SLO burn).
- **Big-bang releases** and schema changes that require downtime.
- **Observability added after launch**, when incidents have already happened.

## Try it

Define observability requirements for a new enrolment service.

Possible answer: OpenTelemetry instrumentation for HTTP handlers, database calls and event publishing/consuming, with `trace_id` in all logs and in event metadata; RED metrics per endpoint plus business metrics (enrolments per hour, payment failures); SLO: 99.9% of enrolment requests succeed in under 800 ms over 28 days, with burn-rate alerts at 2× and 10×; dashboards and a runbook for common failures (payment provider down, broker lag); readiness checks including database and broker connectivity; canary releases with automatic rollback on SLO regression.

## Summary

- Design logs, metrics and traces together with shared context, preferably with OpenTelemetry.
- Express quality goals as SLIs and SLOs, use error budgets to balance features and reliability, and alert on burn rates.
- Build operability in: health checks, environment configuration, safe deployments, backwards-compatible migrations and runbooks.

## Key terms

- **Observability:** The ability to understand internal state from external outputs.
- **Distributed tracing:** Following a request across services.
- **SLI / SLO:** Service level indicator / objective.
- **Error budget:** The allowed amount of unreliability under an SLO.
- **Burn rate:** How fast the error budget is being consumed.
- **Expand–contract migration:** Changing schemas in compatible steps.
