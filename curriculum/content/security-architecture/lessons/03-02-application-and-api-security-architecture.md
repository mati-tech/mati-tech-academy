---
title: Application and API security architecture
module: 3
position: 2
minutes: 35
objectives:
  - Secure application tiers and APIs
  - Design authentication and authorisation flows
  - Build security into delivery pipelines
skills: [security-architecture-design]
sources:
  - title: "OWASP API Security Top 10 (2023)"
    url: https://owasp.org/API-Security/editions/2023/en/0x11-t10/
  - title: "IETF: OAuth 2.0 Security Best Current Practice (RFC 9700)"
    url: https://www.rfc-editor.org/rfc/rfc9700
  - title: "OWASP Application Security Verification Standard (ASVS)"
    url: https://owasp.org/www-project-application-security-verification-standard/
---

## Why this matters

Modern applications are mostly APIs: mobile apps, single-page web apps, partners and internal services all talk to them. The OWASP API Security Top 10 shows that the most common serious flaws aren't exotic: **broken object-level authorisation** (changing an ID in a request to see someone else's data), broken authentication, excessive data exposure, missing rate limits. Many are architectural: where authorisation happens, how tokens flow, what's exposed. Fixing them in the design prevents whole classes of vulnerabilities.

## Architecture of a secure application

- **Edge**: CDN and WAF for DDoS protection and common attack filtering; TLS termination.
- **API gateway**: authentication of tokens, rate limiting and quotas, request size limits, schema validation, routing; a central place for cross-cutting controls.
- **Services**: **authorisation on every request** for every object (the gateway can't know whether order 123 belongs to this user), input validation, output encoding, least-privilege data access.
- **Data tier**: separate credentials per service, parameterised queries, encryption (lesson 3.1).
- **Asynchronous parts**: queues and workers authenticate too; messages are validated as untrusted input.

## Authentication and token flows

- **Browser apps**: OIDC authorisation code flow with PKCE; prefer a **backend-for-frontend** that keeps tokens server-side and gives the browser an HttpOnly, Secure, SameSite cookie, rather than storing tokens in JavaScript-accessible storage.
- **Mobile apps**: authorisation code with PKCE through the system browser; tokens in secure storage.
- **Service to service**: client credentials or workload identity with mTLS; short-lived tokens with narrow **audience** and **scopes**.
- **Partners**: OAuth client credentials or mTLS, per-partner scopes and quotas.
- Follow the OAuth 2.0 security best current practice (RFC 9700): no implicit flow, short-lived access tokens, refresh token rotation, sender-constrained tokens (DPoP or mTLS) for high-value APIs.

## Authorisation design

Decide where decisions live: coarse checks at the gateway (is the token valid, does it have the `orders:read` scope?), fine-grained checks in the service (does this user own this order? is the user an admin of this tenant?). Use a consistent library or policy engine so every endpoint checks the same way, and test authorisation explicitly (automated tests that try to access other users' objects).

## Security in the pipeline

Architecture includes how software is built and shipped:

- Source control with branch protection and reviews.
- CI with dependency scanning (SCA), static analysis (SAST), secrets detection, infrastructure-as-code scanning, container image scanning; dynamic testing (DAST) against staging.
- Signed artefacts and provenance (SLSA levels, Sigstore) so only built-by-CI images run in production.
- Least-privilege pipeline identities (workload identity federation instead of stored cloud keys).
- Verification standards such as **OWASP ASVS** define what "secure enough" means per risk level.

(The Secure Coding and Application Security course covers code-level practices in depth.)

## Common mistakes

- **Authorisation only at the gateway** or only in the UI.
- **Tokens in localStorage** in browsers.
- **One shared API key** for all partners.
- **APIs returning whole objects** and relying on the client to hide fields.
- **No rate limits**, enabling scraping and credential stuffing.

## Try it

A mobile app's API lets users fetch `/api/orders/{id}`. A tester found that changing the ID returns other customers' orders. Describe the architectural fix, not just the patch.

Possible answer: the immediate fix is an ownership check in the orders endpoint. Architecturally: make object-level authorisation a standard part of every service (a shared authorisation library or policy engine invoked on every resource access, with resource ownership or tenant ID checked against the token's subject); prefer non-guessable IDs as defence in depth (not as the control); return only fields the caller may see; add automated authorisation tests for every endpoint in CI (try another user's objects); add monitoring for enumeration patterns and rate limits; review other endpoints for the same flaw.

## Summary

- Secure applications in layers: edge, API gateway (authentication, rate limits, validation), services (object-level authorisation, validation), data tier and asynchronous parts.
- Use modern token flows (authorisation code with PKCE, backend-for-frontend, workload identity, short-lived scoped tokens) following RFC 9700.
- Put fine-grained authorisation in services with consistent mechanisms and tests, and secure the delivery pipeline with scanning, signing and least-privilege identities.

## Key terms

- **BOLA / IDOR:** Broken object-level authorisation / insecure direct object reference.
- **API gateway:** A front door applying cross-cutting API controls.
- **PKCE:** Proof Key for Code Exchange, protecting authorisation code flows.
- **Backend-for-frontend:** A server component holding tokens for a browser app.
- **Scope / audience:** What a token permits / which service it's for.
- **ASVS:** OWASP's application security verification standard.
