---
title: "Capstone: architect a real cloud solution"
kind: capstone
submit: [link, text]
points: 100
minutes: 1200
---

## The brief

Choose a realistic organisation and problem (for example a national e-health appointments system, a microfinance lending platform, a regional e-commerce marketplace, or your own product) and produce the complete architecture a solutions architect would present to decision-makers and engineers, plus a deployed proof of concept of its riskiest part.

## Part 1: architecture document

- Business context, users, functional and non-functional requirements (SLOs, RPO/RTO, residency, compliance, budget, growth).
- Landing zone: account structure, identity, guardrails, logging.
- C4 context and container diagrams, plus a deployment diagram (accounts, regions, AZs, VPCs).
- Compute, data, integration and network designs with justifications.
- Security and privacy: classification, encryption and keys, access model, threat model summary.
- Resilience: availability calculation, multi-AZ design, DR strategy and runbook.
- Cost model with unit cost and optimisation levers.
- Operations: IaC, CI/CD, observability and SLOs.
- At least five ADRs, and a Well-Architected review of your own design with remaining risks.
- If relevant, a migration plan from the current state.

## Part 2: proof of concept

Deploy the riskiest or most important part with infrastructure as code in a cloud account (free tier or credits), for example the event-driven processing path, the multi-AZ data tier with a tested restore, or the CDN and storage design for media. Include monitoring and a short load or failure test.

## Part 3: presentation

A 15-minute recorded presentation to a mixed audience (business and technical), covering the problem, the design, costs, risks and the proof of concept results.

## What to hand in

1. The architecture document (link).
2. The repository with IaC for the proof of concept and a README.
3. The recording and slides.
4. Confirmation that the proof-of-concept resources were destroyed (if not needed), to avoid costs.

## How it's graded

| Criterion | Points |
| --- | --- |
| Requirements and context | 10 |
| Landing zone, security and privacy design | 15 |
| Compute, data, integration and network design | 20 |
| Resilience and DR with calculations | 15 |
| Cost model and operations | 10 |
| ADRs and self-review | 10 |
| Proof of concept quality and evidence | 10 |
| Presentation clarity | 10 |

## Tips

- Keep the proof of concept small; set a budget alert before starting.
- Use the review checklist from the final lesson.
- Use fictional data only.
