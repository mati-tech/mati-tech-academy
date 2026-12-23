---
title: Quality attributes and trade-offs
module: 1
position: 2
minutes: 35
objectives:
  - Elicit quality attributes with scenarios
  - Build a utility tree
  - Reason about trade-offs
skills: [architecture-quality-tradeoffs]
sources:
  - title: "ISO/IEC 25010 product quality model"
    url: https://iso25000.com/index.php/en/iso-25000-standards/iso-25010
  - title: "Wikipedia: List of system quality attributes"
    url: https://en.wikipedia.org/wiki/List_of_system_quality_attributes
  - title: "Google SRE book: Service level objectives"
    url: https://sre.google/sre-book/service-level-objectives/
---

## Why this matters

"The system must be fast, secure, scalable and highly available" says nothing useful: every system wants that, and you can't maximise everything at once. Architecture is the art of **trade-offs**, and you can only make them deliberately if quality goals are concrete, measurable and prioritised.

## Quality attributes

ISO/IEC 25010 groups product quality into characteristics: functional suitability, performance efficiency, compatibility, interaction capability (usability), reliability, security, maintainability, flexibility (portability) and safety. In architecture discussions the most common are:

| Attribute | Question |
|---|---|
| Performance | How fast under expected load (latency, throughput)? |
| Scalability | How does it cope as load or data grows? |
| Availability | What fraction of time is it usable? How fast does it recover? |
| Security | How well does it resist and detect attacks? |
| Modifiability | How costly are likely changes? |
| Deployability | How often and safely can we release? |
| Testability | How easily can we verify behaviour? |
| Observability | How quickly can we understand what's happening? |
| Cost | How much does it cost to build and run? |
| Interoperability | How well does it work with other systems? |

## Quality attribute scenarios

Make attributes concrete with **scenarios** (from the SEI): source, stimulus, environment, artefact, response and response measure.

- *Performance*: "When 2,000 students submit quizzes per minute at the end of an exam (stimulus) during normal operation (environment), the grading service (artefact) records each submission (response) with 99th-percentile latency under 500 ms (measure)."
- *Availability*: "When one availability zone fails, the enrolment API continues serving requests with no more than 1 minute of errors."
- *Modifiability*: "When the business adds a new payment provider, a developer integrates it in under 5 days without changing order logic."

## Utility tree and prioritisation

Group scenarios under attributes in a **utility tree** and rate each by **business importance** and **technical difficulty** (High/Medium/Low). The (H, H) scenarios drive the architecture. You can also use numbers to see what targets imply:

```python
def downtime(availability_pct, period_hours):
    return (1 - availability_pct / 100) * period_hours * 60

print(f"{'availability':>12} {'per month':>12} {'per year':>12}")
for a in [99.0, 99.5, 99.9, 99.95, 99.99]:
    print(f"{a:>11}% {downtime(a, 730):>9.1f} min {downtime(a, 8760) / 60:>9.1f} h")

# Serial dependencies multiply: a request needing all of these is only as available as their product
deps = {"load balancer": 99.99, "API": 99.95, "auth service": 99.9, "database": 99.95, "payment provider": 99.9}
total = 1.0
for name, a in deps.items():
    total *= a / 100
print(f"\nchain of {len(deps)} dependencies: {total * 100:.2f}% ≈ {downtime(total * 100, 730):.0f} min/month of downtime")
```

```text
availability    per month     per year
       99.0%     438.0 min      87.6 h
       99.5%     219.0 min      43.8 h
       99.9%      43.8 min       8.8 h
      99.95%      21.9 min       4.4 h
      99.99%       4.4 min       0.9 h

chain of 5 dependencies: 99.69% ≈ 136 min/month of downtime
```

Each extra "nine" costs much more (redundancy, automation, on-call), so the target should match business need. Serial dependencies **multiply**: five components at 99.9–99.99% give about 99.69% for the whole path, which is why architects reduce synchronous dependencies on critical paths, add redundancy, or degrade gracefully.

## Trade-offs

Quality attributes conflict:

- **Performance vs modifiability**: caching and denormalisation speed things up but add complexity.
- **Availability vs consistency**: during network partitions, a distributed system must choose (CAP), and even without failures, latency vs consistency (PACELC).
- **Security vs usability**: more checks, more friction.
- **Scalability vs cost and simplicity**: microservices and distributed data scale teams and load but cost operational complexity.
- **Time to market vs everything**: sometimes the right decision is the simple one that ships now, with a plan to evolve.

Make trade-offs explicit, linked to the prioritised scenarios, and record them (ADRs, lesson 5.2).

## Common mistakes

- **Vague requirements** ("fast", "secure") without measures.
- **Maximising every attribute**, producing an expensive, complex system.
- **Ignoring cost and operability** as quality attributes.
- **Forgetting dependency chains** when promising availability.
- **Not revisiting priorities** as the business changes.

## Try it

Write two quality attribute scenarios for a ticket-sales site where concerts sell out in minutes.

Possible answer: performance/scalability: "When 50,000 users try to buy tickets within the first 5 minutes of a sale (stimulus) on sale day (environment), the checkout service keeps p95 latency under 2 seconds and never sells more tickets than exist (measure)". Availability: "When the payment provider is slow or unavailable, users are placed in a queue with their reservation held for 10 minutes rather than receiving errors, and no seat is double-sold." These drive decisions like a virtual waiting room, seat reservations with expiry and strong consistency on seat inventory.

## Summary

- Quality attributes (performance, availability, security, modifiability, cost...) shape architecture more than features do.
- Make them concrete with scenarios and measures, prioritise in a utility tree by importance and difficulty.
- Attributes conflict; compute what targets imply and make trade-offs explicit and recorded.

## Key terms

- **Quality attribute:** A measurable property of how well a system behaves.
- **Quality attribute scenario:** A concrete, measurable description of a quality requirement.
- **Utility tree:** A prioritised hierarchy of quality attributes and scenarios.
- **Availability:** The proportion of time a system is usable.
- **Trade-off:** Improving one attribute at the expense of another.
- **SLO:** Service level objective, a target for a measured quality.
