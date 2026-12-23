---
title: "Capstone: architect a system end to end"
kind: capstone
submit: [link, text]
points: 100
minutes: 1800
---

## The brief

Produce the architecture for a realistic system (choose one: a regional online learning platform, a ride-hailing service, a hospital scheduling and records system, a B2B logistics platform, or your own real project) and build a walking skeleton that proves the riskiest parts.

## Requirements

**Drivers and quality (15 points)**

- Business drivers, constraints, team structure, and a utility tree of at least ten measurable scenarios.

**Architecture (35 points)**

- Bounded contexts and context map; chosen style(s) with justification; integration contracts (OpenAPI/AsyncAPI or schemas); data ownership and consistency approach; resilience and observability design with SLOs.
- C4 context, container and at least one component and one deployment diagram, as code.
- At least six ADRs covering the most significant decisions.

**Walking skeleton (30 points)**

- A minimal running implementation of two or three components demonstrating the riskiest decisions (for example outbox plus saga, a circuit breaker with fallback, or module boundaries enforced by fitness functions), with tests, tracing and a CI pipeline.

**Evaluation and evolution (20 points)**

- A lightweight scenario-based evaluation listing risks, sensitivity and trade-off points; automated fitness functions; and a roadmap describing how the architecture would evolve over two years, with a one-page leadership summary.

## What to hand in

A link to the repository (diagrams, ADRs, skeleton code, CI) and a text or PDF architecture document.

## How it's graded

| Criterion | Points |
| --- | --- |
| Drivers and quality scenarios | 15 |
| Architecture and documentation | 35 |
| Walking skeleton | 30 |
| Evaluation and evolution | 20 |
