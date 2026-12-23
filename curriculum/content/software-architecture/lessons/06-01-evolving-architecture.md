---
title: Evolving architecture
module: 6
position: 1
minutes: 30
objectives:
  - Apply the strangler fig and branch by abstraction
  - Plan incremental migrations
  - Manage architectural debt
skills: [architecture-documentation-decisions]
sources:
  - title: "Martin Fowler: Strangler Fig Application"
    url: https://martinfowler.com/bliki/StranglerFigApplication.html
  - title: "Martin Fowler: Branch By Abstraction"
    url: https://martinfowler.com/bliki/BranchByAbstraction.html
  - title: "Sam Newman: Monolith to Microservices"
    url: https://samnewman.io/books/monolith-to-microservices/
---

## Why this matters

Requirements, teams, traffic and technology change, so architecture must change too. Big rewrites are notoriously risky: they take longer than planned, freeze feature work, and often fail to reproduce the old system's hidden behaviour. Successful teams evolve architecture **incrementally**, delivering value at each step and keeping the option to stop.

## Strangler fig

Named after a vine that grows around a tree and gradually replaces it:

1. Put a **routing layer** in front of the legacy system (a proxy, API gateway or the monolith's own router).
2. Build new functionality, or re-implement one capability, in the new component.
3. **Route** that capability's traffic to the new component; keep the rest on the legacy system.
4. Repeat until the legacy part is empty, then remove it.

Each step is small, testable and reversible (switch the route back).

## Branch by abstraction

For replacing a component **inside** a codebase (an ORM, a payment library, a search engine) without long-lived branches:

1. Introduce an **abstraction** (interface) in front of the old implementation; switch callers to it.
2. Build the **new implementation** behind the same abstraction, deployed but inactive.
3. Switch callers gradually (feature flags, percentage rollouts), comparing results.
4. Remove the old implementation and, if useful, the abstraction.

## Safe migration techniques

- **Feature flags and canary releases** to shift traffic gradually.
- **Parallel run / shadow traffic**: send requests to both old and new, compare results, serve from the old until confident (GitHub's Scientist library popularised this).
- **Data migration** in phases: dual writes via events or change data capture, backfill, verification, then switch reads, then writes.
- **Expand–contract** for schemas and APIs (lessons 3.3 and 4.3).
- **Measure** progress: percentage of traffic on the new path, legacy code removed, incidents.

```python
import random
random.seed(7)

def legacy_price(order):  return round(order["subtotal"] * (0.9 if order["tier"] == "gold" else 1.0), 2)
def new_price(order):                                   # reimplementation with a subtle difference
    d = 0.1 if order["tier"] == "gold" else 0.0
    if order["subtotal"] > 10_000: d += 0.02             # new rule the team believed legacy also had
    return round(order["subtotal"] * (1 - d), 2)

orders = [{"id": i, "subtotal": random.choice([900, 4500, 12000, 25000]), "tier": random.choice(["gold", "basic"])}
          for i in range(1000)]
mismatches = []
for o in orders:                                        # shadow mode: serve legacy, compare new
    served, shadow = legacy_price(o), new_price(o)
    if served != shadow: mismatches.append((o, served, shadow))
print(f"compared {len(orders)} orders, mismatches: {len(mismatches)} ({len(mismatches) / len(orders):.1%})")
for o, a, b in mismatches[:3]:
    print(f"  order {o['id']}: subtotal {o['subtotal']}, {o['tier']}: legacy {a} vs new {b}")
print("decision:", "investigate before switching traffic" if mismatches else "start canary rollout")
```

```text
compared 1000 orders, mismatches: 487 (48.7%)
  order 0: subtotal 12000, gold: legacy 10800.0 vs new 10560.0
  order 1: subtotal 25000, gold: legacy 22500.0 vs new 22000.0
  order 3: subtotal 12000, gold: legacy 10800.0 vs new 10560.0
decision: investigate before switching traffic
```

Shadow comparison found a behaviour difference before any customer was affected; the team can now ask the business which rule is correct.

## Prioritising what to change

- Use **hotspot analysis**: combine change frequency (from version control) with complexity to find the code where improvement pays most (tools: CodeScene, `git log` scripts).
- Extract the parts with the clearest **business value** and **boundaries** first (often new features or a capability with distinct scaling needs), not the hardest core.
- Tie architecture work to **business outcomes** (faster delivery of a roadmap item, lower incident rate, cost savings).

## Common mistakes

- **Big-bang rewrites** with a long freeze.
- **Migrations without an end**: two systems running forever.
- **Moving the hardest, most coupled part first.**
- **No comparison or verification** before switching traffic.
- **Ignoring data migration**, the hardest part.

## Try it

Plan the first three steps for moving notification sending (email, SMS, push) out of a monolith into a service.

Possible answer: (1) inside the monolith, introduce a `Notifier` abstraction (branch by abstraction) and route all sending through it, with events like `EnrolmentConfirmed` instead of direct calls; (2) build the notification service consuming those events (via an outbox from the monolith), running in shadow mode that logs what it would send and compares with what the monolith sent; (3) switch one channel (email) to the service with a feature flag for 5% of users, then 100%, monitoring delivery rates; then repeat for SMS and push and delete the old code.

## Summary

- Evolve architecture incrementally; avoid big-bang rewrites.
- The strangler fig replaces systems capability by capability behind a router; branch by abstraction replaces components inside a codebase.
- Use flags, canaries, shadow comparison, phased data migration and hotspot analysis, tied to business outcomes.

## Key terms

- **Strangler fig:** Gradually replacing a system by routing capabilities to new components.
- **Branch by abstraction:** Replacing an implementation behind an abstraction in the main branch.
- **Shadow traffic / parallel run:** Running new code alongside old and comparing results.
- **Canary release:** Sending a small share of traffic to a new version.
- **Hotspot:** Code that is both complex and frequently changed.
