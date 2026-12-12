---
title: Designing for failure
module: 5
position: 1
minutes: 35
objectives:
  - Use timeouts, retries with exponential backoff and jitter, and idempotency
  - Contain failures with circuit breakers, bulkheads and graceful degradation
  - Remove single points of failure with redundancy
  - Plan disaster recovery with RPO and RTO
skills: [distributed-systems-reliability]
sources:
  - title: "AWS Builders' Library: Timeouts, retries and backoff with jitter"
    url: https://aws.amazon.com/builders-library/timeouts-retries-and-backoff-with-jitter/
  - title: "Martin Fowler: CircuitBreaker"
    url: https://martinfowler.com/bliki/CircuitBreaker.html
  - title: "AWS Well-Architected: Reliability pillar"
    url: https://docs.aws.amazon.com/wellarchitected/latest/reliability-pillar/welcome.html
---

## Why this matters

In a large system something is always broken: a disk, a server, a network link, a third-party API. The question isn't whether parts fail but whether one failure takes everything down with it. Most major outages are **cascading failures**: one slow dependency ties up threads everywhere, retries multiply load, and healthy services fall over too.

## Timeouts

Every network call needs a **timeout**, shorter than the caller's own deadline. Without it, a hung dependency holds threads or connections until the whole service runs out. Set timeouts from measured latency (for example a bit above the dependency's p99), and pass **deadlines** down the call chain (gRPC does this) so work stops when the user has already given up.

## Retries with backoff and jitter

Retry only **transient** errors (timeouts, 503, connection resets), only **idempotent** operations (or with idempotency keys), and only a **few times**, with **exponential backoff** and **random jitter** so thousands of clients don't retry in lockstep:

```python
import random

def backoff_delays(attempts=5, base=0.1, cap=5.0, seed=3):
    rng = random.Random(seed)
    delays = []
    for attempt in range(attempts):
        exp = min(cap, base * 2 ** attempt)        # 0.1, 0.2, 0.4, 0.8, 1.6 s
        delays.append(round(rng.uniform(0, exp), 3))  # "full jitter": random between 0 and exp
    return delays

print("exponential ceilings:", [min(5.0, 0.1 * 2 ** a) for a in range(5)])
print("client A waits:      ", backoff_delays(seed=1))
print("client B waits:      ", backoff_delays(seed=2))
```

```text
exponential ceilings: [0.1, 0.2, 0.4, 0.8, 1.6]
client A waits:       [0.013, 0.169, 0.306, 0.204, 0.793]
client B waits:       [0.096, 0.19, 0.023, 0.068, 1.337]
```

Beware **retry amplification**: if each of 4 layers retries 3 times, one user request can become 3⁴ = 81 calls to the bottom service while it's already struggling. Retry at one layer (usually closest to the failure), use **retry budgets** (retries at most 10% of requests), and respect `Retry-After`.

## Circuit breakers

A **circuit breaker** stops calling a dependency that keeps failing:

```text
CLOSED (normal) ──too many failures──► OPEN (fail fast, no calls) ──after a cool-down──► HALF-OPEN (try a few)
     ▲                                                                                        │
     └──────────────────────────── success ◄──────────────────────────────────────────────────┘
```

Failing fast frees resources and gives the dependency room to recover. Libraries: resilience4j (Java), Polly (.NET), `pybreaker` (Python); service meshes (Istio, Linkerd) and Envoy provide outlier detection.

## Bulkheads and graceful degradation

- **Bulkheads:** separate pools of threads, connections or instances per dependency or customer type, so one slow dependency can't use all resources (like watertight compartments in a ship).
- **Graceful degradation:** when a non-critical dependency fails, return a reduced but working result: the product page without recommendations, the feed from cache, "reviews temporarily unavailable". Decide in advance which features are **critical** and which can be switched off (feature flags, load shedding of low-priority traffic).

## Redundancy: no single points of failure

Look at every box on the diagram: what if it dies?

- Multiple app instances across **availability zones**; redundant load balancers.
- Database with a **standby replica** and automatic failover; tested backups.
- Queues and caches in clustered/replicated mode.
- Two providers for critical third parties (payments, SMS) where possible.
- Don't forget DNS, certificates (automated renewal), and the people (runbooks, more than one person who knows the system).

## Disaster recovery

- **RPO (recovery point objective):** how much data may be lost (minutes of transactions?).
- **RTO (recovery time objective):** how long until service is back.

| Strategy | RTO / RPO | Cost |
| --- | --- | --- |
| Backup and restore in another region | Hours / hours | Low |
| Pilot light (data replicated, minimal infrastructure ready) | Tens of minutes | Medium |
| Warm standby (scaled-down copy running) | Minutes | Higher |
| Multi-region active-active | Near zero | Highest, complex |

Test it: restore backups regularly, run failover drills and game days. An untested DR plan usually fails.

## Common mistakes

- **No timeouts**, or timeouts longer than the caller's.
- **Immediate, unlimited retries** at every layer.
- **Every dependency treated as critical**, so any failure breaks the whole page.
- **Backups and failover never tested.**

## Try it

1. The recommendations service becomes slow (5 s responses). Product pages now time out. Name three changes that would have prevented this.
2. A payment provider times out. Is retrying the charge safe? What must be in place?

Possible answers: 1. A short timeout (for example 200 ms) on the recommendations call; a circuit breaker that opens and fails fast; graceful degradation (render the page without recommendations, or from cache); a bulkhead so recommendation calls can't use all threads or connections. 2. Only if the request is idempotent: send an idempotency key the provider honours (or check the charge status first), retry with backoff and a limit, and reconcile later if the outcome is still unknown.

## Summary

- Timeouts everywhere, shorter than the caller's; propagate deadlines.
- Retry transient errors on idempotent operations with backoff, jitter and budgets; avoid retry amplification.
- Circuit breakers fail fast; bulkheads isolate; graceful degradation keeps core features working.
- Remove single points of failure; plan and test disaster recovery against RPO and RTO.

## Key terms

- **Cascading failure:** A failure that spreads from one component to others.
- **Exponential backoff with jitter:** Increasing, randomised waits between retries.
- **Circuit breaker:** Stops calls to a failing dependency for a while.
- **Bulkhead:** Isolating resources so one failure can't exhaust all.
- **Graceful degradation:** Providing reduced service instead of failing.
- **RPO / RTO:** Acceptable data loss / acceptable downtime.
