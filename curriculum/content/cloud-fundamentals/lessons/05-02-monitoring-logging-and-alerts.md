---
title: "Monitoring, logging and alerts"
module: 5
position: 2
minutes: 25
objectives:
  - Collect metrics and logs from cloud resources
  - Set alerts that matter and avoid noise
  - Use the audit log to see who did what
  - Build a simple dashboard for an application
skills: [cloud-operations-cost]
sources:
  - title: "Amazon CloudWatch User Guide"
    url: https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/WhatIsCloudWatch.html
  - title: "AWS CloudTrail User Guide"
    url: https://docs.aws.amazon.com/awscloudtrail/latest/userguide/cloudtrail-user-guide.html
  - title: "Google SRE book: Monitoring distributed systems"
    url: https://sre.google/sre-book/monitoring-distributed-systems/
---

## Why this matters

You can't fix what you can't see. When users say "the site is slow", monitoring tells you whether it's the database, one server or the network, and ideally it told you before the users noticed. The cloud audit log answers a different question that matters just as much: **who changed what, and when?**

## Metrics, logs and traces

- **Metrics:** numbers over time: CPU, memory, request count, error rate, latency, queue length, database connections. Cheap to store, good for dashboards and alerts.
- **Logs:** records of events: application logs, web access logs, load balancer logs, VPC flow logs. Good for investigation.
- **Traces:** the path of one request through several services, with timings. Good for finding where time is spent in distributed systems.

Cloud providers collect many metrics automatically (Amazon CloudWatch, Azure Monitor, Google Cloud Monitoring). Applications should write logs to standard output (containers) or use the provider's agent, ideally as **structured JSON** so you can search by field.

## What to watch: the golden signals

For any user-facing service, watch the four **golden signals** (from Google's SRE book):

1. **Latency:** how long requests take (watch the 95th or 99th percentile, not just the average).
2. **Traffic:** requests per second.
3. **Errors:** the rate of failed requests (HTTP 5xx).
4. **Saturation:** how full the system is: CPU, memory, disk, connection pools, queue depth.

Plus **cost** (lesson 6.1) and **security** events.

## Alerts that matter

An alert should mean "a human must act now". Good alerts:

- are based on **symptoms users feel** (error rate above 2% for 5 minutes, p95 latency above 1 second) rather than every internal metric;
- have a **runbook** link explaining what to check;
- go to the right place (on-call phone for urgent ones, a ticket for slow-burning ones like "disk will be full in 7 days").

Too many alerts lead to alert fatigue: people start ignoring them, and the important one gets lost.

## The audit log

Every cloud provider records management actions: AWS **CloudTrail**, Azure **Activity Log**, Google **Cloud Audit Logs**. Each entry says who (identity), what (API call), when, from where (IP), and whether it succeeded. Use it to:

- investigate incidents ("which key created these 40 instances?");
- alert on risky actions: root user login, IAM policy changes, security group opened to 0.0.0.0/0, audit logging turned off;
- meet compliance requirements.

Store audit logs centrally, in a separate account if possible, with deletion protection.

## A minimal dashboard

For a web app behind a load balancer: requests per minute, 5xx error rate, p95 latency (from the load balancer), healthy target count, CPU of the app tier, database CPU, connections and free storage, and the month's estimated cost.

## Common mistakes

- **No monitoring until the first outage.**
- **Alerting on everything**, or only on CPU.
- **Averages hiding problems**: an average latency of 200 ms can hide 5% of requests taking 10 seconds.
- **Audit logs in the same account** that an attacker can turn off.
- **Logs without retention settings**, growing (and costing) forever.

## Try it

Write three alerts for an online shop's API, each with a threshold, a duration and who receives it.

Possible answer: (1) 5xx error rate above 2% for 5 minutes → on-call engineer immediately; (2) p95 latency above 1.5 s for 10 minutes → on-call; (3) database free storage below 15% → ticket for the team (urgent page if below 5%). Also useful: healthy targets below 2; root login or IAM change → security team.

## Summary

- Metrics for trends and alerts, logs for investigation, traces for request paths.
- Watch latency, traffic, errors and saturation; alert on user-facing symptoms with runbooks.
- The audit log records who did what; protect it and alert on risky changes.
- Set retention, use percentiles, and keep alerts few and meaningful.

## Key terms

- **Metric:** A numeric measurement over time.
- **Golden signals:** Latency, traffic, errors and saturation.
- **Percentile (p95):** The value below which 95% of measurements fall.
- **Audit log:** A record of management actions in a cloud account.
- **Alert fatigue:** Ignoring alerts because there are too many.
