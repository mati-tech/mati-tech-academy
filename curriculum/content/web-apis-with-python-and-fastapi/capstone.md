---
title: "Capstone: a production-ready API"
kind: capstone
submit: [link, text]
points: 100
minutes: 1200
---

## The brief

Design, build, secure, test, document and deploy a complete REST API for a realistic product, the way a professional back-end team would. The result is a portfolio project you can show employers, with a live deployment and a clean repository.

## Choose a product

Pick one (or propose your own of similar size):

- a **marketplace** API: sellers list products, buyers order, sellers see only their own orders;
- a **booking** API: venues publish time slots, customers book and cancel, capacity and overlap rules;
- a **course platform** API: teachers create courses and lessons, students enrol and track progress;
- a **support desk** API: customers open tickets, agents respond, admins manage agents and categories.

## Requirements

1. **Design document:** resources, endpoints with methods and status codes, request and response models, error format, pagination, authentication and authorisation rules (who may do what), written before the code.
2. **Implementation:** FastAPI with Pydantic models (separate input, update and public models), SQLModel or SQLAlchemy with PostgreSQL, Alembic migrations, dependencies, routers and settings from the environment.
3. **At least four resources** with relationships, filtering, sorting (whitelisted) and pagination with a maximum page size.
4. **Security:** hashed passwords, expiring JWT access tokens, at least two roles, object-level authorisation everywhere, CORS from settings, rate limiting on authentication, request-size limits, and a written check against the OWASP API Security Top 10.
5. **One integration:** either calling an external API with timeouts and retries, or receiving a signed webhook (a simulated provider is fine) handled idempotently.
6. **Tests:** at least 30 automated tests including authorisation tests between users and roles, running in CI; coverage of at least 80% of your application code.
7. **Documentation:** a polished `/docs` (descriptions, examples, tags, documented errors), a README (setup, configuration, examples), and a versioning and deprecation policy.
8. **Deployment:** Docker image, deployed to a platform with a managed database, health checks, migrations as a pre-deploy step, HTTPS, and no secrets in the repository.

## What to hand in

1. Links to the repository, the passing CI run and the live API.
2. A report (in the repository) of 5–8 pages: design decisions, data model, security analysis (OWASP table), test strategy and results, deployment architecture, and a reflection on what you would improve.

## How it's graded

| Criterion | Points |
| --- | --- |
| Clear design document followed by the implementation | 10 |
| Correct, well-structured implementation (models, database, migrations, routers) | 20 |
| Security: authentication, roles, object-level authorisation, limits, OWASP review | 20 |
| Integration with timeouts/retries or verified idempotent webhooks | 10 |
| Tests (30+, authorisation-focused, CI, coverage) | 15 |
| Documentation and versioning policy | 10 |
| Deployment and report quality | 15 |
