---
title: Automate a fleet report safely
kind: homework
submit: [link, text]
points: 15
minutes: 210
---

## Task

Write an automation that reads device data through an API (Microsoft Graph with a test tenant, the Jamf API, another UEM, or a mock API you build) and produces a report plus a guarded action.

1. Authenticate with a least-privilege app identity (certificate or managed identity preferred); explain the permissions you chose.
2. Handle pagination and throttling (Retry-After and backoff), and show it working.
3. Produce a report of stale devices (not synced for 90+ days) and non-compliant devices.
4. Implement a guarded action (for example tagging or retiring stale devices) with dry-run by default, a maximum number of devices per run and logging of every action.
5. Keep secrets out of the repository and describe where they live.

## What to hand in

A repository link (no real secrets) and a text answer with sample output and a short design explanation.

## How it's graded

| Criterion | Points |
| --- | --- |
| Least-privilege authentication | 3 |
| Pagination and throttling | 4 |
| Useful report | 3 |
| Safe, logged, limited action | 5 |
