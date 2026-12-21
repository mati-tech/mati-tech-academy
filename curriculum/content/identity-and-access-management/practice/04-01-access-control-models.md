---
title: Role and attribute model for a clinic
kind: homework
submit: text
points: 15
minutes: 120
---

## Task

Design authorisation for a private clinic's system with doctors, nurses, receptionists, billing staff and IT admins:

1. Define the roles and a permission matrix (roles × actions such as view schedule, view medical record, edit prescription, view invoices, manage users).
2. Add at least three attribute or relationship rules (for example, doctors see records only for their own patients).
3. Define at least two separation-of-duties rules.
4. Describe a break-glass rule for emergencies, including how it's logged and reviewed.
5. Write the rules as pseudo-code or in a policy language (Rego, Cedar or plain Python).

## What to hand in

A text answer with the matrix, rules and policy code.

## How it's graded

| Criterion | Points |
| --- | --- |
| Sensible roles and matrix | 4 |
| Correct attribute or relationship rules | 4 |
| Separation of duties | 3 |
| Break-glass design and policy code | 4 |
