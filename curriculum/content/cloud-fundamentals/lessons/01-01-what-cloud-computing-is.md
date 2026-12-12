---
title: What cloud computing is
module: 1
position: 1
minutes: 20
preview: true
objectives:
  - Define cloud computing using its five essential characteristics
  - Compare IaaS, PaaS and SaaS with examples
  - Compare public, private, hybrid and multi-cloud deployments
  - Weigh the benefits and drawbacks of the cloud
skills: [cloud-concepts]
sources:
  - title: "NIST SP 800-145: The NIST Definition of Cloud Computing"
    url: https://csrc.nist.gov/pubs/sp/800/145/final
  - title: "AWS: What is cloud computing?"
    url: https://aws.amazon.com/what-is-cloud-computing/
---

## Why this matters

Before the cloud, launching a website meant buying servers, waiting weeks for delivery, installing them in a data centre, and guessing how much capacity you'd need for the next three years. Today you can rent a server in a minute, pay by the second and give it back when you're done. That change shaped how almost all modern software is built and run, and cloud skills appear in most IT job descriptions.

## A precise definition

The widely used NIST definition says cloud computing has **five essential characteristics**:

1. **On-demand self-service:** you create resources yourself, through a web console or API, without calling anyone.
2. **Broad network access:** you reach them over the network from any device.
3. **Resource pooling:** the provider's hardware is shared by many customers (tenants), who are kept isolated.
4. **Rapid elasticity:** capacity can grow and shrink quickly, often automatically.
5. **Measured service:** usage is metered, and you pay for what you use.

A server you rent by the year and request by email isn't really "cloud", even if it's in someone else's data centre.

## Service models

| Model | You manage | Provider manages | Examples |
| --- | --- | --- | --- |
| **IaaS** (Infrastructure as a Service) | Operating system, runtime, application, data | Hardware, virtualisation, network, data centre | Virtual machines (Amazon EC2, Azure Virtual Machines, Google Compute Engine), block storage |
| **PaaS** (Platform as a Service) | Application code and data | Everything below, including OS and runtime | Render, Heroku, Azure App Service, Google App Engine, managed databases |
| **SaaS** (Software as a Service) | Your data and settings | The whole application | Gmail, Microsoft 365, Salesforce, Zoom |

Moving up from IaaS to SaaS, you manage less and control less. Newer models fit in between: **containers as a service** and **serverless functions (FaaS)**, where you provide only code or a container image (module 2).

An analogy: IaaS is renting an empty flat, PaaS is a furnished flat, SaaS is a hotel room.

## Deployment models

- **Public cloud:** shared infrastructure run by a provider such as AWS, Microsoft Azure, Google Cloud, Oracle Cloud, Alibaba Cloud, or regional providers (for example Yandex Cloud, VK Cloud, OVHcloud, Hetzner).
- **Private cloud:** cloud-style self-service on infrastructure dedicated to one organisation, often on premises (for example with OpenStack or VMware).
- **Hybrid cloud:** private or on-premises systems connected to a public cloud, with workloads in both.
- **Multi-cloud:** using several public providers, for resilience, features or negotiating power, at the cost of more complexity.

## Benefits and drawbacks

| Benefits | Drawbacks and risks |
| --- | --- |
| No upfront hardware costs; pay as you go | Costs can grow unexpectedly without control (module 6) |
| Fast to start and to scale | Less control over hardware and some configuration |
| Global reach: data centres in many countries | Dependence on a provider (lock-in) and on internet connectivity |
| Managed services reduce operational work | Data location and legal requirements must be checked |
| High reliability options built in | Misconfiguration is a leading cause of cloud security incidents |

The cloud isn't automatically cheaper: a steady, predictable workload on owned hardware can cost less. Its main advantages are speed, flexibility and managed services.

## Common mistakes

- **Calling any remote server "cloud".** Check the five characteristics.
- **Assuming the provider secures everything** (lesson 1.2).
- **Lifting and shifting** everything unchanged and then being surprised by the bill.
- **Ignoring data residency rules**, such as laws requiring certain personal data to be stored in your country.

## Try it

Classify each as IaaS, PaaS or SaaS:

1. A company uses Google Workspace for email.
2. A developer deploys a Python app to Render by pushing to GitHub.
3. An admin rents an Ubuntu virtual machine and installs PostgreSQL on it.
4. A team uses a managed PostgreSQL service where the provider patches and backs it up.

Possible answers: 1. SaaS. 2. PaaS. 3. IaaS. 4. PaaS (often called database as a service).

## Summary

- Cloud = on-demand self-service, network access, pooled resources, elasticity and metered use.
- IaaS, PaaS and SaaS move more management to the provider; serverless and containers sit in between.
- Public, private, hybrid and multi-cloud describe where and how it's deployed.
- The cloud brings speed and flexibility, but needs cost control, security and attention to lock-in and data location.

## Key terms

- **IaaS / PaaS / SaaS:** Infrastructure, platform and software as a service.
- **Tenant:** A customer sharing a provider's infrastructure.
- **Elasticity:** The ability to grow and shrink capacity quickly.
- **Hybrid cloud:** A mix of on-premises or private infrastructure and public cloud.
- **Vendor lock-in:** Dependence on one provider that makes switching costly.
