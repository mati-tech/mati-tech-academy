---
title: Choosing compute
module: 2
position: 1
minutes: 30
objectives:
  - Compare virtual machines, containers, managed platforms and serverless functions
  - Match compute options to workload characteristics
  - Use pricing models such as on-demand, spot and commitments sensibly
skills: [cloud-solution-architecture]
sources:
  - title: "AWS: Choosing an AWS compute service"
    url: https://docs.aws.amazon.com/decision-guides/latest/compute-on-aws-how-to-choose/choosing-aws-compute-service.html
  - title: "Azure: Choose an Azure compute service"
    url: https://learn.microsoft.com/en-us/azure/architecture/guide/technology-choices/compute-decision-tree
  - title: "Google Cloud: Choose a compute option"
    url: https://cloud.google.com/docs/choosing-a-compute-option
---

## Why this matters

The same application can run on a VM, on Kubernetes, on a container platform or as functions, with very different costs, operational effort and limits. The right choice depends on the workload and the team, and it shapes everything else: deployment, scaling, monitoring and the bill.

## The spectrum: control vs convenience

| Option | Examples | You manage | Good for |
| --- | --- | --- | --- |
| **Virtual machines** | EC2, Azure VMs, Compute Engine | OS, patching, runtime, scaling | Legacy and lift-and-shift apps, special OS needs, licensed software, steady heavy workloads |
| **Managed Kubernetes** | EKS, AKS, GKE | Cluster add-ons, workloads, upgrades (less with autopilot modes) | Many services, platform teams, portability, complex networking |
| **Serverless containers** | AWS Fargate (ECS), Cloud Run, Azure Container Apps | The container image and settings | Most web APIs and workers; scale to zero (Cloud Run, Container Apps) |
| **Platform as a service** | App Service, Elastic Beanstalk, App Engine, Render, Heroku | Code and configuration | Simple web apps, small teams |
| **Functions (FaaS)** | AWS Lambda, Azure Functions, Cloud Run functions | Code | Event handlers, glue, spiky or low traffic, scheduled jobs |
| **Batch / HPC / GPUs** | AWS Batch, Azure Batch, GPU VMs and managed ML platforms | Jobs | Data processing, rendering, ML training |

General guidance: **choose the most managed option that meets your requirements.** Less to operate means more time for the product. Move down the stack (to VMs or self-managed clusters) only for a reason.

## Workload characteristics to consider

- **Traffic shape:** steady (VMs or containers with commitments are cheap), spiky or rare (functions, scale-to-zero containers).
- **Request duration:** functions have time limits (Lambda: 15 minutes); long jobs need containers or batch.
- **State:** stateless services scale easily anywhere; stateful ones need VMs, StatefulSets or managed services.
- **Start-up time:** cold starts matter for latency-sensitive, low-traffic functions.
- **Runtime and dependencies:** special OS, drivers, GPUs, licences.
- **Team skills:** Kubernetes needs operational expertise; a team of three may be better served by Cloud Run or App Service.
- **Portability needs:** containers move between platforms more easily than function code tied to one provider's events.

## Pricing models

- **On-demand:** pay per second/hour, no commitment.
- **Commitments:** Savings Plans / Reserved Instances (AWS), reservations and savings plans (Azure), committed use discounts (Google): 1–3 years for up to roughly 50–70% off for steady baseline usage.
- **Spot / preemptible:** spare capacity at up to ~90% off, but can be reclaimed with short notice; good for batch, CI runners, stateless workers that tolerate interruption.
- **Serverless:** pay per request and execution time; very cheap at low volume, can become expensive at high, steady volume.
- **ARM processors** (AWS Graviton, Azure Cobalt, Google Axion) often give better price-performance if your software supports them.

A common mix: commitments for the steady baseline, on-demand for daily peaks, spot for interruptible work.

## Example decisions

| Workload | Choice | Why |
| --- | --- | --- |
| School website and API, 20 req/s, small team | Cloud Run / Container Apps / Fargate | Containers without managing servers; scales down at night |
| Resize images on upload | Functions triggered by storage events | Event-driven, spiky, short |
| Legacy Windows app needing a specific driver | VMs (scale set) | OS-level control |
| 60 microservices, platform team, service mesh | Managed Kubernetes | Consistent platform at scale |
| Nightly video transcoding | Batch on spot instances | Long, interruptible, cost-sensitive |

## Common mistakes

- **Kubernetes for a single small app** because it's popular.
- **Functions for long-running or steady high-volume work**, hitting limits or high bills.
- **No commitments** for a steady 24/7 baseline, or commitments for unpredictable usage.
- **Ignoring team skills and operational cost.**

## Try it

1. Choose compute for: (a) a Telegram/MAX bot receiving a few hundred messages a day; (b) an API with steady 2,000 req/s all day; (c) training a small ML model weekly.
2. Why might Lambda become more expensive than containers for a busy API?

Possible answers: 1. (a) Functions or a scale-to-zero container (Cloud Run), paying almost nothing at low volume; (b) containers on Fargate/Kubernetes or VMs with commitments for the baseline and autoscaling for peaks; (c) batch jobs or a managed ML training service on spot GPU instances. 2. Per-invocation and per-millisecond pricing adds up with constant high traffic, while a few always-busy containers with committed pricing serve the same load for less; functions shine with spiky or low volume.

## Summary

- Compute ranges from VMs (most control) to functions (most managed); prefer the most managed option that fits.
- Decide by traffic shape, duration, state, start-up, runtime needs, team skills and portability.
- Combine pricing models: commitments for baseline, on-demand for peaks, spot for interruptible work; consider ARM.

## Key terms

- **FaaS:** Functions as a service, event-triggered code billed per execution.
- **Serverless containers:** Running containers without managing servers or clusters.
- **Cold start:** Extra latency when a new function or container instance starts.
- **Spot instance:** Discounted, interruptible capacity.
- **Savings plan / reserved instance:** Discount for committing to usage.
