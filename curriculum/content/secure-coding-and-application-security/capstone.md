---
title: "Capstone: secure an application end to end"
kind: capstone
submit: [link, text]
points: 100
minutes: 1800
---

## The brief

Take a web application or API with real features (your own project, an open-source project you contribute to, or a provided sample app) and make it secure to OWASP ASVS Level 2 for its most important areas. Document everything as you would for a security review board.

## Requirements

**Threat model (15 points)**

- DFD with trust boundaries, STRIDE analysis, prioritised threats and mitigations linked to backlog items.

**Secure implementation (40 points)**

- Input validation and parameterised data access; XSS prevention with CSP.
- Strong authentication (modern password hashing, rate limiting, MFA for privileged users) and secure sessions or tokens, with CSRF protection where needed.
- Object-level access control enforced centrally, with a tested access matrix.
- Secrets in a secret store; sensitive data encrypted or minimised; scrubbed structured security logging.
- Protection against SSRF, path traversal and unsafe uploads where the app has such features; no unsafe deserialisation; hardened configuration and headers.

**Testing and pipeline (25 points)**

- SAST, SCA, secret scanning and DAST in CI with baselines; security regression tests; pinned dependencies and actions; signed images if containerised.

**Verification report (20 points)**

- An ASVS Level 2 checklist for the chosen areas with evidence (code links, test names, screenshots); remaining risks with owners and accepted-risk justifications; a vulnerability disclosure policy (security.txt).

## What to hand in

A link to the repository and a text or PDF report with the threat model and verification checklist.

## How it's graded

| Criterion | Points |
| --- | --- |
| Threat model | 15 |
| Secure implementation | 40 |
| Testing and pipeline | 25 |
| Verification report | 20 |
