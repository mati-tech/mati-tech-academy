---
title: Architecture and organisation
module: 1
position: 3
minutes: 30
objectives:
  - Explain Conway's law
  - Align architecture with team topologies
  - Consider cognitive load in boundaries
skills: [architecture-quality-tradeoffs]
sources:
  - title: "Melvin Conway: How Do Committees Invent? (1968)"
    url: https://www.melconway.com/Home/Committees_Paper.html
  - title: "Team Topologies: key concepts"
    url: https://teamtopologies.com/key-concepts
  - title: "Martin Fowler: Conway's Law"
    url: https://martinfowler.com/bliki/ConwaysLaw.html
---

## Why this matters

Architecture isn't only a technical structure: it's also how work is divided among people. If four teams all have to change the same module for every feature, they'll block each other no matter how elegant the code is. Good architects design system boundaries and team boundaries together.

## Conway's law

"Any organization that designs a system will produce a design whose structure is a copy of the organization's communication structure" (Melvin Conway, 1968). In practice:

- Three teams building a compiler tend to produce a three-pass compiler.
- A company with separate frontend, backend and database teams tends to build layers that need all three teams for any feature.
- Teams that rarely talk produce systems whose parts integrate badly.

The **inverse Conway manoeuvre** uses this deliberately: shape teams around the architecture you want (for example one team per business capability), and the system will tend to follow.

## Team Topologies

The *Team Topologies* model (Skelton and Pais) describes four team types:

| Type | Purpose | Example |
|---|---|---|
| **Stream-aligned** | Delivers value for one business stream end to end | "Enrolment and payments" team |
| **Platform** | Provides internal services that reduce others' load | CI/CD, Kubernetes platform, observability |
| **Enabling** | Helps other teams adopt new skills, temporarily | Security or test-automation coaches |
| **Complicated subsystem** | Owns a part needing deep specialist knowledge | Video transcoding, recommendation engine |

and three interaction modes: **collaboration** (working closely for a period), **X-as-a-service** (using another team's offering through a clear interface) and **facilitating** (helping and coaching).

Architecturally, stream-aligned teams need **boundaries that let them deliver independently**: their own services or modules, data and deployments, with stable interfaces to others.

## Cognitive load

A team can only understand and own so much. If a service is too big or too complex for one team to change confidently, it's a candidate for splitting, a platform, or simplification. Conversely, splitting into more services than teams can own creates a mess of half-owned components. A useful rule: **every component has exactly one owning team**, and each team owns an amount it can keep in its heads.

## Communication paths and coordination

As teams grow, potential communication paths grow quadratically:

```python
def paths(n): return n * (n - 1) // 2

print("people  communication paths")
for n in [5, 8, 12, 25, 50]:
    print(f"{n:6}  {paths(n):18}")
teams, size = 6, 8
print(f"\n{teams} teams of {size}: {teams * paths(size)} paths inside teams + {paths(teams)} between team leads "
      f"instead of {paths(teams * size)} if everyone coordinates with everyone")
```

```text
people  communication paths
     5                  10
     8                  28
    12                  66
    25                 300
    50                1225

6 teams of 8: 168 paths inside teams + 15 between team leads instead of 1128 if everyone coordinates with everyone
```

Architecture with clear boundaries and interfaces is what makes the second structure possible: teams coordinate through contracts, not meetings.

## Common mistakes

- **Microservices without matching team ownership**: services owned by nobody, or every team touching every service.
- **Component teams by layer** (frontend, backend, database) for features that cut across all layers.
- **Ignoring cognitive load** when assigning ownership.
- **Reorganising teams without considering the architecture** (or vice versa).
- **Shared databases** that couple teams regardless of service boundaries.

## Try it

A company has one 40-person team working on a monolith for an online marketplace, with constant merge conflicts and release coordination. What organisational and architectural changes would you consider?

Possible answer: identify business capabilities (catalogue, search, ordering, payments, seller tools) and form stream-aligned teams of 6–8 for them, plus a platform team for CI/CD and infrastructure; restructure the monolith into a modular monolith with module boundaries matching the teams and enforced dependency rules (lesson 3.2), each team owning its modules and data; then extract services only where independent deployment or scaling is needed. Teams interact through module APIs (X-as-a-service), with temporary collaboration while boundaries settle.

## Summary

- Conway's law: system structure mirrors communication structure; use the inverse manoeuvre to shape both.
- Team Topologies describes stream-aligned, platform, enabling and complicated-subsystem teams and their interaction modes.
- Design boundaries for independent delivery and manageable cognitive load, with one owner per component.

## Key terms

- **Conway's law:** Systems mirror the communication structures of the organisations that build them.
- **Inverse Conway manoeuvre:** Designing teams to encourage a desired architecture.
- **Stream-aligned team:** A team delivering a business stream end to end.
- **Platform team:** A team providing internal self-service capabilities.
- **Cognitive load:** The mental effort needed to understand and change a system.
