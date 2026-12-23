---
title: Constraints and data integrity
module: 1
position: 3
minutes: 30
objectives:
  - Use keys, foreign keys, unique and check constraints
  - Choose data types carefully
  - Enforce rules in the database
skills: [database-schema-design]
sources:
  - title: "PostgreSQL: constraints"
    url: https://www.postgresql.org/docs/current/ddl-constraints.html
  - title: "PostgreSQL wiki: Don't do this"
    url: https://wiki.postgresql.org/wiki/Don%27t_Do_This
---

## Why this matters

Applications have bugs, scripts get run against production, and several services write to the same tables. If rules live only in application code, sooner or later bad data gets in: orders without customers, negative quantities, two accounts with the same email. Constraints make the database **refuse** invalid data, whatever writes it.

## The constraint toolbox

| Constraint | Guarantees |
|---|---|
| `PRIMARY KEY` | Each row is uniquely identified; implies `NOT NULL` and a unique index |
| `NOT NULL` | A value is always present |
| `UNIQUE` | No duplicates (one email per account) |
| `FOREIGN KEY` | References point to existing rows; with `ON DELETE` rules |
| `CHECK` | A condition on the row (`qty > 0`, `ends_at > starts_at`) |
| `EXCLUDE` | No two rows overlap by some operator (no double-booked rooms) |

```sql
CREATE EXTENSION IF NOT EXISTS btree_gist;
CREATE TABLE accounts (
    id         bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    email      text NOT NULL,
    balance    numeric(12, 2) NOT NULL DEFAULT 0 CHECK (balance >= 0),
    status     text NOT NULL DEFAULT 'active' CHECK (status IN ('active', 'blocked', 'closed'))
);
CREATE UNIQUE INDEX accounts_email_ci ON accounts (lower(email));      -- unique, ignoring case
CREATE TABLE bookings (
    room_id  int NOT NULL,
    guest_id bigint NOT NULL REFERENCES accounts (id) ON DELETE RESTRICT,
    during   tstzrange NOT NULL,
    EXCLUDE USING gist (room_id WITH =, during WITH &&)                 -- no overlapping bookings per room
);
INSERT INTO accounts (email, balance) VALUES ('Anna@Example.com', 1000);
INSERT INTO bookings VALUES (7, 1, '[2026-12-24 14:00, 2026-12-26 12:00)');

\set ON_ERROR_STOP 0
INSERT INTO accounts (email) VALUES ('anna@example.com');
UPDATE accounts SET balance = -50 WHERE id = 1;
INSERT INTO bookings VALUES (7, 1, '[2026-12-25 14:00, 2026-12-27 12:00)');
INSERT INTO bookings VALUES (8, 99, '[2026-12-25 14:00, 2026-12-27 12:00)');
DELETE FROM accounts WHERE id = 1;
\set ON_ERROR_STOP 1
SELECT count(*) AS accounts, (SELECT count(*) FROM bookings) AS bookings FROM accounts;
```

```text
ERROR:  duplicate key value violates unique constraint "accounts_email_ci"
DETAIL:  Key (lower(email))=(anna@example.com) already exists.
ERROR:  new row for relation "accounts" violates check constraint "accounts_balance_check"
DETAIL:  Failing row contains (1, Anna@Example.com, -50.00, active).
ERROR:  conflicting key value violates exclusion constraint "bookings_room_id_during_excl"
DETAIL:  Key (room_id, during)=(7, ["2026-12-25 14:00:00+03","2026-12-27 12:00:00+03")) conflicts with existing key (room_id, during)=(7, ["2026-12-24 14:00:00+03","2026-12-26 12:00:00+03")).
ERROR:  insert or update on table "bookings" violates foreign key constraint "bookings_guest_id_fkey"
DETAIL:  Key (guest_id)=(99) is not present in table "accounts".
ERROR:  update or delete on table "accounts" violates foreign key constraint "bookings_guest_id_fkey" on table "bookings"
DETAIL:  Key (id)=(1) is still referenced from table "bookings".
 accounts | bookings 
----------+----------
        1 |        1
(1 row)
```

Each bad write was rejected with a clear error, and the data stayed consistent: still one account and one booking.

## Choosing data types

- **Money**: `numeric(p, s)`, never `float` (binary floating point can't represent 0.10 exactly).
- **Time**: `timestamptz` (stored in UTC, converted for display), not `timestamp` without time zone, for moments in time; `date` for calendar dates.
- **Text**: `text` with a `CHECK (length(...) <= n)` if you need a limit; `varchar(n)` is fine too.
- **Identifiers**: `bigint` identity for internal keys (a 32-bit `int` runs out at about 2.1 billion); `uuid` when IDs are created outside the database or shouldn't be guessable.
- **Enumerations**: a `CHECK` constraint or a lookup table with a foreign key (easier to change than `ENUM` types).
- **Booleans**: `boolean`, not 'Y'/'N' strings.

Right-sized types also make rows and indexes smaller, so more fit in memory.

## Foreign keys and indexes

PostgreSQL indexes primary keys and unique constraints automatically, but **not** the referencing column of a foreign key. Without an index on `bookings.guest_id`, deleting or updating an account scans the whole bookings table to check references. Index foreign key columns you join or delete by.

## Common mistakes

- **Rules only in application code.**
- **`float` for money**, `timestamp` without time zone for events.
- **Missing indexes on foreign key columns.**
- **Case-sensitive unique emails**, allowing `Anna@` and `anna@`.
- **`ON DELETE CASCADE` everywhere**, deleting far more than intended.

## Try it

Add constraints to a `discounts(code, percent, valid_from, valid_to)` table so that codes are unique case-insensitively, the percent is between 1 and 90, and the validity period is valid.

Possible answer: `percent int NOT NULL CHECK (percent BETWEEN 1 AND 90)`, `CHECK (valid_to > valid_from)`, both dates `NOT NULL`, and `CREATE UNIQUE INDEX ON discounts (lower(code))`.

## Summary

- Constraints (primary key, not null, unique, foreign key, check, exclude) make the database reject invalid data from any source.
- Choose types carefully: numeric for money, timestamptz for moments, bigint or uuid for keys.
- Index foreign key columns and choose ON DELETE rules deliberately.

## Key terms

- **Constraint:** A rule the database enforces on data.
- **Foreign key:** A column that must reference an existing row.
- **CHECK constraint:** A condition each row must satisfy.
- **Exclusion constraint:** Prevents rows that conflict by an operator, such as overlapping ranges.
- **timestamptz:** PostgreSQL's time-zone-aware timestamp.
