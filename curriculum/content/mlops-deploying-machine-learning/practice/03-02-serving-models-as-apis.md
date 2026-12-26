---
title: Serve a model as an API
kind: homework
submit: [link, text]
points: 15
minutes: 210
---

## Task

1. Package your pipeline with metadata (version, feature schema, library versions, hash).
2. Build a prediction API with FastAPI or Starlette: validated inputs, clear errors, model version and request ID in responses, health and readiness endpoints.
3. Write automated tests for valid and invalid requests.
4. Containerise it (non-root, pinned dependencies) and measure p50/p95/p99 latency with a simple load test.

## What to hand in

A repository link, and a text answer with test results and latency measurements.

## How it's graded

| Criterion | Points |
| --- | --- |
| Packaging with metadata | 3 |
| API design and validation | 5 |
| Tests | 4 |
| Container and latency results | 3 |
