---
title: Final check
module: 6
position: 3
minutes: 30
objectives:
  - Review the main ideas of the whole course
  - Review an architecture against a complete checklist
  - Show the course outcomes in a final quiz
skills: [cloud-solution-architecture, cloud-resilience-design, cloud-finops]
sources:
  - title: "AWS Well-Architected Framework"
    url: https://docs.aws.amazon.com/wellarchitected/latest/framework/welcome.html
  - title: "Azure Well-Architected Framework"
    url: https://learn.microsoft.com/en-us/azure/well-architected/
---

## You've reached the end

You can now design cloud solutions like an architect: start from requirements, structure accounts with guardrails, choose compute, data and integration services, design networks, availability and disaster recovery, protect data and meet residency rules, model and optimise costs, operate at scale, plan migrations, and present it all with ADRs, diagrams and clear trade-offs. The final quiz checks the ideas; the capstone asks for a full architecture.

## Review: what you can now do

| Module | You can… |
| --- | --- |
| 1. Foundations | Review against the Well-Architected pillars; design landing zones with guardrails; write ADRs and C4 diagrams |
| 2. Compute and integration | Choose VMs, containers, PaaS or functions; design serverless and event-driven systems; integrate with gateways, messaging and legacy |
| 3. Data | Choose managed data services and storage tiers; design data platforms; protect data with keys, classification and residency |
| 4. Networking and resilience | Plan IP ranges and hub-and-spoke networks; calculate availability; design multi-AZ, multi-region and DR |
| 5. Cost, performance, operations | Build cost models and FinOps practice; apply scaling patterns; operate with IaC, policy and platforms |
| 6. Strategy | Plan migrations with the 7 Rs; decide on hybrid and multi-cloud; design a full platform |

## An architecture review checklist

```text
Requirements  users, SLOs, RPO/RTO, residency, compliance, budget, growth
Accounts      landing zone, environments separated, guardrails, central identity and logs
Compute       most managed option that fits; autoscaling; multi-AZ; static stability
Data          right store per access pattern; Multi-AZ; PITR; immutable cross-account backups; lifecycle
Integration   async where possible; idempotency; DLQs; gateways; anti-corruption layers
Network       non-overlapping IPs; private subnets; private endpoints; hub-and-spoke; edge with WAF/CDN
Security      least privilege; MFA; encryption and key control; secrets manager; classification; posture monitoring
Resilience    no SPOF; dependency analysis; DR strategy tested; graceful degradation
Cost          model and unit cost; tags; budgets; right-size; commitments; waste removed
Operations    IaC; CI/CD; observability and SLOs; runbooks; patching; quotas; sustainability
Decisions     ADRs; diagrams; trade-offs stated
```

## Where to go next

- **Cloud Security** for deeper protection of cloud environments.
- **Kubernetes**, **Infrastructure as Code**, **CI/CD** and **Monitoring** courses to build and run your designs.
- Certifications: AWS Certified Solutions Architect (Associate, Professional), Microsoft Azure Solutions Architect Expert, Google Professional Cloud Architect.
- Practise: design one system a week and review it against the checklist with a peer.

## Common mistakes to avoid from now on

- Designing before understanding requirements and constraints.
- Single-AZ production, untested backups, replication mistaken for backup.
- Ignoring data transfer, video and NAT costs.
- Undocumented decisions and diagrams nobody can read.

## Try it

Choose a system you know (your own project, a university portal, a mobile-money service) and write a two-page architecture: requirements, context and container diagrams, three ADRs, a cost estimate, and a review against the checklist above.

## Summary

- Architecture is trade-offs guided by requirements and the Well-Architected pillars.
- Strong foundations (accounts, identity, network, guardrails) make everything else safer.
- Resilience, security and cost are designed in, measured and tested.
- Clear documentation and communication are part of the architect's job.

## Key terms

- **Architecture review:** A structured evaluation of a design against requirements and best practices.
- **Reference architecture:** A proven design template for a common scenario.
