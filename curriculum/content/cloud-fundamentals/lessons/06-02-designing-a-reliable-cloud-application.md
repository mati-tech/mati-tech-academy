---
title: Designing a reliable cloud application
module: 6
position: 2
minutes: 30
objectives:
  - Apply the pillars of a well-architected design
  - Design a small, production-ready web application in the cloud
  - Identify single points of failure and trade-offs
  - Document an architecture with a diagram and decisions
skills: [cloud-concepts, cloud-compute-storage, cloud-networking-security, cloud-operations-cost]
sources:
  - title: "AWS Well-Architected Framework"
    url: https://docs.aws.amazon.com/wellarchitected/latest/framework/welcome.html
  - title: "Microsoft Azure Well-Architected Framework"
    url: https://learn.microsoft.com/en-us/azure/well-architected/
  - title: "Google Cloud Architecture Framework"
    url: https://cloud.google.com/architecture/framework
---

## Why this matters

You now know the building blocks. Real skill is combining them into a design that's secure, reliable and affordable, and explaining the trade-offs. All three major providers publish a "well-architected" framework with the same core ideas; this lesson applies them to one realistic application.

## The pillars

AWS's framework has six pillars (Azure's and Google's are very similar):

1. **Operational excellence:** automate (IaC, CI/CD), monitor, have runbooks, learn from incidents.
2. **Security:** least privilege, strong identities, encryption, private networks, audit logs.
3. **Reliability:** multiple AZs, health checks, automatic recovery, backups, tested restores.
4. **Performance efficiency:** right services and sizes, caching, CDNs, measure and adjust.
5. **Cost optimisation:** pay for what you need, tags, budgets, right-size.
6. **Sustainability:** use resources efficiently; less waste also means less energy.

Pillars pull against each other: Multi-AZ improves reliability and costs more. Good design makes these trade-offs **explicit**.

## A reference design: an online shop

Requirements: a web shop with a Python API, PostgreSQL, product images uploaded by staff, 99.9% availability target (about 43 minutes of downtime per month), RPO 15 minutes, RTO 4 hours, customers in one region.

```text
Users → DNS → CDN (+ WAF, managed TLS)
          ├── /static/* → private object storage bucket (versioned)
          └── /api/*    → Application load balancer (public subnets, 2 AZs)
                              → API containers or VMs (private subnets, 2 AZs, auto scaling 2–6)
                                    → Managed PostgreSQL, Multi-AZ (private data subnets)
                                    → Redis cache for sessions (private)
                                    → Object storage via gateway endpoint (uploads)
Admin access: SSO + MFA, session manager; no SSH from the internet
Operations: IaC in Git, CI/CD deploys images, metrics + logs + alerts, audit log to a security account,
            backups copied to a second region and account, budget alerts, tags on everything
```

How it meets the requirements:

- **No single point of failure** in one AZ: load balancer, app tier and database all span two AZs.
- **RPO 15 minutes:** point-in-time restore on the database; versioned objects.
- **RTO 4 hours:** IaC can rebuild the stack in another region from cross-region backups.
- **Security:** only the CDN and load balancer are public; least-privilege roles for the app; secrets in a secrets manager.
- **Cost:** small instances with auto scaling; CDN reduces data transfer; non-production scheduled off at night.

## Finding weak points

Ask of every component: **"What happens if this fails?"**

- One NAT gateway in one AZ? If that AZ fails, private servers in the other AZ lose outbound access. Fix: one NAT per AZ (more cost) or VPC endpoints for the services you need.
- A cron job on one VM? It stops when that VM dies. Fix: a scheduled function or container task.
- One person with admin access and MFA on a lost phone? Fix: a second admin and documented break-glass access.

## Documenting decisions

Keep an architecture diagram and short **architecture decision records (ADRs)**: the decision, the options considered, and why. For example: "Use managed PostgreSQL with Multi-AZ instead of a self-managed VM: less operational work, built-in failover; costs about twice the VM price; accepted for the availability target."

## Common mistakes

- **Designing for millions of users** when you have hundreds (and paying for it).
- **Hidden single points of failure** (one NAT, one cron VM, one admin).
- **Security added at the end.**
- **No written trade-offs**, so nobody remembers why things are the way they are.

## Try it

A startup must cut the shop's monthly bill by 30% and can accept a 99.5% availability target (about 3.6 hours of downtime per month). Name three changes and their risks.

Possible answer: (1) Single-AZ database instead of Multi-AZ, with backups and a tested restore: an AZ failure could cause a few hours of downtime, within 99.5% if rare. (2) Smaller instances with commitment discounts for the baseline: less headroom for sudden peaks. (3) Remove Redis and store sessions in the database (more database load), or move the API to a serverless container service that scales to zero at night: cold starts in the morning. Keep backups, security and monitoring: those are not the place to save money.

## Summary

- Well-architected pillars: operations, security, reliability, performance, cost and sustainability.
- A standard design puts CDN and load balancer in front, private app and data tiers across two AZs, managed services, and IaC with monitoring.
- Look for single points of failure; make trade-offs explicit.
- Document with diagrams and decision records.

## Key terms

- **Well-Architected Framework:** A provider's guidance for good cloud design.
- **Single point of failure:** A component whose failure stops the whole system.
- **Availability target:** The share of time a service should work, such as 99.9%.
- **Architecture decision record (ADR):** A short document recording a design decision and its reasons.
- **Break-glass access:** An emergency way to regain administrative access.
