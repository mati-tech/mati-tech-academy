---
title: "Capstone: secure the identity of a small company"
kind: capstone
submit: [link, text]
points: 100
minutes: 1800
---

## The brief

Design and build the identity platform for a fictional 100-person company with an office, remote staff, a few SaaS apps, an internal web app and a small cloud environment. Use Keycloak (or a free tier of Entra ID, Okta or Auth0), a cloud free tier and your own code. Document it as you would for the company's management and auditors.

## Requirements

**Authentication and SSO (25 points)**

- An identity provider with realms or tenants, users and groups, and a password policy following current NIST guidance.
- MFA for all users, with phishing-resistant MFA (passkeys or security keys) for admins.
- At least two applications integrated: one with OIDC (your own app, code flow with PKCE, token validation) and one with SAML or a second OIDC app.

**Authorisation (20 points)**

- A role model and at least two attribute-based rules enforced on the server in your app.
- Separation-of-duties rules and a just-in-time or approval-based elevation process for admin access.

**Lifecycle and machines (20 points)**

- Automated joiner–mover–leaver from a simulated HR source (CSV or small database) to the IdP and at least one app (SCIM or API), including session revocation for leavers.
- A workload that gets cloud or API access without a stored long-lived secret (OIDC federation or a managed identity), and a secrets manager for any unavoidable secret.

**Monitoring and policy (20 points)**

- Conditional access or equivalent policies (block legacy auth, risk or location rules), tested in report-only first if the platform supports it.
- Detections for at least three identity attacks with a response playbook.
- A quarterly access review with an exported report.

**Report (15 points)**

- Architecture diagram, decisions and trade-offs, an assessment against the CISA zero-trust identity pillar, remaining risks and a 6-month roadmap.

## What to hand in

A link to the repository (configs, code, scripts; no real secrets) and a text report with diagrams, screenshots and test evidence.

## How it's graded

| Criterion | Points |
| --- | --- |
| Authentication and SSO | 25 |
| Authorisation | 20 |
| Lifecycle and machine identities | 20 |
| Monitoring and policy | 20 |
| Report | 15 |
