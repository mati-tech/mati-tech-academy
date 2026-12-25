---
title: "Capstone: security architecture for a platform"
kind: capstone
submit: [link, text]
points: 100
minutes: 2400
---

## The brief

Produce a complete security architecture for a platform: a real one you work on (anonymised, with permission) or a realistic fictional one with web and mobile clients, APIs, a database with sensitive data, cloud and on-premises parts, at least two third-party integrations and a supplier with access.

## Requirements

**Understanding and threats (20 points)**

- Context, business attributes and data classification; a data flow diagram with trust boundaries; a threat model with STRIDE, at least one attack tree and an ATT&CK mapping of the top attack paths.

**Target architecture (35 points)**

- Identity (workforce, customer, workload, privileged access), zero trust and segmentation, data protection and key management (including an envelope encryption design), application and API security, cloud landing zone and guardrails, detection pipeline with log sizing, backup and recovery with a recovery order, third-party and supply chain controls. Use patterns explicitly and explain trade-offs.

**Assurance (20 points)**

- Traceability from business attributes and regulatory requirements to controls; at least one piece of working code (for example a policy-as-code check, a flow checker or an encryption service) with tests; a review of one component with findings in the lesson 5.3 format.

**Roadmap and communication (15 points)**

- Controls prioritised by risk reduction per effort with dependencies; a roadmap in horizons; metrics; a one-page executive summary with options.

**Reflection (10 points)**

- Main assumptions, residual risks, what you'd validate with testing, and what you learned.

## What to hand in

A folder or repository link with the architecture document, diagrams, threat model, code and tests, roadmap and executive summary.

## How it's graded

| Criterion | Points |
| --- | --- |
| Understanding and threats | 20 |
| Target architecture | 35 |
| Assurance | 20 |
| Roadmap and communication | 15 |
| Reflection | 10 |
