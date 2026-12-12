---
title: Alerting that works
module: 4
position: 2
minutes: 35
objectives:
  - Decide what deserves a page and what deserves a ticket
  - Write symptom-based and multi-window burn-rate alerts
  - Configure Alertmanager routing, grouping, inhibition and silences
  - Reduce alert fatigue with regular review
skills: [slo-alerting-incidents]
sources:
  - title: "Google SRE workbook: Alerting on SLOs"
    url: https://sre.google/workbook/alerting-on-slos/
  - title: "Prometheus documentation: Alerting rules"
    url: https://prometheus.io/docs/prometheus/latest/configuration/alerting_rules/
  - title: "Prometheus documentation: Alertmanager"
    url: https://prometheus.io/docs/alerting/latest/alertmanager/
  - title: "Rob Ewaschuk: My Philosophy on Alerting"
    url: https://docs.google.com/document/d/199PqyG3UsyXlwieHaqbGiWVa8eMWi8zzAn0YfcApr8Q/
---

## Why this matters

An alert wakes someone up. If alerts fire for things that don't matter, people learn to ignore them, and then miss the one that does. Good alerting is a small number of alerts, each meaning "users are (or soon will be) affected, and a human must act".

## Pages, tickets and dashboards

- **Page** (phone call, SMS, push): urgent, user-impacting, needs action now. SLO burning fast, site down, data loss risk.
- **Ticket** (chat channel, issue tracker): needs action within days. Disk will fill in a week, certificate expires in 14 days, budget burning slowly.
- **Dashboard only:** interesting but not actionable. CPU at 80% on one node with no user impact.

Every paging alert should be **actionable**, **urgent**, have a **runbook** link and an **owner**.

## Symptoms over causes

Alert on what users feel (error rate, latency, failed jobs, stale data), not on every possible cause (CPU, memory, a single Pod restart). Causes go on dashboards to help diagnose. A few cause-based alerts are fine when they predict a symptom you can still prevent (disk full in 4 hours, certificate expiry).

## Burn-rate alerts

The **burn rate** is how fast you consume the error budget compared with the rate that would use exactly 100% by the end of the window. With a 99.9% SLO (budget 0.1%), an error rate of 1.44% is a burn rate of 14.4: the 30-day budget would be gone in about 2 days.

Google's recommended **multi-window, multi-burn-rate** alerts for a 30-day SLO:

| Severity | Burn rate | Long window | Short window | Budget consumed when it fires |
| --- | --- | --- | --- | --- |
| Page | 14.4 | 1 h | 5 min | 2% |
| Page | 6 | 6 h | 30 min | 5% |
| Ticket | 1 | 3 days | 6 h | 10% |

The short window makes the alert stop quickly once the problem is fixed.

```yaml
# rules/checkout-slo.yaml
groups:
  - name: checkout-slo
    rules:
      - record: checkout:error_ratio:rate5m
        expr: |
          sum(rate(http_requests_total{service="checkout",status=~"5.."}[5m]))
          / sum(rate(http_requests_total{service="checkout"}[5m]))
      - record: checkout:error_ratio:rate1h
        expr: |
          sum(rate(http_requests_total{service="checkout",status=~"5.."}[1h]))
          / sum(rate(http_requests_total{service="checkout"}[1h]))

      - alert: CheckoutErrorBudgetBurnFast
        expr: |
          checkout:error_ratio:rate1h > (14.4 * 0.001)
          and
          checkout:error_ratio:rate5m > (14.4 * 0.001)
        for: 2m
        labels:
          severity: page
          team: commerce
        annotations:
          summary: "Checkout is burning its error budget fast ({{ $value | humanizePercentage }} errors)"
          runbook_url: "https://wiki.example.com/runbooks/checkout-errors"
          dashboard: "https://grafana.example.com/d/checkout"
```

(The 6 h/30 min and 3 d/6 h rules follow the same pattern; Sloth or Pyrra generate all of them from an SLO definition.)

Other useful alerts: `up == 0` for critical targets (with `for: 5m`), `absent()` for metrics that should always exist, job last-success age, certificate expiry (`probe_ssl_earliest_cert_expiry` from blackbox_exporter), and `predict_linear` for disks.

## Alertmanager

Prometheus sends firing alerts to **Alertmanager**, which deduplicates, groups and routes them:

```yaml
# alertmanager.yml
route:
  receiver: default-chat
  group_by: [alertname, service]
  group_wait: 30s
  group_interval: 5m
  repeat_interval: 4h
  routes:
    - matchers: [severity="page"]
      receiver: oncall-pager
    - matchers: [team="data"]
      receiver: data-team-chat

receivers:
  - name: default-chat
    slack_configs:
      - api_url_file: /etc/alertmanager/slack-url
        channel: "#alerts"
  - name: oncall-pager
    pagerduty_configs:
      - routing_key_file: /etc/alertmanager/pagerduty-key
  - name: data-team-chat
    webhook_configs:
      - url: http://chat-bridge:8080/data

inhibit_rules:
  - source_matchers: [alertname="DatacenterDown"]
    target_matchers: [severity="page"]
    equal: [datacenter]
```

- **Grouping** sends one notification for 30 failing Pods instead of 30.
- **Inhibition** suppresses dependent alerts when a bigger one is firing.
- **Silences** mute alerts during planned maintenance (with an end time and a reason).
- Receivers: email, Slack, Microsoft Teams, Telegram, PagerDuty, Opsgenie, webhooks; Grafana has its own alerting with similar features.

## Fighting alert fatigue

- Review every page weekly: was it real? Actionable? Did the runbook help? Delete or downgrade the rest.
- Track pages per on-call shift; more than a couple per night is a problem to fix, not to endure.
- Test alerts (`promtool test rules`) and make sure the delivery path works (a "watchdog" alert that always fires and is expected).

## Common mistakes

- **Paging on causes** (CPU, a single Pod restart) with no user impact.
- **Alerts without runbooks or owners.**
- **Thresholds on raw error counts**, which fire at peak traffic and stay silent at night.
- **No grouping**, flooding chat during a big incident.

## Try it

1. Your SLO is 99.5% over 30 days. At what error ratio does a 14.4× burn-rate alert fire?
2. Classify: (a) disk will be full in 3 days; (b) checkout error rate 8% for 10 minutes; (c) one Pod restarted once; (d) TLS certificate expires in 10 days.

Possible answers: 1. 14.4 × 0.005 = 0.072, so 7.2% errors (sustained over 1 h and 5 min). 2. (a) ticket; (b) page; (c) dashboard only (unless restarts are frequent and affect users); (d) ticket (page if it's within 1–2 days and automation failed).

## Summary

- Page only for urgent, user-impacting, actionable problems; ticket the rest; dashboards for causes.
- Burn-rate alerts on SLOs with long and short windows catch both sudden and slow problems.
- Alertmanager groups, routes, inhibits and silences; every page needs a runbook and owner.
- Review alerts regularly to keep them few and trusted.

## Key terms

- **Page:** An urgent notification requiring immediate response.
- **Burn rate:** The speed of error-budget consumption relative to the SLO window.
- **Alert rule:** A PromQL expression that fires when true for a duration.
- **Alertmanager:** Routes, groups and silences alerts.
- **Inhibition:** Suppressing alerts when a related alert is firing.
- **Alert fatigue:** Desensitisation caused by too many unhelpful alerts.
