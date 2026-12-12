---
title: Shared responsibility and choosing a provider
module: 1
position: 2
minutes: 25
objectives:
  - Explain the shared responsibility model for IaaS, PaaS and SaaS
  - List the security tasks that always remain the customer's
  - Compare cloud providers on criteria that matter
  - Consider data location, compliance and lock-in
skills: [cloud-concepts]
sources:
  - title: "AWS: Shared Responsibility Model"
    url: https://aws.amazon.com/compliance/shared-responsibility-model/
  - title: "Microsoft Learn: Shared responsibility in the cloud"
    url: https://learn.microsoft.com/en-us/azure/security/fundamentals/shared-responsibility
---

## Why this matters

Most cloud breaches aren't caused by providers being hacked. They're caused by customers: a storage bucket left public, a database open to the internet, an access key pushed to GitHub. The **shared responsibility model** makes clear who must do what. Getting it wrong is how companies end up in the news.

## Security "of" and "in" the cloud

AWS puts it this way:

- The provider is responsible for security **of** the cloud: data centres, hardware, the virtualisation layer, the global network, and the managed services' own software.
- The customer is responsible for security **in** the cloud: what you configure and put there.

How the line moves:

| Task | IaaS (VM) | PaaS (managed DB, app platform) | SaaS |
| --- | --- | --- | --- |
| Physical security, hardware | Provider | Provider | Provider |
| Operating system patching | **Customer** | Provider | Provider |
| Application code and its patching | **Customer** | **Customer** | Provider |
| Network rules (firewalls, security groups) | **Customer** | Mostly **customer** | Provider |
| Identity and access (who can log in, what they can do) | **Customer** | **Customer** | **Customer** |
| Your data: classification, encryption choices, backups | **Customer** | **Customer** | **Customer** |

Whatever the model, **identities, access settings and data** stay with you. A SaaS provider can't stop an employee from sharing a confidential folder with "anyone with the link".

## Choosing a provider

The big three (AWS, Microsoft Azure, Google Cloud) offer hundreds of services worldwide. Regional and smaller providers can be simpler, cheaper, closer to your users or required by local law. Compare on:

- **Services you actually need** (VMs, managed databases, Kubernetes, AI services) and their maturity.
- **Regions:** locations near your users, and in the countries where your data may legally be stored.
- **Compliance:** certifications such as ISO 27001, SOC 2, or national requirements for personal data and government systems.
- **Pricing and support:** list prices, egress (data transfer out) charges, discounts, and what support plans include.
- **Ecosystem and skills:** documentation, community, and what your team already knows.
- **Availability where you are:** sanctions, payment methods and local regulations can limit which providers you can legally use. Check the current situation for your country and organisation.

## Lock-in and portability

Managed services save work but tie you to one provider's APIs. Ways to keep options open where it matters:

- containers (Docker) and Kubernetes run on almost any provider;
- open-source databases (PostgreSQL, MySQL) rather than proprietary ones when you don't need special features;
- infrastructure as code (lesson 5.3) to document and recreate setups;
- regular exports of your data.

Full portability is expensive; decide consciously where lock-in is acceptable.

## Common mistakes

- **"The provider handles security."** Only its part.
- **Choosing by brand** without checking regions, compliance and costs for your case.
- **Ignoring egress costs**, which can make leaving or multi-cloud expensive.
- **No exit plan** for critical data.

## Try it

For a small online shop using a managed PostgreSQL database and a PaaS for the web app, list three security tasks that remain the shop's responsibility.

Possible answer: controlling who has access to the cloud account and the database (strong passwords or keys, MFA, least privilege); keeping the application and its dependencies patched and secure; protecting the data (network access to the database only from the app, encryption settings, tested backups and exports). Others: configuring logging, handling secrets safely.

## Summary

- The provider secures the cloud itself; you secure what you put in it.
- Moving from IaaS to SaaS shifts patching and infrastructure to the provider, but identity, access and data always remain yours.
- Choose providers on services, regions, compliance, cost, ecosystem and legal availability.
- Manage lock-in consciously with containers, open standards, IaC and data exports.

## Key terms

- **Shared responsibility model:** The division of security tasks between provider and customer.
- **Data residency:** Requirements about the country where data is stored.
- **Compliance:** Meeting legal, regulatory and contractual requirements.
- **Egress:** Data transferred out of a cloud provider, often charged.
