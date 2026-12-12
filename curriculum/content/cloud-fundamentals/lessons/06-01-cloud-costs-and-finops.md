---
title: Cloud costs and FinOps
module: 6
position: 1
minutes: 25
objectives:
  - Read the main cloud pricing models
  - Estimate the monthly cost of a small workload
  - Set budgets, alerts and tags to track spending
  - Apply the most effective ways to reduce waste
skills: [cloud-operations-cost]
sources:
  - title: "AWS Pricing Calculator"
    url: https://calculator.aws/
  - title: "FinOps Foundation: What is FinOps?"
    url: https://www.finops.org/introduction/what-is-finops/
  - title: "AWS Well-Architected Framework: Cost Optimization pillar"
    url: https://docs.aws.amazon.com/wellarchitected/latest/cost-optimization-pillar/welcome.html
---

## Why this matters

Pay-as-you-go cuts both ways. A forgotten test cluster, a NAT gateway carrying terabytes, logs kept forever: cloud bills grow quietly until someone notices. Cost is an engineering concern like performance or security, and **FinOps** is the practice of making teams responsible for what they spend.

## What you pay for

Most bills come from a few things:

| Item | Charged by | Watch out for |
| --- | --- | --- |
| Compute (VMs, containers, functions) | Time and size, or requests and duration | Oversized or idle instances |
| Storage | GB per month, by class; snapshots | Old snapshots and unattached volumes |
| Databases | Instance size and hours, storage, I/O | Production-sized databases in test |
| Data transfer | GB **out** to the internet, between regions, sometimes between AZs | CDN or endpoints can reduce it |
| Managed networking | NAT gateways, load balancers, public IPv4 addresses per hour | Running 24/7 in test environments |
| Logs and monitoring | GB ingested and stored | Verbose logging with no retention limit |

Prices differ by region and change over time: always check the provider's calculator (AWS Pricing Calculator, Azure Pricing Calculator, Google Cloud Pricing Calculator) rather than memorised numbers.

## Pricing models

- **On-demand:** pay per second or hour, no commitment. Flexible, most expensive per hour.
- **Commitments** (Savings Plans, Reserved Instances, committed use discounts): commit to 1 or 3 years of usage for large discounts. For steady baseline load.
- **Spot / preemptible:** spare capacity at big discounts, but can be taken back with short notice. For fault-tolerant batch jobs, CI runners, stateless workers.
- **Free tiers and credits:** useful for learning; read the limits.

## Estimating a small workload

List every component with its hours and amounts, then use the calculator. Example structure (use real prices for your region):

```text
2 × small app instances × 730 h/month
1 × managed PostgreSQL (small, Multi-AZ) × 730 h + 50 GB storage + backups
1 × application load balancer × 730 h + usage units
1 × NAT gateway × 730 h + GB processed
Object storage: 100 GB standard + requests
Data out to the internet: 200 GB (most via CDN)
Logs: 20 GB ingested, 30-day retention
```

730 hours is roughly one month. Notice how many items run **all the time**: test environments that run only in office hours (about 50 hours a week instead of 168) cost about 70% less.

## Control: budgets, tags and visibility

- **Budgets with alerts** at, for example, 50%, 80% and 100% of the expected monthly spend, plus **anomaly detection** for sudden spikes.
- **Tags** on every resource (`project`, `environment`, `owner`, `cost-center`) so costs can be split by team and project; enforce them with IaC or policies.
- A regular **cost review**: the top 10 services and resources, and what changed since last month.

## Reducing waste

In rough order of impact and effort:

1. **Delete what's unused:** idle instances, unattached volumes, old snapshots, unused IPs, forgotten load balancers.
2. **Schedule** non-production environments to stop outside working hours.
3. **Right-size:** move to smaller instance types when monitoring shows low use; consider ARM-based types.
4. **Use storage lifecycle rules** and log retention limits.
5. **Commit** to discounts for the steady baseline; use spot for flexible work.
6. **Architect for cost:** CDN for static content, VPC endpoints instead of NAT for storage traffic, serverless for spiky workloads.

## Common mistakes

- **No budget alert** at all.
- **Untagged resources** nobody can identify, and nobody dares to delete.
- **Buying 3-year commitments** before understanding usage.
- **Ignoring data transfer and NAT costs**, often a surprise.

## Try it

A team's test environment (2 app instances, a database and a NAT gateway) runs 24/7. What two changes would reduce its cost most, and by roughly how much?

Possible answer: schedule it to run only in working hours (say 10 hours × 5 days = 50 hours a week instead of 168, about 70% less for the hourly components), and right-size the database and instances to the smallest sizes that work for testing (often another large reduction). A shared NAT gateway, or VPC endpoints, can help further.

## Summary

- Compute, storage, databases, data transfer, managed networking and logs drive most bills.
- On-demand for flexibility, commitments for steady load, spot for interruptible work.
- Estimate with the provider's calculator; budgets, alerts, tags and reviews give control.
- Delete unused resources, schedule non-production, right-size, use lifecycle rules, commit wisely.

## Key terms

- **FinOps:** The practice of managing cloud costs collaboratively between engineering, finance and business.
- **On-demand:** Pay-per-use pricing without commitment.
- **Savings Plan / Reserved Instance:** Discounts for committing to usage.
- **Spot instance:** Discounted spare capacity that can be interrupted.
- **Right-sizing:** Matching resource sizes to actual needs.
- **Cost allocation tag:** A label used to split costs by project or team.
