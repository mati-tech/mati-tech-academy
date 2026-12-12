---
title: "Capstone: secure a cloud environment end to end"
kind: capstone
submit: [link, text]
points: 100
minutes: 1200
---

## The brief

Build and secure a small but realistic cloud environment for a fictional organisation (for example a clinic booking service or a school-fees payment platform), then prove its security through scans, tests and an incident exercise. Everything runs in accounts you own, with fake data only.

## Requirements

**Foundations**

- Multi-account structure (or clearly separated projects/subscriptions) with central identity, guardrails, organisation-wide logging to a protected archive and managed threat detection.
- A written baseline and a threat model for the application.

**The application**

- A web/API workload (containers or functions) with a database and object storage, deployed with infrastructure as code through a CI/CD pipeline.

**Security controls**

- Identity: federation with MFA for people; no long-lived keys; least-privilege workload identities; JIT or break-glass process documented.
- Data: classification; customer-managed keys with separation of duties; TLS; block public access; private database; immutable backups in a separate account.
- Network: tiered subnets, no open admin ports, private endpoints, egress filtering, WAF on the public endpoint.
- Workloads: scanned and signed images (or scanned function packages), hardened runtime settings, API authorisation tested against BOLA.
- Pipeline: IaC, image and secret scanning with gating, policy as code, OIDC with split roles, pinned dependencies.

**Detection and response**

- At least eight custom detections plus managed detection, routed to a channel.
- Playbooks for three scenarios and one executed incident exercise with a blameless report.

**Posture and compliance**

- Posture scan before and after hardening; a control mapping to one framework (CIS, ISO 27001 Annex A or PCI DSS) with evidence links.

## What to hand in

1. Repository with IaC, pipeline, policies and detections, and a README with architecture diagrams.
2. Security design document: threat model, controls per layer, residual risks.
3. Evidence: scan reports, blocked actions, detection alerts, BOLA tests, incident report.
4. A 15-minute recorded walkthrough.
5. Confirmation that lab resources were cleaned up.

## How it's graded

| Criterion | Points |
| --- | --- |
| Foundations: accounts, guardrails, logging, detection | 15 |
| Identity and secrets | 15 |
| Data and network protection | 15 |
| Workload and pipeline security | 15 |
| Detections, playbooks and incident exercise | 20 |
| Posture improvement and compliance mapping | 10 |
| Documentation and walkthrough | 10 |

## Tips

- Set a budget alert before you start and use small resources.
- Build the logging and detection first so you can see everything you do afterwards.
- Never test against systems you don't own.
