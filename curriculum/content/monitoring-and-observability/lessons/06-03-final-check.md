---
title: Final check
module: 6
position: 3
minutes: 30
objectives:
  - Review the main ideas of the whole course
  - Plan observability for a complete service
  - Show the course outcomes in a final quiz
skills: [metrics-monitoring, logging-tracing, slo-alerting-incidents]
sources:
  - title: "Google SRE book: Monitoring Distributed Systems"
    url: https://sre.google/sre-book/monitoring-distributed-systems/
  - title: "OpenTelemetry documentation"
    url: https://opentelemetry.io/docs/
---

## You've reached the end

You started with "what's the difference between monitoring and observability?". Now you can choose what to measure, instrument services, query Prometheus, build dashboards, structure logs, trace requests, connect the signals, define SLOs, alert with burn rates, run incidents, watch infrastructure and real users, plan capacity, and keep it all as code within a budget. The final quiz checks the ideas; the capstone puts them to work.

## Review: what you can now do

| Module | You can… |
| --- | --- |
| 1. Foundations | Explain monitoring vs observability; choose metrics, logs or traces; apply golden signals, RED, USE and percentiles |
| 2. Metrics | Run Prometheus; write PromQL with rate, sum by, ratios and histogram_quantile; instrument code; build Grafana dashboards |
| 3. Logs and traces | Write structured logs and ship them; trace with OpenTelemetry and the Collector; correlate with trace IDs and exemplars |
| 4. SLOs and incidents | Define SLIs, SLOs and error budgets; write burn-rate alerts and route them; run incidents with roles and runbooks |
| 5. Infrastructure and users | Monitor hosts, containers, Kubernetes and dependencies; synthetic checks and RUM; forecast and load test |
| 6. Running observability | Manage it as code with tests; control cardinality, retention and cost; write blameless postmortems |

## Observability plan for one service

```text
Service: checkout (Python), owner: commerce team
SLIs/SLOs     availability 99.5% / 28 d; latency: 95% of requests < 500 ms
Metrics       RED per route (histogram with buckets at 0.1, 0.25, 0.5, 1, 2.5 s); payments by provider and result;
              DB pool usage; queue depth; last-success time of nightly reconciliation
Logs          JSON to stdout with trace_id, order_id, provider; warn/error only for failures; 14-day retention
Traces        OpenTelemetry auto + manual spans (pricing, fraud_check, charge); tail sampling: errors, slow, 5%
Dashboards    service overview (RED + saturation + deploy annotations), SLO dashboard
Alerts        page: fast burn (14.4x/1h, 6x/6h); ticket: slow burn, reconciliation > 26 h, cert expiry < 14 d
External      blackbox probes of the checkout page from 3 regions; RUM Core Web Vitals on checkout pages
Runbooks      one per paging alert, linked from the alert
As code       rules + tests, dashboards and Collector config in Git; CI runs promtool
```

Check you can explain each line and how you'd use it in an incident.

## Where to go next

- **Site reliability engineering**: reliability design, capacity, toil reduction.
- **Kubernetes** and **CI/CD** for progressive delivery and automated rollbacks.
- **Security operations**: SIEM, detection and response build on the same logging skills.
- Certifications such as Prometheus Certified Associate (PCA) and OpenTelemetry Certified Associate (OTCA) from the CNCF/Linux Foundation.

## Common mistakes to avoid from now on

- Averages for latency, raw counters on graphs, unbounded labels.
- Alerts on causes, without runbooks; too many pages.
- Logs with secrets; traces without propagation.
- Dashboards and rules only in the UI; no cost owner; blame in postmortems.

## Try it

Write an observability plan like the one above for a service you know (a school portal, a mobile-money API, a clinic booking system), including at least one SLO, two paging alerts and the runbook steps for one of them.

## Summary

- Measure what users experience, with the right signal for each question, connected by shared identifiers.
- SLOs turn reliability into decisions and good alerts; incidents follow a practised process and end in blameless learning.
- Keep observability as code, tested and within budget.

## Key terms

- **Observability plan:** The agreed set of SLOs, signals, dashboards, alerts and runbooks for a service.
- **Progressive delivery:** Releasing gradually (canaries, feature flags) with automated checks.
