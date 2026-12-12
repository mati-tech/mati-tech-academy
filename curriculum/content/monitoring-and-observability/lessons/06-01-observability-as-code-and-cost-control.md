---
title: Observability as code and cost control
module: 6
position: 1
minutes: 30
objectives:
  - Manage dashboards, alert rules and collectors as code in Git
  - Test alert rules and review observability changes
  - Control cardinality, retention, sampling and cost
  - Decide between self-hosted and managed observability
skills: [metrics-monitoring, slo-alerting-incidents]
sources:
  - title: "Grafana documentation: Provisioning"
    url: https://grafana.com/docs/grafana/latest/administration/provisioning/
  - title: "Prometheus documentation: Unit testing for rules"
    url: https://prometheus.io/docs/prometheus/latest/configuration/unit_testing_rules/
  - title: "Prometheus documentation: Storage"
    url: https://prometheus.io/docs/prometheus/latest/storage/
---

## Why this matters

Dashboards clicked together by hand get lost, differ between environments and break silently. Alert rules edited live can't be reviewed. And observability bills can grow faster than the systems being observed: some companies spend more on logs than on servers. Treating observability as code, with a budget, keeps it reliable and affordable.

## Everything in Git

```text
observability/
  prometheus/
    rules/checkout-slo.yaml         # recording and alert rules
    tests/checkout-slo-test.yaml    # promtool unit tests
  alertmanager/alertmanager.yml
  grafana/
    provisioning/datasources/prometheus.yaml
    provisioning/dashboards/default.yaml
    dashboards/service-overview.json
  collector/otel-collector.yaml
```

- **Grafana provisioning** loads data sources and dashboards from files at start-up; or manage them with the Grafana Terraform provider, Grafonnet/Jsonnet, or the Grafana Operator in Kubernetes.
- **Prometheus rules** and **Alertmanager config** are YAML in Git, deployed by CI or GitOps (in Kubernetes as `PrometheusRule` objects).
- **SLOs** defined in a short spec (Sloth, Pyrra, OpenSLO) generate rules and dashboards.
- Changes go through **pull requests**, with the service owners reviewing their alerts.

## Testing rules

```yaml
# tests/checkout-slo-test.yaml
rule_files: [../rules/checkout-slo.yaml]
evaluation_interval: 1m
tests:
  - interval: 1m
    input_series:
      - series: 'http_requests_total{service="checkout",status="200"}'
        values: '0+980x120'
      - series: 'http_requests_total{service="checkout",status="500"}'
        values: '0+20x120'          # 2% errors, a 20x burn rate for a 99.9% SLO
    alert_rule_test:
      - eval_time: 90m
        alertname: CheckoutErrorBudgetBurnFast
        exp_alerts:
          - exp_labels: { severity: page, team: commerce }
            exp_annotations:
              summary: "Checkout is burning its error budget fast (2% errors)"
              runbook_url: "https://wiki.example.com/runbooks/checkout-errors"
              dashboard: "https://grafana.example.com/d/checkout"
```

```bash
promtool check rules prometheus/rules/*.yaml
promtool test rules prometheus/tests/*.yaml
amtool check-config alertmanager/alertmanager.yml
```

Run these in CI on every change, plus a check that every alert has `runbook_url` and `severity`.

## Controlling cost

Cost grows with **volume** (samples, log lines, spans) and **retention**.

- **Metrics:** cardinality is the main driver. Find the biggest offenders (`topk(10, count by (__name__) ({__name__=~".+"}))`, or Prometheus's TSDB status page), drop unused metrics and labels at scrape time (`metric_relabel_configs`), and use recording rules for expensive dashboard queries.
- **Logs:** drop debug logs and health-check noise in the agent, sample very high-volume success logs, keep audit logs separately, and set retention per stream. Turning repeated log searches into metrics is cheaper.
- **Traces:** sampling (tail sampling for errors and slow requests), shorter retention.
- **Retention tiers:** high resolution for days, downsampled metrics (Thanos, Mimir) and archived logs in object storage for longer.
- **Ownership:** report usage per team or service, so the teams producing data see its cost.

```yaml
# drop a noisy metric and a high-cardinality label at scrape time
metric_relabel_configs:
  - source_labels: [__name__]
    regex: "go_gc_duration_seconds.*"
    action: drop
  - regex: "pod_template_hash"
    action: labeldrop
```

## Self-hosted or managed?

| Self-hosted (Prometheus, Mimir/Thanos, Loki, Tempo, Grafana) | Managed (Grafana Cloud, Datadog, New Relic, cloud providers) |
| --- | --- |
| No licence cost; you pay for servers, storage and people's time | Pay per volume; little operations work |
| Full control, data stays in your infrastructure (useful for data residency) | Fast to start, rich features |
| You must run it reliably (who monitors the monitoring?) | Costs can grow quickly with cardinality and logs |

Many organisations mix them: OpenTelemetry Collectors send data to whichever backend fits, which keeps switching possible.

## Common mistakes

- **Dashboards and alerts only in the UI**, lost when Grafana is rebuilt.
- **Untested alert rules** that never fire, or fire constantly.
- **No retention policy**, keeping everything forever.
- **Nobody owning the observability bill.**

## Try it

1. Your metrics bill doubled in a month. List the first three things you investigate.
2. Why test alert rules with `promtool test rules`?

Possible answers: 1. Which metric names and labels have the most series (cardinality: a new label like `user_id` or `path`?), which services or teams added them and when, and whether scrape intervals or targets changed; then drop or relabel the offenders and add a CI check for label cardinality. 2. To prove that the rule fires for the conditions it's meant to catch (and doesn't for normal ones) before it's deployed, so you don't discover a broken alert during an incident.

## Summary

- Keep dashboards, rules, Alertmanager and collector configuration in Git, deployed automatically and reviewed in pull requests.
- Test rules with promtool and config with amtool in CI.
- Control cost through cardinality, log filtering, trace sampling, retention tiers and per-team reporting.
- Choose self-hosted, managed or a mix; OpenTelemetry keeps options open.

## Key terms

- **Observability as code:** Managing observability configuration in version control.
- **Provisioning:** Loading configuration from files automatically.
- **promtool:** Prometheus's tool for checking and testing rules.
- **Relabelling:** Changing or dropping labels and series at scrape time.
- **Downsampling:** Storing older data at lower resolution.
