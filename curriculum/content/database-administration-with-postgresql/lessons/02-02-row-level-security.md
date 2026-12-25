---
title: Row-level security
module: 2
position: 2
minutes: 35
objectives:
  - Restrict rows per user with policies
  - Build multi-tenant isolation
  - Avoid common RLS pitfalls
skills: [postgresql-administration]
sources:
  - title: "PostgreSQL 16 documentation: Row security policies"
    url: https://www.postgresql.org/docs/16/ddl-rowsecurity.html
  - title: "PostgreSQL 16 documentation: CREATE POLICY"
    url: https://www.postgresql.org/docs/16/sql-createpolicy.html
  - title: "AWS: Multi-tenant data isolation with PostgreSQL row level security"
    url: https://aws.amazon.com/blogs/database/multi-tenant-data-isolation-with-postgresql-row-level-security/
---

## Why this matters

Table privileges decide whether someone can read a table at all; often you need finer control: a salesperson sees only their region's customers, a doctor only their patients, each tenant of a SaaS product only its own data. Doing this in application code alone means one forgotten `WHERE tenant_id = ?` leaks another customer's data. **Row-level security (RLS)** enforces the rule inside the database, for every query, as defence in depth.

## How RLS works

1. `ALTER TABLE ... ENABLE ROW LEVEL SECURITY` turns it on: with no policies, ordinary users see **no rows** (default deny).
2. `CREATE POLICY` adds rules: `USING (...)` filters which existing rows are visible or affected; `WITH CHECK (...)` restricts which rows can be inserted or updated.
3. Policies can be per command (`SELECT`, `INSERT`, `UPDATE`, `DELETE`) and per role.
4. Table owners and roles with `BYPASSRLS` (and superusers) skip policies unless the table uses `FORCE ROW LEVEL SECURITY`.

A common multi-tenant pattern sets the tenant for the connection or transaction in a setting the application controls, and the policy compares rows with it:

```sql
DROP ROLE IF EXISTS saas_app;
CREATE ROLE saas_app LOGIN PASSWORD 'example-only-change-me';
CREATE TABLE invoices (id serial PRIMARY KEY, tenant_id int NOT NULL, customer text, amount numeric);
INSERT INTO invoices (tenant_id, customer, amount) VALUES
  (1, 'Romashka LLC', 12000), (1, 'Vector JSC', 8000), (2, 'Northwind', 15000), (2, 'Contoso', 4300), (3, 'Fabrikam', 990);
GRANT SELECT, INSERT, UPDATE, DELETE ON invoices TO saas_app;
GRANT USAGE ON SEQUENCE invoices_id_seq TO saas_app;

ALTER TABLE invoices ENABLE ROW LEVEL SECURITY;
CREATE POLICY tenant_isolation ON invoices
  USING (tenant_id = current_setting('app.tenant_id', true)::int)
  WITH CHECK (tenant_id = current_setting('app.tenant_id', true)::int);
```

```sql
\set ON_ERROR_STOP 0
SET ROLE saas_app;
SELECT count(*) AS rows_visible_without_tenant FROM invoices;           -- no tenant set: default deny
BEGIN;
SET LOCAL app.tenant_id = '2';                                           -- the application sets this per request
SELECT tenant_id, customer, amount FROM invoices ORDER BY id;
UPDATE invoices SET amount = 0 WHERE customer = 'Romashka LLC' RETURNING id;   -- another tenant's row: not affected
INSERT INTO invoices (tenant_id, customer, amount) VALUES (1, 'Sneaky insert', 1);   -- blocked by WITH CHECK
ROLLBACK;
RESET ROLE;
SELECT tenant_id, customer, amount FROM invoices WHERE customer = 'Romashka LLC';   -- unchanged
```

```text
 rows_visible_without_tenant 
-----------------------------
                           0
(1 row)

 tenant_id | customer  | amount 
-----------+-----------+--------
         2 | Northwind |  15000
         2 | Contoso   |   4300
(2 rows)

 id 
----
(0 rows)

ERROR:  new row violates row-level security policy for table "invoices"
 tenant_id |   customer   | amount 
-----------+--------------+--------
         1 | Romashka LLC |  12000
(1 row)
```

Without a tenant, the application sees nothing; with tenant 2, it sees only tenant 2's invoices; an update aimed at another tenant's row affects zero rows; an insert for another tenant is rejected. The rule holds even if the application forgets a `WHERE` clause.

## Checking how RLS affects plans

Policies are added to queries like extra `WHERE` conditions, so indexes matter: an index on `tenant_id` (or composite indexes starting with it) keeps RLS-filtered queries fast. `EXPLAIN` shows the policy's filter.

## Pitfalls

- **Owners bypass RLS**: run the application as a non-owner role, or use `FORCE ROW LEVEL SECURITY`.
- **`BYPASSRLS` and superuser** skip policies: keep them away from applications.
- **Session-level settings with connection pools**: use `SET LOCAL` inside transactions (or reset on checkout) so one request's tenant doesn't leak into the next on a reused connection.
- **Leaky functions**: functions in policies or user queries can reveal filtered data through errors or side effects; PostgreSQL marks built-in safe functions as `LEAKPROOF`; be careful with custom ones.
- **Performance**: complex policies (subqueries per row) can be slow; keep them simple and indexed.
- **Views**: by default they run with the owner's privileges; use `security_invoker = true` (PostgreSQL 15+) so RLS applies to the querying user.

## Common mistakes

- **Testing as the table owner** and concluding RLS "doesn't work".
- **Forgetting `WITH CHECK`**, allowing inserts into other tenants.
- **Session `SET` with pooled connections.**
- **No index on the tenant column.**
- **Treating RLS as the only control** instead of defence in depth.

## Try it

In a clinic database, doctors should see only appointments for their own patients; receptionists see all appointments but not the `diagnosis` column. How would you implement this?

Possible answer: rows: enable RLS on `appointments` with a policy for the `doctors` group `USING (doctor_id = (SELECT id FROM staff WHERE login = current_user))` and a permissive policy for `receptionists` showing all rows. Columns: grant receptionists `SELECT` on specific columns only (column privileges) or give them a view without `diagnosis`, created with `security_invoker = true`. Test each role with `SET ROLE`.

## Summary

- RLS filters rows per user inside the database with `USING` and `WITH CHECK` policies; with RLS on and no policy, nothing is visible.
- A tenant setting per transaction (`SET LOCAL`) plus a policy enforces multi-tenant isolation even when application code forgets a filter.
- Avoid pitfalls: owners and BYPASSRLS skip policies, pooled sessions leak settings, policies need indexes, views need `security_invoker`.

## Key terms

- **Row-level security (RLS):** Per-row access control in the database.
- **Policy:** A rule defining visible or modifiable rows.
- **USING / WITH CHECK:** Conditions for existing rows / new or updated rows.
- **BYPASSRLS:** A role attribute that skips policies.
- **Multi-tenancy:** Serving several customers from one database.
- **security_invoker:** A view option that applies the caller's privileges.
