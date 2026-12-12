---
title: Choosing managed data services
module: 3
position: 1
minutes: 30
objectives:
  - Select managed databases, caches and object storage classes for a workload
  - Plan backups, point-in-time recovery, retention and lifecycle rules
  - Weigh managed services against self-managed databases
skills: [cloud-solution-architecture]
sources:
  - title: "AWS: Choosing an AWS database service"
    url: https://docs.aws.amazon.com/decision-guides/latest/databases-on-aws-how-to-choose/databases-on-aws-how-to-choose.html
  - title: "Amazon S3 storage classes"
    url: https://aws.amazon.com/s3/storage-classes/
  - title: "Azure: Choose a data store"
    url: https://learn.microsoft.com/en-us/azure/architecture/guide/technology-choices/data-store-overview
---

## Why this matters

Running databases yourself means patching, backups, replication, failover and 3 a.m. disk alerts. Managed data services take most of that away for a price. Choosing the right service, tier and storage class, and setting up backups and lifecycle rules correctly, is one of the highest-impact architecture decisions for reliability and cost.

## Managed database families

| Need | AWS | Azure | Google Cloud |
| --- | --- | --- | --- |
| Relational (PostgreSQL/MySQL/SQL Server) | RDS, Aurora | Azure Database for PostgreSQL/MySQL, Azure SQL | Cloud SQL, AlloyDB |
| Globally distributed SQL | Aurora DSQL, Aurora Global Database | Azure SQL Hyperscale geo-replicas | Spanner |
| Key-value / document | DynamoDB, DocumentDB | Cosmos DB | Firestore, Bigtable |
| In-memory cache | ElastiCache, MemoryDB (Valkey/Redis) | Azure Cache for Redis / Azure Managed Redis | Memorystore |
| Search | OpenSearch Service | Azure AI Search | Vertex AI Search, or Elastic Cloud |
| Time series | Timestream | Azure Data Explorer | Bigtable, BigQuery |

(Third-party managed services such as Neon, Supabase, MongoDB Atlas, Elastic Cloud and Redis Cloud run on these clouds too.)

Choose by access pattern and consistency needs (as in the System Design course), then by operational features: high availability options, read replicas, scaling model (provisioned vs serverless), backup and DR features, encryption, private networking, cost.

**Serverless and autoscaling tiers** (Aurora Serverless v2, Azure SQL serverless, DynamoDB on-demand, Neon) suit variable or low traffic; provisioned capacity with commitments is cheaper for steady load.

## High availability settings

- **Multi-AZ** deployment with automatic failover for production databases (a standby in another zone).
- **Read replicas** for read scaling and analytics offload.
- **Cross-region replicas** or global tables for DR and global reads.
- Know the **failover time** (tens of seconds to minutes) and design the application to reconnect and retry.

## Backups and recovery

- **Automated backups with point-in-time recovery (PITR)**: restore to any second within the retention window (for example 7–35 days). Turn it on and set retention to your RPO and compliance needs.
- **Snapshots** for long-term retention, copied to another region and ideally another account (protection from account compromise and ransomware), with **immutability** (AWS Backup Vault Lock, Azure immutable vaults).
- **Test restores** regularly and measure how long they take (that's your real RTO).
- **Deletion protection** on production databases.

## Object storage classes and lifecycle

Object storage prices vary a lot by access frequency:

| Class (S3 names; others similar) | Use | Notes |
| --- | --- | --- |
| Standard | Frequently accessed | Highest storage price, no retrieval fees |
| Intelligent-Tiering | Unknown or changing access | Moves objects automatically for a small monitoring fee |
| Standard-IA / One Zone-IA | Infrequent access | Cheaper storage, retrieval fees, minimum duration |
| Glacier Instant / Flexible / Deep Archive | Archives | Very cheap storage; retrieval minutes to hours |

Azure Blob has Hot, Cool, Cold and Archive tiers; Google Cloud Storage has Standard, Nearline, Coldline and Archive.

**Lifecycle rules** move or delete objects automatically:

```json
{
  "Rules": [{
    "ID": "course-videos",
    "Filter": { "Prefix": "videos/" },
    "Status": "Enabled",
    "Transitions": [
      { "Days": 90,  "StorageClass": "STANDARD_IA" },
      { "Days": 365, "StorageClass": "GLACIER_IR" }
    ],
    "NoncurrentVersionExpiration": { "NoncurrentDays": 30 }
  }]
}
```

Combine with **versioning** (protects against overwrites and deletions) and, for important data, **object lock**.

## Managed or self-managed?

Self-manage (on VMs or Kubernetes) only with a reason: a feature or extension not offered, strict cost constraints at large scale, or on-premises/portability requirements, and only if the team can run backups, upgrades and failover reliably. For most teams, managed is cheaper once people's time is counted.

## Common mistakes

- **Single-AZ production databases** to save money.
- **Backups never restored**, or stored in the same account as the database.
- **Everything in the most expensive storage class forever.**
- **Serverless databases for steady heavy load**, or provisioned peak capacity for spiky load.

## Try it

1. A school platform stores 40 TB of lecture videos: new ones are watched heavily for a month, rarely after a year. Design storage classes and lifecycle.
2. List four settings you'd check on a production PostgreSQL managed instance.

Possible answers: 1. Upload to Standard (served through a CDN), transition to Infrequent Access after about 60–90 days, to an instant-retrieval archive class after a year (or Intelligent-Tiering if patterns vary), versioning with old versions expiring after 30 days; keep original masters in a deep archive if needed. 2. Multi-AZ with automatic failover; automated backups with PITR and suitable retention plus cross-region/cross-account snapshot copies; encryption at rest with a managed key and TLS enforced; private networking only (no public endpoint) and deletion protection (also: parameter tuning, monitoring, maintenance window).

## Summary

- Pick managed data services by access pattern, then HA, scaling model, backup, security and cost.
- Production databases: Multi-AZ, PITR, cross-account/region immutable snapshots, deletion protection, tested restores.
- Use storage classes and lifecycle rules to match cost to access frequency, with versioning and object lock where needed.
- Self-manage databases only for clear reasons and with the skills to do it well.

## Key terms

- **Point-in-time recovery:** Restoring a database to any moment within a retention window.
- **Multi-AZ:** A synchronous standby in another availability zone with automatic failover.
- **Storage class / tier:** Price and access options for object storage.
- **Lifecycle rule:** An automatic transition or expiry policy for objects.
- **Object lock / immutability:** Preventing deletion or modification for a period.
