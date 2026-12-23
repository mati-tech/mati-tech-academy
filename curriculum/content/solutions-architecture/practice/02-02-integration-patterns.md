---
title: Design a resilient integration
kind: homework
submit: [link, text]
points: 15
minutes: 210
---

## Task

Design and prototype an integration between two systems: for example an online shop and a warehouse system that is unavailable every night, or a booking system and a payment provider.

1. Choose the integration pattern(s) and justify them against the requirements (latency, availability, volume, ownership).
2. Specify the contract (OpenAPI or AsyncAPI, or a message schema) including versioning rules.
3. Prototype the consumer in any language with idempotency, retries with backoff and a dead-letter queue (a local broker such as RabbitMQ, Redis streams or even a file-based simulation is fine).
4. Demonstrate duplicate delivery and a downstream outage, and show the outcome.
5. Describe the daily reconciliation you'd run.

## What to hand in

A repository link and a text answer with the design, contract, test output and reconciliation plan.

## How it's graded

| Criterion | Points |
| --- | --- |
| Justified pattern choice | 3 |
| Clear contract and versioning | 3 |
| Working idempotent, retrying consumer | 6 |
| Reconciliation plan | 3 |
