---
title: Final check
module: 6
position: 3
minutes: 30
objectives:
  - Review the main ideas of the whole course
  - Walk through a complete cloud deployment from account to monitoring
  - Show the course outcomes in a final quiz
skills: [cloud-concepts, cloud-compute-storage, cloud-networking-security, cloud-operations-cost]
sources:
  - title: "AWS Well-Architected Framework"
    url: https://docs.aws.amazon.com/wellarchitected/latest/framework/welcome.html
  - title: "NIST SP 800-145: The NIST Definition of Cloud Computing"
    url: https://csrc.nist.gov/pubs/sp/800/145/final
---

## You've reached the end

You started with a definition. Now you can choose service models and regions, run code on VMs, containers and functions, scale it, store data safely, design private networks, control access with least privilege, monitor and automate everything, and keep costs in check. This lesson walks through one deployment end to end; then the final quiz, and the capstone.

## Review: what you can now do

| Module | You can… |
| --- | --- |
| 1. What the cloud is | Explain IaaS/PaaS/SaaS, shared responsibility, regions and AZs; secure a new account |
| 2. Compute | Launch and configure VMs; choose containers or functions; scale behind load balancers |
| 3. Storage and data | Choose object, block or file storage; use managed databases; plan backups with RPO/RTO |
| 4. Networking | Design VPCs with public and private subnets and security groups; use DNS, CDNs, session managers, VPNs and endpoints |
| 5. Security and operations | Write least-privilege policies; use roles instead of keys; monitor, alert and audit; use IaC |
| 6. Cost and design | Estimate and control costs; design and document a reliable application |

## A deployment checklist

1. **Account:** root MFA, admin via SSO with MFA, budget alerts, audit log on, separate accounts for production and development.
2. **Network:** VPC with non-overlapping CIDR, public and private subnets in two AZs, security groups referencing each other, flow logs.
3. **Data:** managed database in private subnets, Multi-AZ if needed, backups with point-in-time restore, copies in another region and account; private buckets with versioning.
4. **Compute:** app in containers or VMs behind a load balancer with health checks and auto scaling (min ≥ 2), stateless servers.
5. **Access:** roles for workloads, OIDC for CI/CD, secrets in a secrets manager, session manager for admins.
6. **Edge:** DNS with alias/CNAME records, managed TLS certificates, CDN with correct caching, WAF.
7. **Operations:** everything in IaC, golden-signal dashboards and alerts with runbooks, log retention, tested restores.
8. **Cost:** tags, budgets, right-sizing, scheduled non-production, a monthly review.

## Where to go next

- **Cloud architecture and design**, **cloud security** and **infrastructure as code** in more depth.
- **Containers with Docker** and **Kubernetes** for modern workloads.
- A **provider certification** (for example AWS Certified Cloud Practitioner or Solutions Architect – Associate, Azure AZ-900) to structure further study.

## Common mistakes to avoid from now on

- Root users and long-lived keys; wildcards in policies.
- Public buckets, databases and SSH.
- One AZ, untested backups.
- No budgets, no tags.
- Console clicking instead of code for anything that matters.

## Try it

Review a small project you know (or the shop design from lesson 6.2) against the checklist above. Which items are missing, and which would you fix first?

## Summary

- The cloud is a set of building blocks; good designs combine them securely, reliably and affordably.
- Identity, data and configuration are always your responsibility.
- Automate, monitor, back up and review costs continuously.

## Key terms

- **Landing zone:** A pre-configured, secure multi-account cloud setup used as a starting point.
- **Cloud native:** Applications designed for the cloud: managed services, automation, elasticity.
