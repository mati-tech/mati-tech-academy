---
title: Secure authentication and access control
kind: homework
submit: [link, text]
points: 20
minutes: 300
---

## Task

Build (or extend) a small web API with users, roles (user, manager, admin) and a resource owned by users (notes, orders or bookings):

1. Store passwords with Argon2id or scrypt, rate-limit login, return generic errors, and check new passwords against a breached-password list (the Pwned Passwords range API or a local list).
2. Use secure session cookies or correctly validated short-lived JWTs (fixed algorithm, audience, expiry).
3. Add CSRF protection if you use cookies.
4. Enforce object-level authorisation in the data-access layer and prevent mass assignment.
5. Write an access-control test matrix: every endpoint × anonymous, owner, other user, manager, admin.

## What to hand in

A link to the code and tests, and a text answer describing your design decisions.

## How it's graded

| Criterion | Points |
| --- | --- |
| Password storage and login protections | 5 |
| Session or token handling | 4 |
| CSRF protection (if applicable) | 2 |
| Object-level authorisation and mass-assignment prevention | 5 |
| Access-control test matrix | 4 |
