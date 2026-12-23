---
title: Evaluating architectures
module: 5
position: 3
minutes: 30
objectives:
  - Run lightweight ATAM-style reviews
  - Write fitness functions
  - Identify risks and technical debt
skills: [architecture-quality-tradeoffs]
sources:
  - title: "SEI: Architecture Tradeoff Analysis Method (ATAM)"
    url: https://en.wikipedia.org/wiki/Architecture_tradeoff_analysis_method
  - title: "Thoughtworks: Fitness function-driven development"
    url: https://www.thoughtworks.com/insights/articles/fitness-function-driven-development
  - title: "Building Evolutionary Architectures (Ford, Parsons, Kua, Sadalage)"
    url: https://evolutionaryarchitecture.com/
---

## Why this matters

How do you know an architecture is good, before users and incidents tell you? Evaluations check designs against the quality attribute scenarios that matter, find risks while they're cheap to address, and turn important properties into **automated checks** so the architecture doesn't silently erode.

## Scenario-based evaluation

The SEI's **ATAM** (Architecture Tradeoff Analysis Method) is a structured workshop; a lightweight version fits in a few hours:

1. Present **business drivers** and the **architecture** (C4 diagrams, key ADRs).
2. Review the **utility tree** of prioritised quality attribute scenarios (lesson 1.2).
3. For each high-priority scenario, walk through how the architecture responds.
4. Record **risks** (decisions that may cause problems), **non-risks**, **sensitivity points** (where a small change has a big effect on one attribute, such as a connection pool size) and **trade-off points** (where a decision affects several attributes, such as synchronous replication improving consistency but hurting latency).
5. Summarise **risk themes** and actions (tickets, ADRs, experiments).

Even shorter formats: architecture **katas**, design reviews with a checklist, and pre-mortems ("it's a year from now and this failed; why?").

## Fitness functions

From *Building Evolutionary Architectures*: a **fitness function** is an objective, preferably automated, measure of how close the architecture is to a desired characteristic. Examples:

| Characteristic | Fitness function |
|---|---|
| Modularity | No cycles; domain doesn't import frameworks (import-linter, ArchUnit) |
| Performance | p95 latency of key endpoints in a load test under budget |
| Availability | SLO burn rate; chaos experiment passes |
| Security | No high-severity dependency vulnerabilities; security headers present |
| Deployability | Pipeline time under 15 minutes; deploy frequency |
| Data ownership | No service connects to another's database (checked in config) |

A simple custom check, the kind that runs in CI:

```python
import ast

FILES = {   # module path -> source (read from the repository in practice)
    "academy/enrolment/domain/enrol.py": "from academy.shared_kernel.ids import StudentId\nclass Enrolment: ...\n",
    "academy/enrolment/adapters/db.py": "import sqlalchemy\nfrom academy.enrolment.domain.enrol import Enrolment\n",
    "academy/billing/domain/invoice.py": "import requests\nfrom academy.enrolment.adapters.db import Session\n",
}
RULES = [
    ("domain code must not import frameworks", lambda mod, imp: "/domain/" in mod and imp.split(".")[0] in {"sqlalchemy", "django", "requests", "fastapi"}),
    ("modules may not use other modules' adapters", lambda mod, imp: imp.startswith("academy.") and ".adapters." in imp and imp.split(".")[1] != mod.split("/")[1]),
]

def imports(src):
    for node in ast.walk(ast.parse(src)):
        if isinstance(node, ast.Import): yield from (a.name for a in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module: yield node.module

violations = [(path, imp, name) for path, src in FILES.items() for imp in imports(src)
              for name, broken in RULES if broken(path, imp)]
for path, imp, name in violations:
    print(f"FAIL {path}: imports {imp!r} ({name})")
print(f"{len(violations)} violation(s)" + (" -> build fails" if violations else " -> build passes"))
```

```text
FAIL academy/billing/domain/invoice.py: imports 'requests' (domain code must not import frameworks)
FAIL academy/billing/domain/invoice.py: imports 'academy.enrolment.adapters.db' (modules may not use other modules' adapters)
2 violation(s) -> build fails
```

Fitness functions make architecture **testable**: the intent lives in CI, not only in documents.

## Risks and technical debt

Keep an **architecture risk register** and a list of architectural debt (known shortcuts, outdated components, boundary violations), each with impact, owner and plan. Make debt visible to product owners in business terms ("adding a payment provider takes 6 weeks instead of 1 because of X") so it can be prioritised against features.

## Common mistakes

- **Evaluations without scenarios**, becoming opinion contests.
- **One-off reviews** with no follow-up actions.
- **Only documentation**, no automated checks.
- **Fitness functions nobody looks at** or that are always red.
- **Hiding debt** instead of quantifying it.

## Try it

Name three fitness functions for a system whose key goals are "teams deploy independently" and "checkout p95 under 1 s".

Possible answer: (1) a dependency rule check failing the build if any module imports another module's internals or if services share a database connection string; (2) a deployment metric: each service deploys from its own pipeline in under 20 minutes without coordinating releases (measured from CI); (3) a nightly load test of the checkout journey at expected peak load asserting p95 < 1 s, plus a production SLO alert on checkout latency.

## Summary

- Evaluate architectures against prioritised scenarios, recording risks, sensitivity points and trade-offs (ATAM and lighter variants).
- Fitness functions turn architecture characteristics into automated checks in CI and monitoring.
- Track risks and architectural debt explicitly, in business terms, with owners.

## Key terms

- **ATAM:** A scenario-based method for evaluating architectural trade-offs.
- **Sensitivity point:** A decision with a large effect on one quality attribute.
- **Trade-off point:** A decision affecting several attributes in opposite directions.
- **Fitness function:** An objective, ideally automated, measure of an architecture characteristic.
- **Architectural debt:** Structural shortcuts that increase the cost of change.
