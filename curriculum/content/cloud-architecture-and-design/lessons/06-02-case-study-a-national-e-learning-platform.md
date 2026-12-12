---
title: "Case study: a national e-learning platform"
module: 6
position: 2
minutes: 35
objectives:
  - Design a complete cloud architecture end to end from requirements
  - Apply landing zone, compute, data, network, resilience, security and cost decisions together
  - Present trade-offs and a cost estimate
skills: [cloud-solution-architecture, cloud-resilience-design, cloud-finops]
sources:
  - title: "AWS Architecture Center: Reference architectures"
    url: https://aws.amazon.com/architecture/reference-architecture-diagrams/
  - title: "Azure Architecture Center: Example workloads"
    url: https://learn.microsoft.com/en-us/azure/architecture/browse/
---

## Why this matters

This lesson puts the whole course together on a realistic project: a ministry wants an online learning platform for schools across the country. Working through it shows how individual decisions (accounts, compute, data, network, resilience, security, cost) connect, and gives you a template for your own designs and interviews.

## Requirements

**Functional:** students watch video lessons, do quizzes and submit homework; teachers create courses and grade; parents see progress; administrators view national dashboards. Mobile-first (Android, low-end phones), web for teachers.

**Non-functional:**

- 2 million students, 80,000 teachers; peak 300,000 concurrent users on weekday mornings; exam periods 3× normal.
- Many users on 3G/4G with limited data plans; offline viewing of downloaded lessons.
- Availability 99.9% during school hours; RPO 15 minutes, RTO 4 hours.
- Student data must stay in-country (residency); children's data: strict privacy.
- Budget-sensitive public funding; a small central team plus contractors.

## Decisions

**Accounts and governance:** landing zone with management, log-archive, security, network, shared-services, and per-environment workload accounts (dev, staging, prod, DR); in-country region(s) enforced by guardrails; identity federated from the ministry's directory with MFA for staff.

**Compute:** stateless APIs as containers on a serverless container platform (Fargate/Cloud Run/Container Apps) across 3 AZs, autoscaled on request rate with scheduled pre-scaling at 07:30 on school days; event-driven functions for media processing and notifications; batch jobs for reports. Kubernetes isn't justified for a small team at the start.

**Data:**
- Managed PostgreSQL (Multi-AZ) for users, courses, enrolments and grades, with read replicas for reports; PITR 14 days; cross-region (in-country if possible) replica for DR.
- Redis cache for sessions, course pages and quiz content.
- Object storage for videos and homework files: uploads via pre-signed URLs, lifecycle to infrequent-access tiers after a term.
- Video transcoded to adaptive bitrate HLS (240p–720p) by a managed media service, so cheap phones and slow networks get small renditions.
- Analytics: events and CDC into a warehouse with row-level security for regional dashboards; student identifiers pseudonymised.

**Network and delivery:** CDN with edge locations as close as possible (consider in-country CDN partners or caches at national ISPs for video, which is most of the traffic); WAF and DDoS protection; private subnets for apps, isolated subnets for databases; private endpoints for storage and registries.

**Mobile experience:** API designed for few round trips (screen-shaped endpoints), compressed responses, offline caching and background sync of quiz answers with idempotency keys.

**Security and privacy:** encryption with customer-managed keys; least-privilege roles; audit logs centralised; child-safe defaults (no public profiles, parental consent flows); data retention by policy; regular penetration tests.

**Resilience:** multi-AZ by default; warm standby is expensive, so **pilot light** in the DR region (replicated database and storage, infrastructure in Terraform, tested quarterly) meets RTO 4 h; static stability with headroom for a zone loss; graceful degradation (if analytics or notifications fail, learning continues).

**Operations:** everything in Terraform and CI/CD with canary releases outside exam periods (change freeze during exams); SLO dashboards for login, video start time and quiz submission; on-call with runbooks.

## High-level diagram

```text
students/teachers ─► DNS ─► CDN + WAF ──(video HLS, images, app assets)──────────────────────────────► object storage
                               │
                               └─► load balancer ─► API containers (3 AZs, autoscaled) ─► Redis
                                                       │                                 └─► PostgreSQL primary (Multi-AZ) ─► read replicas
                                                       ├─► queue ─► workers (grading, notifications, reports)
                                                       └─► events ─► stream ─► warehouse ─► dashboards (row-level security)
uploads ─pre-signed URL─► object storage ─event─► media transcoding ─► HLS renditions
DR region: replicated DB + storage, Terraform-ready (pilot light)
```

## Cost thinking

Rough monthly drivers (illustrative): CDN and video egress are the largest line (hundreds of TB a month), then compute at peak, then the database. Levers: aggressive video compression and low default resolutions, ISP caching partnerships, commitments for the database and baseline compute, scale-down at night and in school holidays, lifecycle tiers for old content. Track **cost per active student per month** as the unit cost.

## Trade-offs to state

- Serverless containers vs Kubernetes: simpler now, possible move later.
- Pilot light vs warm standby: cheaper, accepts a few hours of downtime in a regional disaster.
- In-country region and residency vs service availability: some managed services may not exist in that region.
- CDN partners vs a global CDN: cost and latency vs simplicity.

## Common mistakes

- **Designing for high-end devices and fast networks** in a mobile-first, low-bandwidth context.
- **Ignoring video costs**, usually the biggest line item.
- **Deploying risky changes during exams.**
- **Treating children's data like any other data.**

## Try it

1. What would you change if the budget were cut in half?
2. Name three SLIs that best reflect the student experience.

Possible answers: 1. Lower default video resolutions and stronger compression, offline-first downloads on Wi-Fi, more aggressive scale-down outside school hours, backup-and-restore DR instead of pilot light (with longer RTO agreed), fewer read replicas, commitments on the steady baseline, and dropping non-essential features (real-time dashboards become daily). 2. Successful logins (availability of sign-in), time to start video playback (p95), and successful quiz/homework submissions (including offline-synced ones); also page/API latency for course pages.

## Summary

- Start from functional and non-functional requirements, including users' devices, networks, residency and budget.
- Combine landing zone, managed compute, managed data, CDN-heavy delivery, privacy controls, multi-AZ resilience with pilot-light DR, and IaC-driven operations.
- Identify the biggest cost drivers and unit cost; state trade-offs explicitly.

## Key terms

- **Adaptive bitrate streaming (HLS):** Video delivered in several qualities, chosen by network speed.
- **Offline-first:** Designing apps to work without a connection and sync later.
- **Change freeze:** A period without risky deployments, such as exam weeks.
- **Pseudonymisation:** Replacing identifiers with artificial ones in analytics.
