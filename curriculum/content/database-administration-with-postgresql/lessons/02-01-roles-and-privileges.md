---
title: Roles and privileges
module: 2
position: 1
minutes: 40
objectives:
  - Create roles and groups
  - Grant least-privilege access
  - Use default privileges and schemas
skills: [postgresql-administration]
sources:
  - title: "PostgreSQL 16 documentation: Database roles"
    url: https://www.postgresql.org/docs/16/user-manag.html
  - title: "PostgreSQL 16 documentation: Privileges"
    url: https://www.postgresql.org/docs/16/ddl-priv.html
  - title: "PostgreSQL 16 documentation: ALTER DEFAULT PRIVILEGES"
    url: https://www.postgresql.org/docs/16/sql-alterdefaultprivileges.html
---

## Why this matters

Many data breaches and accidents involve accounts with far more access than they needed: an application connecting as a superuser that an SQL injection turns into full database control, an analyst who can delete production tables, a former contractor whose login still works. PostgreSQL's role system lets you give each person and application exactly the access it needs, organised so it stays manageable as teams and schemas grow.

## Roles

In PostgreSQL, users and groups are both **roles**. A role with `LOGIN` can connect; roles can be members of other roles and **inherit** their privileges. Key attributes: `SUPERUSER` (bypasses all checks: keep to administrators), `CREATEDB`, `CREATEROLE`, `REPLICATION`, `BYPASSRLS`, `CONNECTION LIMIT`, `VALID UNTIL`.

A common pattern: **group roles** hold privileges (`app_readwrite`, `app_readonly`), **login roles** for each application and person are members of groups, and an **owner role** owns the schema and objects (used only for migrations).

```sql
DROP ROLE IF EXISTS shop_owner, shop_rw, shop_ro, shop_app, anna_analyst;
CREATE ROLE shop_owner NOLOGIN;                         -- owns schema objects; used by migrations
CREATE ROLE shop_rw NOLOGIN;                            -- group: read/write data
CREATE ROLE shop_ro NOLOGIN;                            -- group: read-only
CREATE ROLE shop_app LOGIN PASSWORD 'example-only-change-me' IN ROLE shop_rw CONNECTION LIMIT 50;
CREATE ROLE anna_analyst LOGIN PASSWORD 'example-only-change-me' IN ROLE shop_ro VALID UNTIL '2027-06-30';

REVOKE CREATE ON SCHEMA public FROM PUBLIC;            -- (already the default since PostgreSQL 15)
CREATE SCHEMA shop AUTHORIZATION shop_owner;
GRANT USAGE ON SCHEMA shop TO shop_rw, shop_ro;

SET ROLE shop_owner;
CREATE TABLE shop.customers (id int PRIMARY KEY, name text, email text);
CREATE TABLE shop.orders (id int PRIMARY KEY, customer_id int REFERENCES shop.customers, total numeric);
GRANT SELECT, INSERT, UPDATE, DELETE ON ALL TABLES IN SCHEMA shop TO shop_rw;
GRANT SELECT ON ALL TABLES IN SCHEMA shop TO shop_ro;
-- future tables created by shop_owner get the same grants automatically
ALTER DEFAULT PRIVILEGES IN SCHEMA shop GRANT SELECT, INSERT, UPDATE, DELETE ON TABLES TO shop_rw;
ALTER DEFAULT PRIVILEGES IN SCHEMA shop GRANT SELECT ON TABLES TO shop_ro;
CREATE TABLE shop.payments (id int PRIMARY KEY, order_id int, amount numeric);   -- created after the grants
RESET ROLE;
INSERT INTO shop.customers VALUES (1, 'Olga', 'olga@example.com');
```

Now test what each login can do, by switching role:

```sql
\set ON_ERROR_STOP 0
SET ROLE anna_analyst;
SELECT count(*) AS customers_visible_to_analyst FROM shop.customers;
SELECT count(*) AS payments_visible_to_analyst FROM shop.payments;    -- default privileges covered the new table
DELETE FROM shop.customers;                                             -- should fail
RESET ROLE;
```

```text
 customers_visible_to_analyst 
------------------------------
                            1
(1 row)

 payments_visible_to_analyst 
-----------------------------
                           0
(1 row)

ERROR:  permission denied for table customers
```

```sql
\set ON_ERROR_STOP 0
SET ROLE shop_app;
INSERT INTO shop.orders VALUES (10, 1, 1500.00);
SELECT count(*) AS orders FROM shop.orders;
DROP TABLE shop.orders;                                                 -- the application can't change the schema
RESET ROLE;
```

```text
 orders 
--------
      1
(1 row)

ERROR:  must be owner of table orders
```

(The passwords above are placeholders for the exercise; real credentials come from a secrets manager and are never stored in code or documentation.)

## Inspecting access

```sql
SELECT r.rolname, r.rolcanlogin AS login, r.rolconnlimit AS conn_limit,
       array_agg(g.rolname ORDER BY g.rolname) FILTER (WHERE g.rolname IS NOT NULL) AS member_of
FROM pg_roles r LEFT JOIN pg_auth_members m ON m.member = r.oid LEFT JOIN pg_roles g ON g.oid = m.roleid
WHERE r.rolname LIKE 'shop%' OR r.rolname = 'anna_analyst'
GROUP BY r.rolname, r.rolcanlogin, r.rolconnlimit ORDER BY r.rolname;

SELECT grantee, table_name, string_agg(privilege_type, ', ' ORDER BY privilege_type) AS privileges
FROM information_schema.role_table_grants
WHERE table_schema = 'shop' AND grantee IN ('shop_rw', 'shop_ro')
GROUP BY grantee, table_name ORDER BY grantee, table_name;
```

```text
   rolname    | login | conn_limit | member_of 
--------------+-------+------------+-----------
 anna_analyst | t     |         -1 | {shop_ro}
 shop_app     | t     |         50 | {shop_rw}
 shop_owner   | f     |         -1 | 
 shop_ro      | f     |         -1 | 
 shop_rw      | f     |         -1 | 
(5 rows)

 grantee | table_name |           privileges           
---------+------------+--------------------------------
 shop_ro | customers  | SELECT
 shop_ro | orders     | SELECT
 shop_ro | payments   | SELECT
 shop_rw | customers  | DELETE, INSERT, SELECT, UPDATE
 shop_rw | orders     | DELETE, INSERT, SELECT, UPDATE
 shop_rw | payments   | DELETE, INSERT, SELECT, UPDATE
(6 rows)
```

## Good practice

- No application or person uses a superuser for daily work; superuser access is for administrators, logged and rare.
- Separate owner, read/write and read-only roles; grant to groups, not individuals.
- Use `ALTER DEFAULT PRIVILEGES` so new objects are covered.
- Revoke `CREATE` on `public` (default since PostgreSQL 15) and use dedicated schemas.
- Remove or expire access when people leave (`VALID UNTIL`, regular reviews; tie to the identity provider via LDAP or Kerberos where possible).
- Built-in roles like `pg_read_all_data`, `pg_monitor` and `pg_signal_backend` give common capabilities without superuser.

## Common mistakes

- **Applications connecting as `postgres`.**
- **Granting to individual users** instead of group roles.
- **Forgetting default privileges**, so new tables are inaccessible (or over-granted by hand).
- **Objects owned by personal accounts**, causing trouble when people leave.
- **Passwords in code or repositories.**

## Try it

A new microservice needs to read the `shop.orders` table and insert into a new `shop.order_events` table only. Create its access.

Possible answer: as `shop_owner`, create `shop.order_events`; create a group role `order_events_writer` with `USAGE` on schema `shop`, `SELECT` on `shop.orders` and `INSERT` on `shop.order_events` (plus `USAGE` on its sequence if it has one); create a login role `events_svc` with a password from the secrets manager, a connection limit, and membership in that group. Test with `SET ROLE` that it can't update or delete anything.

## Summary

- Roles are both users and groups; login roles inherit privileges from group roles.
- Grant least privilege through owner, read/write and read-only groups, with default privileges for future objects and dedicated schemas.
- Inspect roles and grants regularly, use built-in roles instead of superuser, and keep credentials out of code.

## Key terms

- **Role:** A PostgreSQL user or group.
- **Group role:** A role used to hold privileges for members.
- **Privilege:** Permission to perform an action on an object.
- **Default privileges:** Grants applied automatically to future objects.
- **Schema:** A namespace for database objects.
- **Superuser:** A role that bypasses permission checks.
