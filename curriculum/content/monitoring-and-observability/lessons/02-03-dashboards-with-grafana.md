---
title: Dashboards with Grafana
module: 2
position: 3
minutes: 30
objectives:
  - Connect Grafana to Prometheus and build panels from PromQL
  - Use variables, units, thresholds and annotations
  - Design dashboards for different audiences and purposes
  - Keep dashboards maintainable
skills: [metrics-monitoring]
sources:
  - title: "Grafana documentation: Dashboards"
    url: https://grafana.com/docs/grafana/latest/dashboards/
  - title: "Grafana documentation: Dashboard best practices"
    url: https://grafana.com/docs/grafana/latest/dashboards/build-dashboards/best-practices/
  - title: "Grafana documentation: Variables"
    url: https://grafana.com/docs/grafana/latest/dashboards/variables/
---

## Why this matters

During an incident, people have seconds to understand what's happening. A good dashboard answers "is it broken, since when, how badly, where?" at a glance. A bad one (forty unlabelled graphs) slows everyone down.

## Setting up

Add Grafana to the Compose file from lesson 2.1:

```yaml
  grafana:
    image: grafana/grafana:11.4.0
    ports: ["3000:3000"]
    environment:
      GF_SECURITY_ADMIN_PASSWORD: ${GRAFANA_ADMIN_PASSWORD:?set it in .env}
```

Open http://localhost:3000, add a **Prometheus data source** with URL `http://prometheus:9090`, then create a dashboard. Grafana can also query Loki (logs), Tempo/Jaeger (traces), SQL databases, cloud monitoring and more, in the same dashboard.

## A RED dashboard for a service

| Panel | Query | Settings |
| --- | --- | --- |
| Requests/s by route | `sum by (route) (rate(http_requests_total{service="$service"}[$__rate_interval]))` | Time series, unit req/s |
| Error % | `100 * sum(rate(http_requests_total{service="$service",status=~"5.."}[$__rate_interval])) / sum(rate(http_requests_total{service="$service"}[$__rate_interval]))` | Unit percent, threshold red at 1 |
| Latency p50/p95/p99 | `histogram_quantile(0.95, sum by (le) (rate(http_request_duration_seconds_bucket{service="$service"}[$__rate_interval])))` (one query per percentile) | Unit seconds |
| Saturation | CPU and memory of the service's Pods or hosts; DB connection pool use | Unit percent |
| Current error rate | Same as error % | Stat panel with colour thresholds |

- **`$service`** is a **variable** (Dashboard settings → Variables → Query: `label_values(http_requests_total, service)`), giving a drop-down so one dashboard works for every service.
- **`$__rate_interval`** picks a safe rate window for the scrape interval and zoom level.
- Always set **units** and readable **legends** (`{{route}}`).
- **Annotations** show deployments and incidents as vertical lines (from a query, or posted by CI through Grafana's API); they explain many changes instantly.

## Designing dashboards

Different dashboards for different jobs:

1. **Service overview** (one per service, same layout everywhere): RED at the top, saturation and dependencies below, links to logs, traces and the runbook.
2. **System/platform** views: hosts (USE), Kubernetes, databases.
3. **SLO dashboards** (module 4): current error budget and burn rate.
4. **Business** views: orders, payments, sign-ups.

Guidelines:

- **Most important at the top left**; answer "are users affected?" first.
- **Few panels**, each with a clear title that's a question or a statement ("Checkout error %", not "Panel 7").
- Show **comparisons**: thresholds, last week (`offset 1w`), targets.
- Use **consistent colours** (errors red) and avoid pie charts for time-based data.
- Link panels to **drill-down** dashboards and to Explore for logs and traces.

## Keeping dashboards maintainable

- Start from community dashboards for standard exporters (Node Exporter Full, Kubernetes mixins) and adapt.
- Store dashboards as **JSON in Git** and provision them automatically (module 6), or manage them with Terraform or Grafonnet.
- Put dashboards in **folders** per team; delete unused ones (Grafana shows view statistics).
- One template for all services beats a different hand-made dashboard for each.

## Common mistakes

- **No units**, so "0.25" might be seconds, percent or thousands.
- **Averages** instead of percentiles; **raw counters** instead of rates.
- **Too many panels** and copy-pasted dashboards per service.
- **No deployment annotations**, so cause and effect are invisible.

## Try it

1. Design the first row of a dashboard for a mobile-money API used during an incident: which four panels?
2. Why use a `$service` variable rather than one dashboard per service?

Possible answers: 1. A stat for current error % (with thresholds), a time series of error % with deployment annotations, requests/s compared with last week, and p95/p99 latency against the target. 2. One template keeps every service consistent, fixes and improvements apply everywhere, and on-call engineers learn one layout.

## Summary

- Grafana visualises Prometheus (and logs, traces, databases) with panels built from queries.
- Standard RED service dashboards with variables, units, thresholds, comparisons and deployment annotations.
- Design for the audience and the question; keep dashboards few, consistent and in Git.

## Key terms

- **Data source:** A system Grafana queries.
- **Panel:** One visualisation on a dashboard.
- **Variable:** A drop-down value used in queries, such as `$service`.
- **Annotation:** A marked event on time-series panels, such as a deployment.
- **Provisioning:** Loading dashboards and data sources from files automatically.
