---
title: The building blocks
module: 1
position: 3
minutes: 30
objectives:
  - Describe the common components of web-scale systems and their roles
  - Follow a request from the user's device to the database and back
  - Sketch a first architecture for a product
skills: [system-design-fundamentals]
sources:
  - title: "The System Design Primer: Index of system design topics"
    url: https://github.com/donnemartin/system-design-primer#index-of-system-design-topics
  - title: "AWS Architecture Center"
    url: https://aws.amazon.com/architecture/
  - title: "Cloudflare Learning Center"
    url: https://www.cloudflare.com/learning/
---

## Why this matters

Almost every large system is built from the same dozen components arranged differently. Knowing what each one does, what it costs and when to add it lets you sketch a credible design for nearly any product in minutes, and lets you talk with other engineers in a shared language.

## The components

| Component | Role | Examples |
| --- | --- | --- |
| **DNS** | Turns names into addresses; can route by location or health | Route 53, Cloudflare DNS |
| **CDN** | Caches static files and some responses close to users | Cloudflare, CloudFront, Fastly |
| **Load balancer** | Spreads requests across servers, removes unhealthy ones, terminates TLS | NGINX, HAProxy, Envoy, cloud LBs |
| **API gateway** | Single entry for APIs: routing, auth, rate limiting | Kong, AWS API Gateway, Envoy Gateway |
| **Application servers** | Business logic; ideally stateless | Your FastAPI, Spring, Node.js services |
| **Cache** | Keeps hot data in memory for fast reads | Redis, Memcached |
| **Relational database** | Structured data with transactions | PostgreSQL, MySQL |
| **NoSQL stores** | Huge scale or flexible models | Cassandra, DynamoDB, MongoDB |
| **Search engine** | Full-text and faceted search | Elasticsearch/OpenSearch, Meilisearch |
| **Object storage** | Files: images, video, backups | S3, Google Cloud Storage, MinIO |
| **Message queue / stream** | Asynchronous work and events | RabbitMQ, SQS, Kafka |
| **Workers** | Process background jobs from queues | Celery, Sidekiq, plain consumers |
| **Observability** | Metrics, logs, traces, alerts | Prometheus, Grafana, OpenTelemetry |

## Following a request

A user opens their photo feed in a mobile app:

```text
phone ─DNS─► CDN ──(images, cached)───────────────────────────────────────────► phone
          └─► load balancer ─► API gateway (auth, rate limit) ─► feed service
                                                                    │ 1. cache: feed for user 42? ─► Redis (hit: ~1 ms)
                                                                    │ 2. miss: query ───────────► PostgreSQL replica
                                                                    │ 3. return post IDs + image URLs (CDN links)
          ◄──────────────── JSON response ◄──────────────────────────┘

user uploads a photo:  app ─► upload service ─► object storage (file)
                                         └─► database (metadata) ─► queue ─► workers: thumbnails, feed updates, notifications
```

Patterns visible here, used again and again:

- **Static and large content** goes through the CDN and object storage, not the app servers.
- **Hot reads** come from the cache; the database is the source of truth.
- **Slow or non-urgent work** (thumbnails, notifications) goes through a **queue** to workers, so the user gets a fast response.
- **Stateless app servers** can be added or removed freely behind the load balancer.

## Start simple, grow deliberately

A sensible evolution for a new product:

1. **One server** with the app and database (and backups!).
2. **Separate database** server (managed database); app servers become stateless; add a load balancer and a second app server for availability.
3. **CDN and object storage** for files; **cache** for hot reads; **read replicas**.
4. **Queues and workers** for background tasks.
5. **Split services** and **partition data** only where the numbers demand it.

Each step solves a measured problem. Monitoring tells you which step is next.

## Common mistakes

- **Drawing boxes without explaining** what each does or why it's needed.
- **Every request synchronously calling five services**, so one slow service slows everything.
- **Files on application servers**, making them stateful and hard to scale.
- **No cache or CDN** for read-heavy products.

## Try it

1. Sketch (in words) the components for an online exam system: 3,000 students start at 09:00, answers auto-save every 30 seconds, results are marked after the exam.
2. Which work in that system would you send to a queue?

Possible answers: 1. DNS → CDN (exam page assets) → load balancer → stateless exam service (several instances, scaled before 09:00) → PostgreSQL (questions, answers) with a cache for the question paper (read by everyone); answers saved with small idempotent writes; object storage for uploaded files; monitoring. 2. Marking after submission, generating result reports and PDFs, and sending notifications; the auto-save itself should be a direct, fast write so students know it's saved.

## Summary

- Common blocks: DNS, CDN, load balancer, API gateway, stateless app servers, cache, databases, search, object storage, queues and workers, observability.
- Serve files from CDN and object storage, hot reads from cache, slow work through queues.
- Start simple and add components when measurements show the need.

## Key terms

- **CDN:** Content delivery network caching content near users.
- **Load balancer:** Distributes requests across servers.
- **API gateway:** Entry point for APIs handling routing and cross-cutting concerns.
- **Stateless service:** A service that keeps no user state between requests on its own server.
- **Worker:** A process that handles background jobs from a queue.
- **Source of truth:** The authoritative store for data.
