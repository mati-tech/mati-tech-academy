---
title: Why monitoring and observability matter
module: 1
position: 1
minutes: 25
preview: true
objectives:
  - Explain the difference between monitoring and observability
  - Describe what good observability enables for users, engineers and the business
  - Name the main parts of an observability stack
skills: [metrics-monitoring]
sources:
  - title: "Google SRE book: Monitoring Distributed Systems"
    url: https://sre.google/sre-book/monitoring-distributed-systems/
  - title: "OpenTelemetry: Observability primer"
    url: https://opentelemetry.io/docs/concepts/observability-primer/
  - title: "CNCF: Observability whitepaper"
    url: https://github.com/cncf/tag-observability/blob/main/whitepaper.md
---

## Why this matters

A mobile-money app stops processing payments at 9 p.m. How long until someone notices? If the answer is "when customers complain on social media the next morning", the business loses money and trust. If the answer is "an alert two minutes later, and a dashboard shows the payment provider's API timing out", the team can fix or work around it quickly. The difference is monitoring and observability.

## Monitoring and observability

- **Monitoring** watches known things and tells you when they go wrong: "is the website up?", "is the disk over 90% full?", "are errors above 1%?". It answers questions you thought of in advance.
- **Observability** is how well you can understand what's happening inside a system from the data it produces, including problems you **didn't** predict: "why are only Android users in Herat seeing slow checkouts since the last release?".

Monitoring is something you do; observability is a property of the system you build, by emitting rich, connected data (metrics, logs, traces) with enough context (service, version, region, customer type) to slice it in new ways.

## What good observability enables

- **Detect** problems before users report them.
- **Diagnose** quickly: from "something is wrong" to "this change in this service" in minutes.
- **Decide** with data: is the new version slower? Do we need more servers? Are we meeting our promises to users (SLOs, module 4)?
- **Learn**: postmortems based on evidence, not guesses.

Two numbers teams track: **MTTD** (mean time to detect) and **MTTR** (mean time to restore). Observability shrinks both.

## The parts of a stack

```text
 Applications, servers, containers, network devices, browsers
      │  emit metrics, logs, traces (instrumentation, exporters, agents)
      ▼
 Collection      OpenTelemetry Collector, Prometheus scraping, Fluent Bit, Grafana Alloy
      ▼
 Storage         Prometheus / Mimir / Thanos (metrics), Loki / Elasticsearch (logs), Tempo / Jaeger (traces)
      ▼
 Use             Grafana dashboards, queries, Alertmanager → on-call (chat, SMS, phone)
```

Commercial all-in-one platforms (Datadog, New Relic, Dynatrace, Grafana Cloud, cloud providers' own tools such as CloudWatch, Azure Monitor, Google Cloud Observability) cover the same pieces. This course uses the open-source stack, because the concepts transfer everywhere and it's free to practise.

**OpenTelemetry** is the vendor-neutral standard for producing and shipping telemetry; instrument once and send to any backend.

## A culture, not just tools

Tools don't help if nobody looks at the dashboards, alerts are ignored, or every incident is blamed on a person. Good observability comes with habits: every service has an owner, dashboards and alerts are reviewed, incidents end with blameless learning (module 6).

## Common mistakes

- **Monitoring only infrastructure** (CPU, disk) and not what users experience.
- **Collecting everything** with no plan, then drowning in cost and noise.
- **Dashboards nobody uses** and alerts that fire constantly.
- **Adding observability after the first big outage** instead of from the start.

## Try it

1. Classify each as monitoring or observability: (a) an alert when the home page returns errors; (b) finding out that slow requests all come from one database shard after filtering traces by shard ID.
2. Name two things a small team running one web app should monitor first.

Possible answers: 1. (a) Monitoring: a known condition checked continuously. (b) Observability: answering a new question by slicing rich data. 2. Whether users can use it (an external uptime check and the error rate of requests) and how fast it is (request latency), plus disk space and backups on the server.

## Summary

- Monitoring checks known conditions; observability lets you answer new questions from rich telemetry.
- Good observability reduces time to detect and restore, supports decisions and learning.
- A stack has instrumentation, collection, storage and use (dashboards, queries, alerts); OpenTelemetry standardises instrumentation.

## Key terms

- **Monitoring:** Watching known indicators and alerting on problems.
- **Observability:** The ability to understand a system's internal state from its outputs.
- **Telemetry:** Data a system emits about itself: metrics, logs, traces.
- **MTTD / MTTR:** Mean time to detect / to restore.
- **OpenTelemetry:** An open standard and toolkit for telemetry.
