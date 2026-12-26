---
title: Testing in production
module: 5
position: 3
minutes: 35
objectives:
  - Use synthetic monitoring
  - Release safely with feature flags and canaries
  - Learn from production signals
skills: [test-pipeline-quality]
sources:
  - title: "Google SRE book: Monitoring distributed systems"
    url: https://sre.google/sre-book/monitoring-distributed-systems/
  - title: "Martin Fowler: Feature toggles (Pete Hodgson)"
    url: https://martinfowler.com/articles/feature-toggles.html
  - title: "Cindy Sridharan: Testing in production, the safe way"
    url: https://copyconstruct.medium.com/testing-in-production-the-safe-way-18ca102d0ef1
---

## Why this matters

No test environment matches production exactly: real traffic patterns, data volumes, third-party behaviour, devices and configurations always differ. Some problems only appear there. **Testing in production** doesn't mean skipping earlier testing; it means adding safe, controlled checks in the real system: **synthetic monitoring** that exercises critical journeys continuously, **progressive delivery** with feature flags and canaries that limit the blast radius of changes, and **observability** that turns real usage into feedback.

## Techniques

| Technique | What it does |
|---|---|
| **Smoke tests after deploy** | A handful of quick checks that the new version works; failure triggers rollback |
| **Synthetic monitoring** | Scripted journeys (login, search, checkout with a test account) run every few minutes from several regions |
| **Feature flags** | Ship code dark; turn features on for staff, then 1%, 10%, 100% of users; turn off instantly if needed |
| **Canary releases** | Route a small share of traffic to the new version and compare error rates and latency with the old |
| **Shadow traffic** | Copy real requests to the new version without returning its answers |
| **Chaos experiments** | Inject failures deliberately (kill an instance, slow a dependency) to verify resilience |

Use dedicated **test accounts** and mark synthetic traffic so it doesn't distort analytics or trigger real deliveries, emails or payments.

## A canary decision and a flag rollout

The example assigns users to a feature flag deterministically by hashing (so each user keeps the same experience), and compares a canary's error rate with the stable version using a two-proportion test to decide whether to continue the rollout:

```python
import hashlib, math
def flag_enabled(user_id, feature, percent):
    bucket = int(hashlib.sha256(f"{feature}:{user_id}".encode()).hexdigest(), 16) % 100   # stable 0-99 per user and feature
    return bucket < percent
users = [f"user{i}" for i in range(10000)]
for pct in (1, 10, 50):
    on = sum(flag_enabled(u, "new-checkout", pct) for u in users)
    print(f"rollout {pct:2d}%: {on} of {len(users)} users see the new checkout")
print("same user, repeated checks at 10%:", {flag_enabled("user42", "new-checkout", 10) for _ in range(5)})
def compare(err_a, n_a, err_b, n_b):
    p1, p2 = err_a / n_a, err_b / n_b; p = (err_a + err_b) / (n_a + n_b)
    z = (p2 - p1) / math.sqrt(p * (1 - p) * (1 / n_a + 1 / n_b))
    return p1, p2, z
for label, canary_errors in [("healthy canary", 15), ("bad canary", 61)]:
    p1, p2, z = compare(err_a=240, n_a=95000, err_b=canary_errors, n_b=5000)       # stable vs canary requests and 5xx errors
    decision = "ROLL BACK" if z > 3 else "continue to 25%"
    print(f"{label}: stable error rate {p1:.2%}, canary {p2:.2%}, z = {z:+.1f} -> {decision}")
```

```text
rollout  1%: 102 of 10000 users see the new checkout
rollout 10%: 991 of 10000 users see the new checkout
rollout 50%: 5031 of 10000 users see the new checkout
same user, repeated checks at 10%: {True}
healthy canary: stable error rate 0.25%, canary 0.30%, z = +0.6 -> continue to 25%
bad canary: stable error rate 0.25%, canary 1.22%, z = +12.2 -> ROLL BACK
```

Hashing gives each user a stable bucket, so increasing the percentage only adds users and nobody flips back and forth between old and new checkout. The canary comparison accounts for traffic volume: the healthy canary's slightly different error rate is within normal variation, while the bad canary's error rate is far outside it, triggering an automatic rollback before most users are affected. Deployment tools (Argo Rollouts, Flagger, Spinnaker, cloud deployment services) automate this analysis with metrics from Prometheus or similar.

## Common mistakes

- **Synthetic tests that trigger real side effects** (orders shipped, emails sent).
- **Flags that are never removed**, becoming technical debt.
- **Canary analysis on too little traffic** to see differences.
- **Random per-request flag assignment**, giving users inconsistent experiences.
- **Treating production checks as a replacement** for earlier testing.

## Try it

Design synthetic monitoring for an online grocery's checkout.

Possible answer: a script (Playwright) running every 5 minutes from two regions with a dedicated test account: search for a test product, add it to the cart, choose a delivery slot, pay with the payment provider's test mode or a special internal payment method, confirm the order, then cancel it automatically; the order is tagged as synthetic so it's excluded from analytics and never sent to picking. Alert when two consecutive runs fail or when step latency exceeds thresholds; record traces for failures.

## Summary

- Production differs from test environments; safe production checks catch what earlier tests can't.
- Smoke tests, synthetic monitoring, feature flags, canaries, shadow traffic and chaos experiments limit and detect problems.
- Use stable flag bucketing, statistically sound canary analysis, test accounts and clean-up of flags and synthetic data.

## Key terms

- **Synthetic monitoring:** Scripted checks of real systems run continuously.
- **Feature flag:** A switch enabling a feature for chosen users without redeploying.
- **Canary release:** Sending a small share of traffic to a new version first.
- **Blast radius:** How many users a failure can affect.
- **Progressive delivery:** Gradually increasing a change's exposure while monitoring it.
