---
title: Final check
module: 6
position: 3
minutes: 30
objectives:
  - Review the main ideas of the whole course
  - Present a design with a clear structure and trade-offs
  - Show the course outcomes in a final quiz
skills: [system-design-fundamentals, scalable-data-design, distributed-systems-reliability]
sources:
  - title: "Martin Kleppmann: Designing Data-Intensive Applications"
    url: https://dataintensive.net/
  - title: "AWS Well-Architected Framework"
    url: https://docs.aws.amazon.com/wellarchitected/latest/framework/welcome.html
---

## You've reached the end

You can now take a vague idea, turn it into requirements and numbers, and design a system that scales and survives failures: stateless services behind load balancers, caches and CDNs, the right databases with replication, partitioning and sensible consistency, APIs, queues and service boundaries, timeouts, retries, circuit breakers and rate limits, and security and privacy from the start. The final quiz checks the ideas; the capstone asks you to design and defend a system of your own.

## Review: what you can now do

| Module | You can… |
| --- | --- |
| 1. Foundations | Follow a design process; write requirements; estimate load, storage and bandwidth; sketch with standard building blocks |
| 2. Scaling the app tier | Make services stateless and balance them; cache with the right pattern and invalidation; use CDNs and object storage |
| 3. Data | Choose databases by access pattern; replicate and shard; pick consistency per data type; use outbox and sagas |
| 4. Communication | Choose API styles; paginate, version and make writes idempotent; use queues and streams; decide on service boundaries |
| 5. Reliability and protection | Use timeouts, retries, circuit breakers, bulkheads and DR plans; rate-limit and shed load; design security and privacy in |
| 6. Case studies | Design a URL shortener and a messaging system end to end |

## Presenting a design (45 minutes)

| Minutes | Step |
| --- | --- |
| 0–8 | Clarify requirements, scope and non-functional needs; write them down |
| 8–12 | Estimates: traffic (average and peak), read/write ratio, storage, bandwidth |
| 12–17 | API and data model |
| 17–27 | High-level diagram and main flows |
| 27–40 | Deep dives: data layer, the hardest flow, failure handling, scaling the bottleneck |
| 40–45 | Trade-offs, risks, what you'd do next |

Talk through your reasoning, state assumptions, and invite questions. Interviewers and colleagues judge the **reasoning and trade-offs**, not whether you named the "right" product.

## A checklist for any design

```text
Requirements   functional, non-functional (scale, latency, availability, consistency, durability), out of scope
Numbers        RPS avg/peak, read:write, storage/year, bandwidth
Edge           DNS, CDN, WAF, load balancer, TLS
Services       stateless, autoscaled, multi-zone; clear boundaries
Data           source of truth; store per access pattern; replicas; partition key; consistency per data type
Async          queues/streams for slow work; idempotent consumers; DLQ; outbox
Failure        timeouts, retries with backoff+jitter, circuit breakers, degradation, no SPOF, DR (RPO/RTO)
Protection     rate limits, load shedding, authn/authz, encryption, secrets, privacy, abuse
Operations     metrics/logs/traces, SLOs and alerts, deployments and rollbacks, cost
```

## Where to go next

- *Designing Data-Intensive Applications* (Kleppmann) for depth.
- Engineering blogs (Discord, Slack, Stripe, Netflix, Uber, Cloudflare) for real designs and postmortems.
- Our **Cloud architecture and design**, **Kubernetes** and **Monitoring and observability** courses to build and run what you design.
- Practise: design one system a week (ride hailing, a news feed, file storage, a payment system, online exams) and review it with peers.

## Common mistakes to avoid from now on

- Technologies before requirements; designs without numbers.
- Over-engineering for imaginary scale, or ignoring obvious growth.
- One consistency model for everything; non-idempotent writes with retries.
- Forgetting failure, security, privacy and cost.

## Try it

Pick a system you use every day (a mobile-money service, an online marketplace, a university portal) and design it in 45 minutes following the timetable above. Then compare with the checklist and note what you missed.

## Summary

- Good designs come from requirements and numbers, built from standard blocks, with data choices driven by access patterns and consistency needs.
- Reliability comes from expecting failure; protection from limits, security and privacy built in.
- Present designs clearly and always explain the trade-offs.

## Key terms

- **Design review:** A structured discussion of a proposed architecture.
- **Single point of failure (SPOF):** A component whose failure stops the whole system.
