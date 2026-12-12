---
title: Managed databases
module: 3
position: 2
minutes: 25
objectives:
  - Compare running a database on a VM with a managed database service
  - Choose between relational and NoSQL services
  - Configure high availability, backups and read replicas
  - Connect an application to a managed database securely
skills: [cloud-compute-storage]
sources:
  - title: "Amazon RDS User Guide"
    url: https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/Welcome.html
  - title: "Amazon RDS: Multi-AZ deployments"
    url: https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/Concepts.MultiAZ.html
  - title: "Amazon DynamoDB Developer Guide"
    url: https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/Introduction.html
---

## Why this matters

The database holds the most valuable thing a business has: its data. Running one yourself means patching, backups, replication, failover and monitoring, done correctly, forever. Managed database services do most of that for you, which is why they're among the most popular cloud services. You still make important choices.

## Self-managed or managed

| | PostgreSQL on your VM | Managed service (Amazon RDS/Aurora, Azure Database for PostgreSQL, Cloud SQL, Neon…) |
| --- | --- | --- |
| Install, patch | You | Provider (in a maintenance window) |
| Backups and point-in-time restore | You build it | Built in: automatic backups, restore to any second within a retention period |
| High availability | You set up replication and failover | An option (for example Multi-AZ): a standby in another AZ and automatic failover |
| Control | Full: any extension, any setting | Some settings and extensions restricted |
| Cost | Cheaper per hour, more of your time | Higher price per hour, much less work |

For most teams, a managed service is the right default.

## Relational or NoSQL

- **Relational** (PostgreSQL, MySQL, SQL Server, Oracle): tables, SQL, joins, transactions. The right choice for most business data.
- **Key-value / document** (DynamoDB, Azure Cosmos DB, Firestore, MongoDB Atlas): flexible records accessed by key, scaling to huge throughput with predictable latency. You must design for your access patterns in advance; ad-hoc queries and joins are limited.
- **Caches** (Redis/Valkey services such as ElastiCache): very fast in-memory storage for sessions and hot data, not the system of record.
- Others: time-series, graph, search (OpenSearch), data warehouses (Redshift, BigQuery).

Start relational unless you have a clear reason not to.

## Availability and scaling options

- **Multi-AZ / high availability:** a synchronous standby in another AZ; if the primary fails, the service fails over automatically (usually within a minute or two). The connection's DNS name stays the same.
- **Read replicas:** asynchronous copies that serve read-only queries, spreading load; slightly behind the primary.
- **Vertical scaling:** change the instance size (brief downtime or failover).
- **Storage autoscaling:** grow disk automatically.
- **Serverless options** (Aurora Serverless, Neon and others) scale compute with demand, some to zero.

## Connecting securely

- Put the database in **private subnets**, with no public access.
- Allow connections only from the application's **security group** on the database port (lesson 4.1).
- Require **TLS** for connections.
- Keep credentials in a **secrets manager** (AWS Secrets Manager, Azure Key Vault) or use IAM database authentication where supported, never in code.
- Use a separate database user for the app with only the privileges it needs, not the master user.

An app connection string typically looks like `postgresql://app_user:PASSWORD@mydb.abc123.eu-central-1.rds.amazonaws.com:5432/shop?sslmode=require`, with the password loaded from the secret at run time.

## Common mistakes

- **A public database** with a weak password.
- **Using the master user** in the application.
- **No Multi-AZ** for production, or Multi-AZ mistaken for backup (a standby replicates mistakes too).
- **Choosing NoSQL "for scale"** for a small relational problem and fighting it ever after.

## Try it

A small company has an invoicing app with 50 users, used in office hours, and its data must never be lost. Choose a database service and list five settings.

Possible answer: a managed PostgreSQL service in the company's region. Settings: Multi-AZ for availability (or accept some downtime risk to save cost, if the business agrees); automatic backups with point-in-time restore for at least 7–35 days, plus periodic exported copies; private subnets and access only from the app's security group; TLS required; an application user with limited privileges and its password in a secrets manager; deletion protection enabled.

## Summary

- Managed databases handle patching, backups, high availability and monitoring; you choose and configure.
- Relational by default; NoSQL for specific access patterns and scale; caches for speed.
- Multi-AZ for availability, read replicas for read scaling, backups for recovery.
- Private subnets, security-group rules, TLS, least-privilege users and secrets managers.

## Key terms

- **Managed database:** A database service operated by the provider.
- **Multi-AZ:** A primary and a standby in different AZs with automatic failover.
- **Read replica:** An asynchronous copy used for read-only queries.
- **Point-in-time restore:** Restoring a database to any moment within the backup period.
- **Secrets manager:** A service that stores and rotates credentials.
