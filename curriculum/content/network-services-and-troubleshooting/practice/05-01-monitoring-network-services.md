---
title: Monitor your lab services
kind: homework
submit: [link, text]
points: 15
minutes: 210
---

## Task

Add monitoring to the services you built in earlier tasks (or a set of at least five services).

1. Set up Zabbix, or Prometheus with blackbox exporter and Grafana, with synthetic checks for DNS (correct answer), HTTPS (status, content, latency, certificate expiry), SMTP or SSH banner, and NTP offset.
2. Collect at least one infrastructure metric source (node exporter, Zabbix agent or SNMP from a router).
3. Define at least five alerts with thresholds, persistence, severity and a runbook link; include dependency-based suppression for at least one.
4. Trigger two alerts deliberately and show the notifications and how the runbook led to a fix.

## What to hand in

A repository link with configuration, dashboard screenshots and a text answer with the alert definitions and the two drills.

## How it's graded

| Criterion | Points |
| --- | --- |
| Synthetic checks | 4 |
| Infrastructure metrics | 2 |
| Well-designed alerts with runbooks | 5 |
| Alert drills | 4 |
