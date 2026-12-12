---
title: Integration and API patterns
module: 2
position: 3
minutes: 30
objectives:
  - Expose and protect APIs with API gateways and management platforms
  - Connect systems with messaging, file transfer and change data capture
  - Integrate SaaS and legacy systems safely
skills: [cloud-solution-architecture]
sources:
  - title: "Enterprise Integration Patterns (Hohpe and Woolf)"
    url: https://www.enterpriseintegrationpatterns.com/
  - title: "Azure API Management overview"
    url: https://learn.microsoft.com/en-us/azure/api-management/api-management-key-concepts
  - title: "AWS: Amazon API Gateway concepts"
    url: https://docs.aws.amazon.com/apigateway/latest/developerguide/api-gateway-basic-concept.html
---

## Why this matters

Real solutions are rarely one application. A clinic system must talk to a government health registry, an SMS gateway, a payment provider and a 15-year-old lab system that exports CSV files every night. Integration is where many projects spend most of their time and suffer most of their failures, so architects need a toolbox of reliable patterns.

## API gateways and API management

An **API gateway** sits in front of your APIs and handles cross-cutting concerns:

- Authentication (JWT/OIDC validation, API keys), authorisation scopes.
- Rate limiting, quotas and usage plans per client.
- Request validation, transformation and caching.
- Routing to backends (functions, containers, legacy services), canary releases.
- Logging, metrics and tracing.

**API management** platforms (Azure API Management, Apigee, Kong, AWS API Gateway with usage plans) add a **developer portal**, subscription keys, versioning and analytics for partners consuming your APIs.

## Integration styles

| Style | When | Watch out for |
| --- | --- | --- |
| **Synchronous API calls** | Need an immediate answer | Coupling to availability and latency of the other side; timeouts and retries |
| **Messaging (queues, topics)** | Work can happen later; decouple systems | At-least-once delivery, ordering, idempotency |
| **Event streaming** | Many consumers of a stream of facts; replay | Schema evolution, retention |
| **File transfer (batch)** | Legacy or partner systems, large periodic data | Partial files, duplicates, validation, scheduling |
| **Change data capture (CDC)** | Keep another system in sync with a database without changing the app | Schema changes, ordering |
| **Webhooks** | Notify partners of events | Signatures, retries, idempotent receivers |

## Patterns from enterprise integration

- **Message translator / anti-corruption layer:** convert between your model and an external or legacy model in one place, so their quirks don't spread into your code.
- **Content-based router:** send messages to different destinations depending on content.
- **Aggregator / splitter:** combine or split messages (a daily file into individual records).
- **Claim check:** store a large payload in object storage and pass only a reference through the queue.
- **Retry with dead-letter channel** and **idempotent receiver** (as always).

## Integrating SaaS and legacy systems

- **SaaS** (CRM, payment providers, email, SMS): use official APIs and SDKs, store their credentials in a secrets manager, handle their rate limits, verify webhook signatures, and plan for their outages (queue outgoing requests, have a fallback provider for critical ones such as SMS).
- **Legacy systems** that can't change: wrap them with an API (a small adapter service), use CDC from their database (Debezium, AWS DMS) to publish events, or exchange files through managed transfer services (AWS Transfer Family for SFTP, Azure Data Factory, Google Cloud Storage Transfer). Gradually replace them with the strangler fig pattern.
- **Hybrid connectivity** (VPN or dedicated links, lesson 4.1) for systems that stay on-premises.

## Low-code integration

Workflow and integration services (Azure Logic Apps, Power Automate, AWS AppFlow, Google Application Integration, n8n, Zapier) connect common SaaS systems quickly. Good for simple, low-volume business processes; for critical, high-volume or complex logic, prefer code with tests and version control.

## Common mistakes

- **Point-to-point spaghetti:** every system calling every other system directly.
- **External models leaking everywhere** instead of an anti-corruption layer.
- **No plan for a partner's outage or rate limit.**
- **Large files pushed through queues** instead of claim checks.

## Try it

1. A hospital's lab system exports results as CSV every night to an SFTP server. The new patient app must show results the next morning. Design the integration.
2. Why put an API gateway in front of partner-facing APIs?

Possible answers: 1. Managed SFTP endpoint (for example AWS Transfer Family) writing to object storage → storage event triggers a validation function (schema, row counts, duplicates) → split into records published to a queue → workers translate to the app's model (anti-corruption layer) and write to the database idempotently → alerts on validation failures or missing files by 03:00. 2. Central authentication, per-partner keys, quotas and rate limits, request validation, versioning, usage analytics and a developer portal, without implementing them in every backend.

## Summary

- API gateways and management platforms handle authentication, limits, routing, versioning and partner onboarding.
- Choose integration styles by need: synchronous, messaging, streams, files, CDC, webhooks.
- Use proven patterns: translator/anti-corruption layer, routers, splitters, claim check, idempotent receivers.
- Integrate SaaS and legacy systems with care for outages, limits, security and gradual replacement.

## Key terms

- **API gateway:** A managed entry point handling cross-cutting API concerns.
- **API management:** Gateway plus developer portal, subscriptions and analytics.
- **Anti-corruption layer:** A translation layer protecting your model from external models.
- **Claim check:** Passing a reference to a stored payload instead of the payload.
- **Change data capture:** Streaming database changes to other systems.
