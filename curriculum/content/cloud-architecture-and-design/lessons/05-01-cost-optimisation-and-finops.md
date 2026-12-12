---
title: Cost optimisation and FinOps
module: 5
position: 1
minutes: 35
objectives:
  - Build a cost model for an architecture and compare options
  - Find and remove waste with right-sizing, scheduling and storage tiers
  - Use commitments and spot capacity wisely
  - "Run FinOps practices: visibility, ownership, budgets and unit costs"
skills: [cloud-finops]
sources:
  - title: "FinOps Foundation: FinOps Framework"
    url: https://www.finops.org/framework/
  - title: "AWS Well-Architected: Cost Optimization pillar"
    url: https://docs.aws.amazon.com/wellarchitected/latest/cost-optimization-pillar/welcome.html
  - title: "AWS Pricing Calculator"
    url: https://calculator.aws/
---

## Why this matters

Cloud costs are easy to start and hard to control: anyone can create resources, prices have many dimensions, and a forgotten test cluster or a chatty architecture quietly adds thousands per month. Architects are expected to estimate costs before building and to design for cost efficiency. **FinOps** brings engineering, finance and business together so cloud spending delivers value.

## Cost drivers

- **Compute:** instance hours, vCPU/memory seconds, function invocations and duration.
- **Storage:** GB-months by class, IOPS/throughput for disks, snapshots.
- **Data transfer:** egress to the internet, cross-region, and often cross-AZ traffic; NAT gateway processing; load balancer capacity units.
- **Managed services:** database instance hours and storage, requests (API Gateway, DynamoDB), queries scanned (BigQuery, Athena).
- **Support plans, licences** (Windows, SQL Server), and marketplace software.

## Building a cost model

Estimate before building, with the provider's calculator or a simple model, and compare designs:

```python
HOURS = 730                                     # hours per month

prices = {                                      # illustrative on-demand prices (USD); check your region
    "app_vcpu_hour": 0.04048,                   # container vCPU-hour (Fargate-like)
    "app_gb_hour": 0.004445,                    # container GB-hour
    "db_instance_hour": 0.36,                   # medium managed PostgreSQL, Multi-AZ doubles it
    "db_storage_gb": 0.23,                      # Multi-AZ storage GB-month
    "s3_gb": 0.023,
    "cdn_egress_gb": 0.085,
    "nat_hour": 0.045, "nat_gb": 0.045,
}

def monthly(tasks, vcpu, gb, multi_az=True, nat_gb=500, s3_gb=2000, cdn_gb=5000, db_gb=200):
    app = tasks * HOURS * (vcpu * prices["app_vcpu_hour"] + gb * prices["app_gb_hour"])
    db = HOURS * prices["db_instance_hour"] * (2 if multi_az else 1) + db_gb * prices["db_storage_gb"]
    nat = 2 * HOURS * prices["nat_hour"] + nat_gb * prices["nat_gb"]          # one NAT per AZ, 2 AZs
    storage_cdn = s3_gb * prices["s3_gb"] + cdn_gb * prices["cdn_egress_gb"]
    parts = {"app": app, "database": db, "nat": nat, "storage+cdn": storage_cdn}
    return parts, sum(parts.values())

for label, args in [("baseline 6 tasks, 1 vCPU / 2 GB", dict(tasks=6, vcpu=1, gb=2)),
                    ("right-sized 4 tasks, 0.5 vCPU / 1 GB", dict(tasks=4, vcpu=0.5, gb=1)),
                    ("…and VPC endpoints instead of NAT for S3/ECR", dict(tasks=4, vcpu=0.5, gb=1, nat_gb=50))]:
    parts, total = monthly(**args)
    detail = ", ".join(f"{k} ${v:,.0f}" for k, v in parts.items())
    print(f"{label:46s} ${total:7,.0f}/month  ({detail})")
```

```text
baseline 6 tasks, 1 vCPU / 2 GB                $  1,347/month  (app $216, database $572, nat $88, storage+cdn $471)
right-sized 4 tasks, 0.5 vCPU / 1 GB           $  1,203/month  (app $72, database $572, nat $88, storage+cdn $471)
…and VPC endpoints instead of NAT for S3/ECR   $  1,183/month  (app $72, database $572, nat $68, storage+cdn $471)
```

(Prices are illustrative and change; always use current regional prices.) The model shows where money goes and which changes matter: here the Multi-AZ database and CDN egress dominate, so tuning containers helps less than you might expect. Commitments on the database and caching to reduce egress would be the next levers.

## Reducing cost

1. **Visibility:** tag every resource (team, product, environment, cost centre); enable cost reports per tag; activate anomaly detection.
2. **Eliminate waste:** idle and forgotten resources (unattached volumes, old snapshots, unused load balancers and IPs, oversized test environments); schedule non-production to stop at night and weekends (saves ~65% of their compute).
3. **Right-size:** use metrics to choose instance/task sizes (Compute Optimizer, Azure Advisor, Recommender); move to newer generations and ARM where possible.
4. **Pricing models:** commitments (Savings Plans, reservations, committed use) for the steady baseline after right-sizing; spot for interruptible work.
5. **Architecture:** caching and CDNs to cut compute and egress; storage lifecycle; private endpoints instead of NAT; serverless for spiky loads; reducing cross-AZ chatter; batching.
6. **Unit economics:** track cost per customer, per order, per student, per 1,000 requests. Total cost may grow with the business; cost per unit should fall.

## FinOps practices

The FinOps lifecycle is **inform → optimise → operate**:

- **Inform:** allocation by tags and accounts, showback/chargeback to teams, forecasts.
- **Optimise:** the actions above, prioritised by savings and effort.
- **Operate:** budgets and alerts per team, cost reviews in sprint rituals, policies (required tags, allowed instance types), cost checks in pull requests (Infracost shows the cost change of Terraform plans).

Engineers make most cost decisions, so give them the data and responsibility.

## Common mistakes

- **No tags**, so nobody knows who spends what.
- **Buying commitments before right-sizing** (locking in waste).
- **Ignoring data transfer and NAT costs.**
- **Optimising pennies** while a large architectural cost goes unnoticed.

## Try it

1. A company's non-production environments run 24/7 and cost $8,000/month in compute. Estimate the saving from running them only 12 hours on weekdays.
2. List three architecture changes that reduce data transfer costs.

Possible answers: 1. Running 60 of 168 hours a week is ~36% of the time, so about $8,000 × 0.64 ≈ $5,100 saved per month (storage and always-on managed services still cost something). 2. A CDN for static and cacheable content; VPC/private endpoints for traffic to object storage and registries instead of NAT; keeping chatty services and their databases in the same AZ where reliability allows, compressing responses, and avoiding unnecessary cross-region replication.

## Summary

- Know the cost drivers: compute, storage, data transfer, managed service usage, licences.
- Model costs before building and compare designs; check which components dominate.
- Tag, remove waste, schedule non-production, right-size, then commit; use spot and better architecture.
- FinOps: inform, optimise, operate, with unit costs and engineers owning their spending.

## Key terms

- **FinOps:** A practice bringing financial accountability to cloud spending.
- **Right-sizing:** Matching resource sizes to actual needs.
- **Showback / chargeback:** Reporting / billing costs to the teams that incur them.
- **Unit cost:** Cost per business unit, such as per order or per user.
- **Egress:** Data transferred out of a cloud region or to the internet, usually charged.
