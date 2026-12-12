---
title: Cloud security fundamentals
module: 1
position: 1
minutes: 25
preview: true
objectives:
  - Apply the shared responsibility model to IaaS, PaaS and SaaS
  - Explain what changes in security when moving to the cloud
  - Name the core domains of cloud security
skills: [cloud-security-posture]
sources:
  - title: "AWS Shared Responsibility Model"
    url: https://aws.amazon.com/compliance/shared-responsibility-model/
  - title: "Microsoft: Shared responsibility in the cloud"
    url: https://learn.microsoft.com/en-us/azure/security/fundamentals/shared-responsibility
  - title: "Cloud Security Alliance: Security Guidance"
    url: https://cloudsecurityalliance.org/research/guidance
---

## Why this matters

Cloud providers invest billions in securing their data centres, hardware and services, yet cloud breaches are in the news every month. Almost all of them are caused by **customer** mistakes: a public storage bucket, a leaked access key, an over-privileged role. Knowing exactly which parts of security are yours is the first step to protecting a cloud environment.

## Shared responsibility

The provider secures the **cloud itself**; you secure **what you put in it and how you configure it**. Where the line falls depends on the service model:

| Layer | On-premises | IaaS (VMs) | PaaS (managed DB, containers) | SaaS (Microsoft 365) |
| --- | --- | --- | --- | --- |
| Physical data centre, hardware | You | Provider | Provider | Provider |
| Hypervisor, host OS | You | Provider | Provider | Provider |
| Guest OS, patching | You | **You** | Provider | Provider |
| Runtime, middleware | You | **You** | Provider (mostly) | Provider |
| Application code | You | **You** | **You** | Provider |
| Network configuration (security groups, firewalls) | You | **You** | **You** (partly) | Provider |
| Identity and access | You | **You** | **You** | **You** |
| Data and its classification | You | **You** | **You** | **You** |
| Configuration of the service | You | **You** | **You** | **You** |

**Identity, data and configuration are always yours**, whatever the service model. The more managed the service, the fewer layers you patch, but you still decide who can access it and how it's configured.

## What changes in the cloud

- **Everything is an API call.** Anyone with valid credentials can create, change or delete infrastructure from anywhere on the internet. **Identity is the new perimeter.**
- **Speed and scale.** Developers create resources in minutes; one misconfiguration in a template is copied everywhere. Security must be automated (policy as code, guardrails).
- **Visibility is different.** No network taps on physical switches; you rely on provider logs (CloudTrail, Activity Log, Cloud Audit Logs), flow logs and service telemetry.
- **Ephemeral resources.** Containers and functions live minutes; incident response needs logs and snapshots captured automatically.
- **New attack surface:** the management plane (console and APIs), metadata services, misconfigured managed services, CI/CD pipelines with cloud credentials.
- **New defences:** organisation-wide guardrails, managed threat detection, encryption by default, immutable infrastructure.

## Domains of cloud security

1. **Governance and posture:** policies, frameworks, benchmarks, posture management.
2. **Identity and access management:** people and workloads, least privilege.
3. **Data protection:** classification, encryption, key management, backups.
4. **Network security:** segmentation, private connectivity, edge protection.
5. **Workload security:** VMs, containers, serverless, APIs, supply chain.
6. **Detection and response:** logging, monitoring, incident response.
7. **Compliance:** mapping controls to laws and standards, evidence.

The rest of the course follows these domains.

## Common mistakes

- **"The provider handles security."** It handles its part only.
- **Treating the network as the main boundary** while access keys are the real keys to the kingdom.
- **Manual security reviews** that can't keep up with automated deployments.
- **No audit logs**, so incidents can't be investigated.

## Try it

1. For each, who is responsible? (a) Patching the OS of an EC2 VM; (b) patching the database engine in Amazon RDS; (c) deciding who can read an S3 bucket; (d) physical security of the data centre.
2. Why is identity called "the new perimeter" in the cloud?

Possible answers: 1. (a) The customer; (b) the provider applies patches (the customer chooses maintenance windows and major upgrades); (c) the customer; (d) the provider. 2. Because cloud resources are controlled through internet-reachable APIs; whoever holds valid credentials with enough permissions can act from anywhere, so protecting identities and permissions matters more than network boundaries.

## Summary

- The provider secures the cloud; you secure your identities, data and configurations in every model, plus OS and code in IaaS.
- In the cloud everything is an API call: identity is the perimeter, automation is essential, and logs provide visibility.
- Cloud security covers governance, IAM, data, network, workloads, detection and response, and compliance.

## Key terms

- **Shared responsibility model:** The division of security duties between provider and customer.
- **IaaS / PaaS / SaaS:** Infrastructure, platform and software as a service.
- **Management plane:** The APIs and console used to control cloud resources.
- **Misconfiguration:** An insecure setting, the most common cause of cloud breaches.
