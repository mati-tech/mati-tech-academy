---
title: The Well-Architected pillars
module: 1
position: 1
minutes: 30
preview: true
objectives:
  - Explain the six Well-Architected pillars and their trade-offs
  - Review an architecture against the pillars and find its biggest risks
  - Describe the role of a cloud solutions architect
skills: [cloud-solution-architecture]
sources:
  - title: "AWS Well-Architected Framework: The pillars"
    url: https://docs.aws.amazon.com/wellarchitected/latest/framework/the-pillars-of-the-framework.html
  - title: "Microsoft Azure Well-Architected Framework"
    url: https://learn.microsoft.com/en-us/azure/well-architected/
  - title: "Google Cloud Architecture Framework"
    url: https://cloud.google.com/architecture/framework
---

## Why this matters

It's easy to build something in the cloud; it's hard to build something that stays secure, survives failures, performs well, doesn't surprise you with the bill and can be run by a small team. The big providers have written down what experienced architects look for as **Well-Architected frameworks**. Using them gives you a checklist for designs, a shared vocabulary with colleagues and customers, and the backbone of most cloud architecture certifications.

## The six pillars (AWS version)

| Pillar | Key question | Examples of good practice |
| --- | --- | --- |
| **Operational excellence** | Can we run, change and improve it safely? | Infrastructure as code, small reversible changes, observability, runbooks, learning from incidents |
| **Security** | Are data and systems protected? | Strong identity, least privilege, encryption, traceability, protection at every layer, incident readiness |
| **Reliability** | Does it work correctly and recover from failure? | Multi-AZ, automatic recovery, tested backups, quotas and limits managed, change management |
| **Performance efficiency** | Does it use resources well as demand changes? | Right service for the job, scaling, caching, measuring and experimenting |
| **Cost optimisation** | Does it deliver value at the lowest cost? | Right-sizing, paying only for what you use, commitments, cost visibility per team |
| **Sustainability** | Does it minimise environmental impact? | Efficient regions and hardware, high utilisation, less data stored and moved |

Azure's framework has five pillars (reliability, security, cost optimisation, operational excellence, performance efficiency); Google's has security, reliability, cost, operational excellence, performance and sustainability. The ideas match.

## Trade-offs between pillars

Pillars pull against each other:

- Multi-region active-active improves **reliability** but raises **cost** and operational complexity.
- Larger instances improve **performance** but cost more; autoscaling small ones may do better on both.
- Strict network isolation improves **security** but can complicate **operations**.

An architect's job is to choose consciously, based on **requirements** (an internal reporting tool doesn't need 99.99% availability) and to **document** the choice.

## Reviewing a design

A Well-Architected review asks structured questions per pillar and records risks:

1. Describe the workload: purpose, users, criticality, data sensitivity, SLOs.
2. Walk through each pillar's questions (the providers publish them; the AWS Well-Architected Tool, Azure Advisor and Well-Architected assessments help).
3. Mark **high-risk issues** (no backups tested, admin access without MFA, single AZ for a critical system).
4. Prioritise improvements by risk and effort; review again periodically (designs drift).

Example findings for a small company's app:

```text
Workload: school management SaaS, 40 schools, PostgreSQL + 2 VMs, one AZ
HIGH  Reliability   Single AZ for app and database; backups never restored
HIGH  Security      Root/owner account used daily; no MFA
MED   Operations    Servers configured by hand; no IaC; no alerting
MED   Cost          VMs sized for peak 24/7; no budgets or alerts
LOW   Performance   No CDN for static files
```

## The architect's role

A cloud solutions architect translates business needs into a design, chooses services, documents decisions and trade-offs, estimates cost, guides teams through implementation and reviews. Good architects stay hands-on enough to know what really works, communicate clearly with non-technical people, and prefer simple designs.

## Common mistakes

- **Optimising one pillar** (for example performance) and ignoring others (cost, security).
- **Copying a reference architecture** without checking it fits the requirements.
- **Reviews done once and forgotten.**
- **Undocumented trade-offs**, so nobody knows why the design looks the way it does.

## Try it

1. Which pillar is most at risk in each case? (a) The database password is in the Git repository. (b) All servers are in one availability zone. (c) A test environment runs 24/7 with production-sized instances.
2. Give one example of a trade-off between reliability and cost.

Possible answers: 1. (a) Security; (b) reliability; (c) cost optimisation (and sustainability). 2. A warm-standby copy of production in a second region shortens recovery from a regional outage but roughly doubles some infrastructure costs; for a non-critical internal tool, backups restored on demand may be the better balance.

## Summary

- The Well-Architected pillars: operational excellence, security, reliability, performance efficiency, cost optimisation, sustainability.
- They trade off against each other; requirements decide, and decisions are documented.
- Reviews identify high-risk issues per pillar and are repeated regularly.
- Architects connect business needs to technical designs and communicate trade-offs.

## Key terms

- **Well-Architected Framework:** Provider guidance for evaluating cloud architectures.
- **Workload:** A set of components delivering business value, such as an application.
- **Pillar:** One area of quality in the framework.
- **High-risk issue:** A finding likely to cause significant harm if not addressed.
- **Solutions architect:** A role designing systems to meet business requirements.
