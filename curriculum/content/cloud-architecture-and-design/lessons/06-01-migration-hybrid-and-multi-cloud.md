---
title: Migration, hybrid and multi-cloud
module: 6
position: 1
minutes: 30
objectives:
  - Plan a migration with discovery, the 7 Rs and waves
  - Migrate databases and applications with minimal downtime
  - Decide when hybrid or multi-cloud strategies are justified
skills: [cloud-solution-architecture]
sources:
  - title: "AWS Prescriptive Guidance: Migration strategies (the 7 Rs)"
    url: https://docs.aws.amazon.com/prescriptive-guidance/latest/large-migration-guide/migration-strategies.html
  - title: "Microsoft Cloud Adoption Framework: Migrate"
    url: https://learn.microsoft.com/en-us/azure/cloud-adoption-framework/migrate/
  - title: "Google Cloud: Migration to Google Cloud"
    url: https://cloud.google.com/architecture/migration-to-gcp-getting-started
---

## Why this matters

Many organisations still run their systems in their own server rooms: a university's student records, a bank's branch applications, a hospital's imaging archive. Moving them to the cloud (or deciding not to) is a major project with real risks: downtime, data loss, surprise costs and applications that behave badly in a new environment. A structured approach keeps migrations predictable.

## Phases

1. **Assess:** inventory applications, servers, dependencies, data volumes, licences, owners and business criticality (discovery tools like AWS Application Discovery Service, Azure Migrate, Google Migration Center help). Build a business case with costs before and after.
2. **Mobilise:** landing zone, network connectivity, identity, security baseline, skills and a pilot migration.
3. **Migrate and modernise** in **waves** of related applications, starting with low-risk ones to build experience.
4. **Operate and optimise:** right-size, tune costs, decommission old hardware.

## The 7 Rs

| Strategy | What | When |
| --- | --- | --- |
| **Retire** | Switch it off | Unused or duplicate applications (often 10%+ of a portfolio) |
| **Retain** | Keep on-premises for now | Recently upgraded, hard constraints, not worth moving yet |
| **Rehost** ("lift and shift") | Move VMs as they are | Speed, data centre exit; optimise later |
| **Relocate** | Move a whole virtualisation platform (for example VMware to VMware-based cloud services) | Large VMware estates, fast moves |
| **Replatform** ("lift, tinker and shift") | Small changes: managed database, containers | Gains with modest effort |
| **Repurchase** | Replace with SaaS | Commodity functions (email, HR, CRM) |
| **Refactor / re-architect** | Redesign as cloud-native | Business-critical systems needing scale, agility or big cost changes |

Most portfolios use a mix; a common path is rehost or replatform first, then refactor the systems that matter most.

## Migrating data and cutting over

- **Database migration** with minimal downtime: initial full load plus **continuous replication** (AWS DMS, Azure Database Migration Service, Google Database Migration Service, native replication), then a short cutover window when writes stop, replication catches up, and the application switches.
- **Large files:** online transfer (DataSync, AzCopy, Storage Transfer Service) or physical devices (Snowball, Data Box, Transfer Appliance) for hundreds of terabytes over slow links.
- **Cutover plan:** rehearsed steps, DNS TTLs lowered in advance, validation checks (row counts, checksums, smoke tests), a **rollback plan** with a point of no return, and communication to users.
- Run old and new in parallel when the risk is high.

## Hybrid cloud

Keeping some systems on-premises while others run in the cloud is normal for years during migration, and sometimes permanently: latency to factory machines, data residency, mainframes, or investment already made. Hybrid needs reliable connectivity (VPN/dedicated links), shared identity, consistent security and monitoring, and sometimes cloud services running on-premises (AWS Outposts, Azure Local/Arc, Google Distributed Cloud).

## Multi-cloud

Using several providers on purpose. Good reasons:

- Using the **best service** from each (for example BigQuery for analytics while applications run elsewhere).
- **Regulation or sovereignty** requirements, or customer demands.
- Acquisitions that bring another cloud.
- Negotiating leverage and avoiding dependence for specific critical services.

Costs: teams must learn several platforms, security and networking get more complex, data egress between clouds is expensive, and you often lose access to each provider's best managed services if you insist on the lowest common denominator. "Multi-cloud for resilience" (running the same system active-active on two clouds) is very expensive and rarely justified; multi-region within one provider covers most needs.

Portability helpers: containers and Kubernetes, Terraform, open data formats, OpenTelemetry, and keeping business logic away from proprietary APIs where cheap to do so.

## Common mistakes

- **Migrating everything with lift-and-shift and never optimising**, so cloud costs exceed the old data centre.
- **Skipping discovery**, then breaking undocumented dependencies.
- **No rollback plan for cutover.**
- **Multi-cloud by default** without a clear reason.

## Try it

1. A university runs 40 applications on-premises: an old student records system, email, a learning platform, a payroll system and 20 small departmental sites. Suggest a strategy for each category.
2. Why might a 500 TB video archive move by physical device instead of over the network?

Possible answers: 1. Email → repurchase (Microsoft 365/Google Workspace); learning platform → replatform to managed containers and database or repurchase as SaaS; student records → rehost first (or retain until replaced) then refactor or replace; payroll → repurchase or retain depending on local regulation; departmental sites → consolidate onto a managed hosting platform or retire unused ones. 2. At 100 Mbit/s, 500 TB would take more than a year to transfer; even at 1 Gbit/s about 50 days, competing with normal traffic. A physical transfer device moves it in days to weeks.

## Summary

- Migrate in phases: assess, mobilise, migrate in waves, optimise.
- Choose among the 7 Rs per application; rehost or replatform first, refactor what matters.
- Use continuous replication and rehearsed cutovers with rollback plans; physical devices for huge data.
- Hybrid is common; multi-cloud needs clear reasons because it adds cost and complexity.

## Key terms

- **7 Rs:** Retire, retain, rehost, relocate, replatform, repurchase, refactor.
- **Lift and shift:** Moving applications without changes.
- **Migration wave:** A group of applications migrated together.
- **Cutover:** Switching from the old to the new system.
- **Hybrid cloud:** Combining on-premises and cloud environments.
- **Multi-cloud:** Using more than one cloud provider.
