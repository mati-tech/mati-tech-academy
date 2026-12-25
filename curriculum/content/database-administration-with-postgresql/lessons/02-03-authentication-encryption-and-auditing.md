---
title: Authentication, encryption and auditing
module: 2
position: 3
minutes: 35
objectives:
  - Configure SCRAM and TLS
  - Audit activity with logging and pgAudit
  - Protect sensitive data
skills: [postgresql-administration]
sources:
  - title: "PostgreSQL 16 documentation: Secure TCP/IP connections with SSL"
    url: https://www.postgresql.org/docs/16/ssl-tcp.html
  - title: "pgAudit documentation"
    url: https://github.com/pgaudit/pgaudit
  - title: "PostgreSQL 16 documentation: pgcrypto"
    url: https://www.postgresql.org/docs/16/pgcrypto.html
---

## Why this matters

Databases hold the data attackers want most: credentials, personal data, payment and health records. Regulations (GDPR, Russia's 152-FZ, PCI DSS, HIPAA) require controlling and recording who accesses it. A secure PostgreSQL deployment authenticates strongly, encrypts connections, limits network exposure, protects especially sensitive fields, and keeps an audit trail that answers "who did what, and when?" after an incident.

## Authentication

- **SCRAM-SHA-256** for passwords (`password_encryption = scram-sha-256`, the default since PostgreSQL 14; `md5` is deprecated).
- **Certificates** (`cert` method) for services, **GSSAPI/Kerberos** or **LDAP** to integrate with corporate directories, **peer** for local administration.
- **Managed services** often add IAM-based authentication with short-lived tokens.
- Store application credentials in a secrets manager; rotate them; prefer short-lived credentials (for example HashiCorp Vault's database engine).

```sql
SHOW password_encryption;
DROP ROLE IF EXISTS demo_login;
CREATE ROLE demo_login LOGIN PASSWORD 'example-only-change-me';
SELECT rolname, left(rolpassword, 14) AS stored_hash_prefix FROM pg_authid WHERE rolname = 'demo_login';
DROP ROLE demo_login;
```

```text
 password_encryption 
---------------------
 scram-sha-256
(1 row)

NOTICE:  role "demo_login" does not exist, skipping
  rolname   | stored_hash_prefix 
------------+--------------------
 demo_login | SCRAM-SHA-256$
(1 row)
```

The stored value is a salted SCRAM verifier, not the password; even someone who reads `pg_authid` can't log in with it directly.

## Encryption

- **In transit**: enable TLS (`ssl = on` with a certificate), require it with `hostssl` lines in `pg_hba.conf`, and make clients verify the server (`sslmode=verify-full`).
- **At rest**: disk or volume encryption (LUKS, cloud provider encryption) protects against stolen disks and snapshots; PostgreSQL itself has no built-in transparent data encryption in the community edition (some distributions and forks add it).
- **Column-level**: encrypt particularly sensitive fields in the application (keys outside the database, envelope encryption) or with `pgcrypto`; hash values you only need to compare.
- **Backups**: encrypt them too; a backup is a full copy of the data.

## Auditing

- **Connection and statement logging**: `log_connections`, `log_disconnections`, `log_statement = 'ddl'` (all schema changes), `log_min_duration_statement` for slow queries, `log_line_prefix` with time, user, database, application and client address.
- **pgAudit** extension: structured audit logging by class (READ, WRITE, DDL, ROLE, FUNCTION) and per object, designed for compliance.
- Ship logs to a central, append-only system (SIEM) out of the database administrators' control.
- Review: failed logins, privilege changes, access to sensitive tables, unusual volumes.

```sql
SELECT name, setting
FROM pg_settings
WHERE name IN ('log_connections', 'log_disconnections', 'log_statement', 'log_line_prefix', 'log_min_duration_statement', 'ssl')
ORDER BY name;
```

```text
            name            | setting  
----------------------------+----------
 log_connections            | off
 log_disconnections         | off
 log_line_prefix            | %m [%p] 
 log_min_duration_statement | -1
 log_statement              | none
 ssl                        | off
(6 rows)
```

This lab server has quiet defaults; a production server would log connections, DDL and slow statements, with TLS enabled.

## Masking and minimising data

Give analysts and test environments only what they need: views that hide or mask columns, anonymised copies for development (never production dumps on laptops), and retention policies that delete data no longer needed (a 152-FZ and GDPR requirement as well as a security benefit).

## Common mistakes

- **`trust` or `md5` authentication.**
- **TLS enabled but not required**, or clients not verifying certificates.
- **Production data copied to development** unmasked.
- **Logs stored only on the database server**, where an attacker with access can erase them.
- **Logging full statements with sensitive values** into widely readable logs.

## Try it

An auditor asks you to prove who changed the `salary` column of an employee last month. What should already be in place, and what would you show?

Possible answer: pgAudit (or triggers writing to an append-only audit table) recording WRITE statements on the `employees` table with user, time, client address and statement; logs shipped to a central system with retention of at least the audit period; named login roles (not a shared account) so entries identify a person. You'd show the audit entries for that table and time window, correlated with the role's membership and the change-management ticket, if one exists.

## Summary

- Authenticate with SCRAM, certificates or directory integration; keep credentials in secrets managers and rotate them.
- Encrypt in transit (required TLS with verification), at rest (disk encryption), for sensitive columns and for backups.
- Audit with logging and pgAudit, ship logs centrally, and minimise and mask data for non-production use.

## Key terms

- **SCRAM-SHA-256:** Salted challenge–response password authentication.
- **TLS:** Transport Layer Security for encrypted connections.
- **sslmode=verify-full:** Client verifies the server certificate and host name.
- **pgAudit:** PostgreSQL extension for audit logging.
- **Data masking:** Hiding or altering sensitive values for non-privileged use.
- **SIEM:** Security information and event management system.
