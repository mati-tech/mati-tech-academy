---
title: Secure a multi-tenant database
kind: homework
submit: [link, text]
points: 15
minutes: 180
---

## Task

1. Create a schema for a multi-tenant application (at least three tables, for example tenants, projects and invoices) with sample data for three tenants.
2. Create an owner role, an application role and a read-only reporting role with least privilege, including default privileges for future tables.
3. Add row-level security so the application role only sees and changes rows for the tenant set in `app.tenant_id`, including a `WITH CHECK` rule.
4. Show tests proving: each tenant sees only its rows, cross-tenant inserts fail, and the reporting role cannot write.

## What to hand in

A link to your SQL scripts, and a text answer with test outputs and a short explanation of your design.

## How it's graded

| Criterion | Points |
| --- | --- |
| Least-privilege roles and grants | 4 |
| Correct RLS policies | 5 |
| Convincing tests | 4 |
| Clear explanation | 2 |
