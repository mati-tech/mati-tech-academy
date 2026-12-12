---
title: Lock down data stores
kind: homework
submit: [link, text]
points: 20
minutes: 150
---

## Task

1. Create a bucket and deliberately make one object public; detect it with your posture tool and Access Analyzer (or equivalents); then enforce account-level block public access and confirm the object is no longer reachable.
2. Write a bucket policy that denies non-TLS requests, allows access only from your organisation (or a VPC endpoint) and denies uploads without encryption; test allowed and denied requests.
3. Share a file temporarily with a pre-signed URL that expires in 10 minutes; show it working and then expiring.
4. Create a managed database with no public endpoint, TLS enforced, a customer-managed key and an application user with least privilege (not the admin user); connect from a private resource.
5. Upload test files containing fake personal data (for example generated ID numbers) and run a data discovery tool (Macie, Purview or Sensitive Data Protection) to find them.
6. Set up an alert for snapshot sharing outside your account.

## What to hand in

A link to your configuration and a text answer with evidence for each step (commands, outputs, screenshots), using fake data only.

## How it's graded

| Criterion | Points |
| --- | --- |
| Public exposure detected and blocked | 4 |
| Correct, tested bucket policy | 4 |
| Pre-signed URL behaviour | 2 |
| Secure private database with least-privilege user | 5 |
| Sensitive data discovery | 3 |
| Snapshot sharing alert | 2 |
