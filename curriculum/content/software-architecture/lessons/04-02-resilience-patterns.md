---
title: Resilience patterns
module: 4
position: 2
minutes: 30
objectives:
  - Apply timeouts, retries and circuit breakers
  - Use bulkheads and graceful degradation
  - Design for idempotency
skills: [architecture-styles-patterns]
sources:
  - title: "Martin Fowler: Circuit Breaker"
    url: https://martinfowler.com/bliki/CircuitBreaker.html
  - title: "AWS Builders' Library: Timeouts, retries and backoff with jitter"
    url: https://aws.amazon.com/builders-library/timeouts-retries-and-backoff-with-jitter/
  - title: "Michael Nygard: Release It! (stability patterns)"
    url: https://pragprog.com/titles/mnee2/release-it-second-edition/
---

## Why this matters

In distributed systems, something is always failing a little: a slow dependency, a restarting pod, a congested network. Without deliberate design, a slow dependency makes callers wait, their threads pile up, and the failure cascades until the whole system is down. **Resilience patterns** contain failures so the system degrades gracefully instead.

## The core patterns

| Pattern | What it does |
|---|---|
| **Timeout** | Never wait indefinitely; set a deadline per call based on the caller's budget |
| **Retry with backoff and jitter** | Retry transient failures, waiting longer each time with randomness so clients don't retry in sync |
| **Circuit breaker** | After repeated failures, stop calling the dependency for a while (fail fast), then probe |
| **Bulkhead** | Isolate resources (connection pools, threads, queues) per dependency so one can't exhaust everything |
| **Fallback / graceful degradation** | Return cached, default or partial results when a dependency fails |
| **Load shedding and rate limiting** | Reject excess work early to protect the core |
| **Idempotency** | Make retries safe (idempotency keys, upserts) |

Retries without limits **amplify** outages (every layer retrying multiplies load); retry only idempotent operations, cap attempts, use a retry budget, and combine with circuit breakers.

## A circuit breaker

```python
class CircuitBreaker:
    def __init__(self, threshold=3, cooldown=5):
        self.threshold, self.cooldown = threshold, cooldown
        self.failures, self.state, self.opened_at = 0, "closed", None
    def call(self, fn, now, fallback):
        if self.state == "open":
            if now - self.opened_at < self.cooldown:
                return fallback("circuit open")              # fail fast, no load on the dependency
            self.state = "half-open"                         # let one trial request through
        try:
            result = fn(now)
        except ConnectionError as e:
            self.failures += 1
            if self.state == "half-open" or self.failures >= self.threshold:
                self.state, self.opened_at = "open", now
            return fallback(str(e))
        self.failures, self.state = 0, "closed"
        return result

def recommendations(now):                                   # dependency that is down from t=3 to t=11
    if 3 <= now <= 11: raise ConnectionError("timeout after 300 ms")
    return ["sql-201", "python-102"]

cb = CircuitBreaker()
calls_made = 0
def counted(now):
    global calls_made; calls_made += 1; return recommendations(now)
for t in range(0, 20):
    r = cb.call(counted, t, fallback=lambda why: f"popular courses (fallback: {why})")
    print(f"t={t:2} state={cb.state:9} -> {r}")
print("calls that reached the dependency:", calls_made, "of 20")
```

```text
t= 0 state=closed    -> ['sql-201', 'python-102']
t= 1 state=closed    -> ['sql-201', 'python-102']
t= 2 state=closed    -> ['sql-201', 'python-102']
t= 3 state=closed    -> popular courses (fallback: timeout after 300 ms)
t= 4 state=closed    -> popular courses (fallback: timeout after 300 ms)
t= 5 state=open      -> popular courses (fallback: timeout after 300 ms)
t= 6 state=open      -> popular courses (fallback: circuit open)
t= 7 state=open      -> popular courses (fallback: circuit open)
t= 8 state=open      -> popular courses (fallback: circuit open)
t= 9 state=open      -> popular courses (fallback: circuit open)
t=10 state=open      -> popular courses (fallback: timeout after 300 ms)
t=11 state=open      -> popular courses (fallback: circuit open)
t=12 state=open      -> popular courses (fallback: circuit open)
t=13 state=open      -> popular courses (fallback: circuit open)
t=14 state=open      -> popular courses (fallback: circuit open)
t=15 state=closed    -> ['sql-201', 'python-102']
t=16 state=closed    -> ['sql-201', 'python-102']
t=17 state=closed    -> ['sql-201', 'python-102']
t=18 state=closed    -> ['sql-201', 'python-102']
t=19 state=closed    -> ['sql-201', 'python-102']
calls that reached the dependency: 12 of 20
```

After three failures (t=3–5) the breaker opens. At t=10 the half-open probe still fails, so it re-opens; at t=15 the probe succeeds and the breaker closes. Only 12 of 20 calls reached the dependency. The breaker stops sending traffic to the failing dependency (giving it room to recover), users get a sensible fallback instead of errors, and the half-open probe restores normal service once the dependency is healthy. Libraries: resilience4j (Java), Polly (.NET), `tenacity` and `pybreaker` (Python), or a service mesh (Istio, Linkerd) for timeouts, retries and outlier detection at the network level.

## Designing for failure

- Define **timeouts from the user's budget**: if the page must render in 2 s, downstream calls get less, and deadlines propagate (gRPC deadlines).
- Identify **critical and non-critical dependencies**: checkout can't work without payments, but can without recommendations.
- Prefer **asynchronous** integration for non-critical work (lesson 3.3).
- **Test** resilience: inject failures in staging or production carefully (chaos engineering, with tools like Chaos Mesh or Gremlin) and verify alerts and fallbacks.

## Common mistakes

- **No timeouts** or very long default ones.
- **Immediate, unlimited retries**, causing retry storms.
- **Retrying non-idempotent operations** (double charges).
- **Shared pools** so one slow dependency exhausts all connections.
- **Fallbacks never tested** until a real outage.

## Try it

A product page calls Pricing (critical), Reviews (non-critical) and Stock (important, but a slightly stale value is acceptable). Propose resilience settings.

Possible answer: Pricing: timeout 300 ms, one retry with jittered backoff (idempotent GET), circuit breaker, and if it's open show the page with "price temporarily unavailable" and disable checkout. Reviews: timeout 200 ms, no retry, circuit breaker, fallback to hiding the section. Stock: timeout 200 ms, serve from a cache with a short TTL on failure and label it "availability updating". Separate connection pools (bulkheads) per dependency, and metrics and alerts on breaker state changes.

## Summary

- Failures in distributed systems are normal; contain them with timeouts, bounded retries with backoff and jitter, circuit breakers and bulkheads.
- Degrade gracefully with fallbacks for non-critical dependencies, and make retried operations idempotent.
- Derive timeouts from user budgets, classify dependencies by criticality, and test resilience deliberately.

## Key terms

- **Cascading failure:** A failure spreading from one component to others.
- **Timeout:** A maximum wait for a response.
- **Exponential backoff with jitter:** Increasing, randomised waits between retries.
- **Circuit breaker:** A switch that stops calls to a failing dependency for a time.
- **Bulkhead:** Isolation of resources to limit failure spread.
- **Graceful degradation:** Reduced but working functionality during failures.
