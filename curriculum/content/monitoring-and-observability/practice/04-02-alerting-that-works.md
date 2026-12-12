---
title: Alerts people trust
kind: homework
submit: [link, text]
points: 25
minutes: 180
---

## Task

Using your Prometheus setup and the SLO from the previous task:

1. Write recording rules and **multi-window burn-rate alerts** (fast page and slow ticket) for one SLO, with `severity`, `team`, `summary` and `runbook_url`.
2. Write unit tests with `promtool test rules` that prove the fast alert fires at a high error rate and doesn't fire at a normal one.
3. Add at least two non-SLO alerts that are worth having (for example job last-success age, certificate expiry with blackbox_exporter, disk filling) and justify why each is a page or a ticket.
4. Configure **Alertmanager** with grouping, routing of pages and tickets to different receivers (a webhook or chat test channel is fine), an inhibition rule, and demonstrate a silence.
5. Write a runbook for the fast-burn alert.
6. Trigger the alert by injecting errors in your demo app and show the notification arriving, then resolving.

## What to hand in

A link to the repository with rules, tests and Alertmanager config, and a text answer with test output, notification screenshots and your runbook.

## How it's graded

| Criterion | Points |
| --- | --- |
| Correct burn-rate rules with labels and annotations | 6 |
| Passing promtool tests that cover firing and not firing | 5 |
| Well-chosen extra alerts with page/ticket reasoning | 3 |
| Alertmanager grouping, routing, inhibition and silence | 5 |
| Useful runbook | 3 |
| End-to-end demonstration | 3 |
