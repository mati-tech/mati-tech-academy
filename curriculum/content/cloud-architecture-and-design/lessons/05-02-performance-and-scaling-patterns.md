---
title: Performance and scaling patterns
module: 5
position: 2
minutes: 30
objectives:
  - Apply caching, read replicas, CDNs and asynchronous processing in cloud designs
  - Configure autoscaling for compute and data services
  - Reduce latency for distant users with edge and regional placement
  - Load test and tune for performance efficiency
skills: [cloud-solution-architecture]
sources:
  - title: "AWS Well-Architected: Performance Efficiency pillar"
    url: https://docs.aws.amazon.com/wellarchitected/latest/performance-efficiency-pillar/welcome.html
  - title: "Azure Architecture Center: Performance efficiency patterns"
    url: https://learn.microsoft.com/en-us/azure/well-architected/performance-efficiency/design-patterns
  - title: "Google Cloud: Performance optimization"
    url: https://cloud.google.com/architecture/framework/performance-optimization
---

## Why this matters

Users leave slow apps, and slow systems usually cost more because they use resources inefficiently. The cloud gives you many tools to be fast at scale, but they only help when applied to the real bottleneck, measured with real numbers.

## Know the target and the bottleneck

Start from requirements (p95 latency per user journey, throughput, peak events like exam results day) and measure where time goes: traces, database query statistics, load tests. Typical bottlenecks: the database, chatty calls between services, large payloads over slow mobile networks, and cold starts.

## Patterns

| Pattern | Cloud services | Helps with |
| --- | --- | --- |
| **CDN and edge caching** | CloudFront, Azure Front Door, Cloud CDN | Static assets, cacheable API responses, distant users |
| **In-memory cache** | ElastiCache/MemoryDB, Azure Cache for Redis, Memorystore | Hot reads, sessions, rate limits |
| **Read replicas** | RDS/Aurora replicas, Azure read replicas, Cloud SQL replicas | Read-heavy databases |
| **Asynchronous processing** | SQS/SNS/EventBridge, Service Bus, Pub/Sub | Slow work out of the request path; smoothing spikes |
| **Database proxy / pooling** | RDS Proxy, PgBouncer | Many short connections (serverless) |
| **Purpose-built stores** | DynamoDB/Cosmos DB, OpenSearch, warehouses | Specific access patterns at scale |
| **Compression and modern protocols** | HTTP/2/3, Brotli, image optimisation at the edge | Mobile and slow networks |
| **Regional placement** | Regions near users, multi-region read replicas | Latency for global users |

## Autoscaling

- **Compute:** target tracking on CPU, request count per target, or queue depth (better for workers); scheduled scaling for known events; predictive scaling where available. Set minimums for availability and maximums for cost.
- **Containers on Kubernetes:** HPA for pods plus Karpenter or cluster autoscaler for nodes.
- **Functions:** scale automatically; control with concurrency limits.
- **Databases:** read replicas (sometimes auto-scaling), serverless capacity (Aurora Serverless v2, DynamoDB on-demand), storage autoscaling; write scaling usually needs design (partitioning).
- Watch **warm-up time**: scaling is not instant; keep headroom and pre-scale before planned peaks.

## Latency for distant users

For users far from the region (for example Afghanistan or Central Asia served from Frankfurt), every round trip adds ~80–150 ms:

- Serve static and cacheable content from the CDN edge.
- Reduce round trips: fewer requests per screen (batching, BFF endpoints), HTTP/2 or HTTP/3 connection reuse.
- Terminate TLS at the edge.
- Consider a region closer to most users if data residency allows, or edge compute for simple logic.

## Performance testing and tuning

- Load test at expected and peak volumes (k6, JMeter, Locust, Azure Load Testing, Distributed Load Testing on AWS) in a production-like environment.
- Profile and fix the top bottleneck, then repeat (the bottleneck moves).
- Review instance families (compute-, memory-optimised, ARM), database indexes and query plans, connection pooling, and payload sizes.
- Performance and cost are linked: efficient code and right-sized resources are cheaper.

## Common mistakes

- **Scaling the app tier** when the database is the bottleneck.
- **Autoscaling on CPU** for queue workers that are I/O-bound.
- **No pre-scaling** before known traffic spikes.
- **Optimising without measuring.**

## Try it

1. On results day, 500,000 students check exam results within an hour. Results don't change after publication. Design for performance.
2. A Lambda-based API exhausts PostgreSQL connections under load. Two fixes?

Possible answers: 1. Publish results as precomputed, cacheable responses (or static files per student behind signed URLs) served through the CDN; a lightweight lookup API with a cache in front of read replicas; pre-scale compute and warm caches before publication; a waiting room or rate limits as protection; load test beforehand at 2× expected peak. 2. Put RDS Proxy (or PgBouncer) between the functions and the database to pool connections, and limit function concurrency (or queue writes); also reuse connections across invocations.

## Summary

- Start from targets, measure, and fix the actual bottleneck.
- Use CDNs, caches, replicas, async processing, connection pooling and purpose-built stores.
- Autoscale compute on the right metrics, plan for warm-up, pre-scale for events; scale data deliberately.
- Reduce round trips and use the edge for distant users; load test and iterate.

## Key terms

- **Performance efficiency:** Using resources efficiently to meet requirements as demand changes.
- **Target tracking:** Autoscaling to keep a metric near a target value.
- **Predictive / scheduled scaling:** Scaling ahead of forecast or known demand.
- **Connection pooling:** Reusing database connections across requests.
- **Edge:** Locations close to users run by CDN providers.
