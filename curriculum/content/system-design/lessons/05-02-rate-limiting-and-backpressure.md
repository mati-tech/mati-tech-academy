---
title: Rate limiting and backpressure
module: 5
position: 2
minutes: 30
objectives:
  - Implement token-bucket and sliding-window rate limits
  - Apply limits per user, key, IP and endpoint in a distributed system
  - Protect services from overload with load shedding and backpressure
skills: [distributed-systems-reliability]
sources:
  - title: "Stripe engineering: Scaling your API with rate limiters"
    url: https://stripe.com/blog/rate-limiters
  - title: "Cloudflare: How we built rate limiting capable of scaling to millions of domains"
    url: https://blog.cloudflare.com/counting-things-a-lot-of-different-things/
  - title: "IETF draft: RateLimit header fields for HTTP"
    url: https://datatracker.ietf.org/doc/draft-ietf-httpapi-ratelimit-headers/
---

## Why this matters

Without limits, one buggy client looping on your API, a scraper, or a brute-force attack on the login page can use all your capacity and take the service down for everyone. Rate limiting gives each client a fair share, protects expensive endpoints, and turns overload into clear `429 Too Many Requests` responses instead of a crash.

## Algorithms

- **Fixed window:** count requests per minute (`user:42:2026-03-14T09:12`). Simple, but allows bursts at window edges (100 at 09:12:59 and 100 at 09:13:00).
- **Sliding window:** weight the previous window by how much of it overlaps; smooth and cheap (used by Cloudflare).
- **Token bucket:** a bucket holds up to *capacity* tokens, refilled at *rate* per second; each request takes a token. Allows short bursts up to the capacity while enforcing the average rate. The most common choice (used by Stripe, AWS API Gateway).
- **Leaky bucket:** requests drain at a constant rate; smooths output.

A token bucket with 10 tokens capacity and 5 tokens per second refill, hit by a burst:

```python
class TokenBucket:
    def __init__(self, capacity, refill_per_s):
        self.capacity, self.rate = capacity, refill_per_s
        self.tokens, self.last = capacity, 0.0
    def allow(self, now):
        self.tokens = min(self.capacity, self.tokens + (now - self.last) * self.rate)
        self.last = now
        if self.tokens >= 1:
            self.tokens -= 1
            return True
        return False

bucket = TokenBucket(capacity=10, refill_per_s=5)
timeline = [i * 0.05 for i in range(40)]           # a client sends 20 requests/s for 2 seconds
results = [bucket.allow(t) for t in timeline]
for second in (0, 1):
    window = results[second * 20:(second + 1) * 20]
    print(f"second {second}: {sum(window):2d} allowed, {len(window) - sum(window):2d} rejected (429)")
print("first 15 requests:", "".join("✓" if r else "✗" for r in results[:15]))
```

```text
second 0: 14 allowed,  6 rejected (429)
second 1:  5 allowed, 15 rejected (429)
first 15 requests: ✓✓✓✓✓✓✓✓✓✓✓✓✓✗✗
```

The burst of 10 passes, then the client is held to roughly 5 requests per second.

## Distributed rate limiting

With many API servers, counters must be shared:

- **Redis** with atomic operations: `INCR` with `EXPIRE` for fixed windows, or a small Lua script for a token bucket (one round trip, atomic).
- **At the edge:** API gateways, CDNs/WAFs (Cloudflare, AWS WAF), Envoy's global rate limit service, NGINX `limit_req`.
- **Local approximation:** each of N servers enforces limit/N; no shared state, less exact.

Choose **keys** carefully: API key or user ID for authenticated traffic; IP (or IP range) for anonymous traffic (many users can share one IP behind mobile carrier NAT); per endpoint for expensive operations (login attempts, password reset, search, exports).

Tell clients what's happening:

```text
HTTP/1.1 429 Too Many Requests
Retry-After: 2
RateLimit-Limit: 100
RateLimit-Remaining: 0
RateLimit-Reset: 2
```

## Protecting against overload

Rate limits are per client; the system also needs protection when **total** load is too high:

- **Load shedding:** when the service is at capacity (queue too long, CPU high, latency rising), reject some requests early with 503, starting with the least important (background sync before checkout). Rejecting quickly is better than accepting everything and timing out for everyone.
- **Backpressure:** let slow consumers signal producers to slow down: bounded queues (block or reject when full), TCP flow control, reactive streams, Kafka consumer lag driving autoscaling.
- **Concurrency limits:** cap in-flight requests per instance (adaptive limits like Netflix's concurrency-limits).
- **Queue with deadlines:** drop requests that waited so long the client has already given up.

## Common mistakes

- **No limit on login and password-reset endpoints**, enabling brute force and SMS-cost attacks.
- **Per-IP limits only**, blocking whole schools or offices behind one address.
- **Unbounded queues**, which hide overload until memory runs out.
- **429 without `Retry-After`**, so clients retry immediately.

## Try it

1. Design limits for a public API with free (60 requests/minute) and paid (1,000/minute, bursts allowed) plans.
2. A national exam results page gets 50× normal traffic at 10:00. What protects the system?

Possible answers: 1. A token bucket per API key in Redis (or at the gateway): free plan capacity 60, refill 1 per second; paid plan capacity 200, refill about 16.7 per second; stricter per-endpoint limits for expensive operations; `RateLimit-*` and `Retry-After` headers; per-IP limits for unauthenticated calls. 2. Serve results from a cache/CDN (precomputed and static where possible), autoscale ahead of 10:00, a waiting room or queue page with load shedding when capacity is reached, rate limits per IP and per student ID to stop refresh storms, and graceful messages instead of timeouts.

## Summary

- Token bucket (bursts plus average rate) and sliding window are the common algorithms.
- Share counters in Redis or enforce at the gateway/edge; choose keys by user, API key, IP and endpoint; return 429 with headers.
- Protect total capacity with load shedding, backpressure, bounded queues and concurrency limits.

## Key terms

- **Rate limiting:** Restricting how many requests a client may make in a period.
- **Token bucket:** An algorithm allowing bursts up to a capacity with a steady refill rate.
- **Sliding window:** Counting requests over a moving time window.
- **Load shedding:** Rejecting some requests to protect the system under overload.
- **Backpressure:** Slowing producers when consumers can't keep up.
- **429 Too Many Requests:** The HTTP status for rate-limited requests.
