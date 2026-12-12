---
title: APIs and protocols
module: 4
position: 1
minutes: 30
objectives:
  - Choose between REST, gRPC, GraphQL, WebSockets, server-sent events and webhooks
  - Design APIs with pagination, versioning and idempotency
  - Pick suitable real-time delivery for clients
skills: [distributed-systems-reliability]
sources:
  - title: "Google Cloud API design guide"
    url: https://cloud.google.com/apis/design
  - title: "gRPC documentation: Introduction"
    url: https://grpc.io/docs/what-is-grpc/introduction/
  - title: "MDN: Server-sent events"
    url: https://developer.mozilla.org/en-US/docs/Web/API/Server-sent_events
---

## Why this matters

Every arrow on a system diagram is an API: between the app and the backend, between services, with partners. The protocol and design of those APIs affect latency, how easily clients can change, whether retries are safe, and whether mobile users on slow networks have a good experience.

## The options

| Style | How | Best for |
| --- | --- | --- |
| **REST/JSON over HTTP** | Resources and verbs (`GET /orders/42`) | Public and web/mobile APIs; universal tooling and caching |
| **gRPC** | Protocol Buffers over HTTP/2, generated clients, streaming | Internal service-to-service calls: fast, typed, strict contracts |
| **GraphQL** | Client asks for exactly the fields it needs from one endpoint | Many client types with different data needs; aggregating several services |
| **WebSockets** | Full-duplex connection | Chat, multiplayer, live collaboration |
| **Server-sent events (SSE)** | Server pushes over a long-lived HTTP response | Live feeds, notifications, streaming LLM output; one-way |
| **Long polling** | Client waits for an answer, then asks again | Fallback where others aren't possible |
| **Webhooks** | Your server calls a partner's URL when events happen | Notifying external systems (payments, integrations) |

Common combination: REST (or GraphQL) for clients, gRPC or events between services, WebSockets/SSE for live updates, webhooks for partners.

## Designing good APIs

**Pagination.** Never return unbounded lists. **Cursor-based** pagination is stable and fast for large or changing data:

```text
GET /v1/posts?limit=20                          → { "items": [...], "next_cursor": "eyJpZCI6OTgxMn0" }
GET /v1/posts?limit=20&cursor=eyJpZCI6OTgxMn0
```

(The cursor encodes "after post 9812"; the query uses `WHERE id < 9812 ORDER BY id DESC LIMIT 20`, using an index.) Offset pagination (`?page=500`) gets slow and skips or repeats items when data changes.

**Versioning.** Add fields freely (clients ignore unknown fields); for breaking changes use a new version (`/v2/`, a header, or a new gRPC package) and keep the old one for an announced period. Mobile apps stay installed for years, so old versions live long.

**Idempotency.** Network errors make clients retry. `GET`, `PUT` and `DELETE` should be idempotent by design; for `POST` that creates things or moves money, accept an **idempotency key**:

```text
POST /v1/payments
Idempotency-Key: 6c1f2a7e-4b7d-4a0f-9f2e-1d3c5b7a9e01
{ "amount": 1200, "currency": "AFN", "to": "acct_93" }
```

The server stores the key with the result; a repeated request with the same key returns the stored result instead of charging twice.

**Errors and limits.** Consistent error format (RFC 9457 problem details), correct status codes (400 vs 404 vs 409 vs 429 vs 503), `Retry-After` on 429/503, and documented rate limits.

**Performance.** Avoid chatty APIs (30 calls to render one screen); provide endpoints shaped for the screen, or a BFF (backend for frontend) per client type. Compress responses and support caching (`ETag`, `Cache-Control`) where safe.

## Real-time to many clients

Keeping millions of WebSocket or SSE connections open needs dedicated **connection servers** (stateful), a way to find which server holds a user's connection (a registry in Redis), and pub/sub between backend and connection servers. Mobile apps that are closed receive **push notifications** (APNs, FCM) instead. Lesson 6.2 designs this.

## Common mistakes

- **Unbounded list endpoints.**
- **Breaking changes without a new version.**
- **Non-idempotent payment or order creation**, causing duplicates on retry.
- **WebSockets for everything**, when simple HTTP plus SSE or push would do.

## Try it

1. Choose protocols for: (a) a mobile app reading a product catalogue; (b) the checkout service calling the pricing service 2,000 times per second; (c) telling a merchant's system that a payment succeeded; (d) a live football score page.
2. A client sends `POST /orders` and the connection drops before the response. What should the client and server do?

Possible answers: 1. (a) REST/JSON with caching (or GraphQL if screens need varied data); (b) gRPC; (c) a webhook with signatures and retries; (d) SSE (or WebSockets), with a CDN-cached snapshot for initial load. 2. The client retries with the same idempotency key; the server sees the key and returns the original result if the order was created, or processes it once if not.

## Summary

- REST for public and client APIs, gRPC between services, GraphQL for varied client needs, WebSockets/SSE for live updates, webhooks for partners.
- Paginate with cursors, version breaking changes, make writes idempotent with keys, use consistent errors and limits.
- Real-time at scale needs connection servers, routing and push notifications.

## Key terms

- **gRPC:** An RPC framework using Protocol Buffers and HTTP/2.
- **GraphQL:** A query language letting clients choose fields.
- **Server-sent events:** One-way server push over HTTP.
- **Webhook:** An HTTP callback to notify another system.
- **Cursor pagination:** Paging with a pointer to the last item seen.
- **Idempotency key:** A client-chosen ID making a request safe to retry.
- **BFF:** Backend for frontend, an API tailored to one client type.
