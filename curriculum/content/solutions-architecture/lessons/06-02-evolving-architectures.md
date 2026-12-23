---
title: Evolving architectures
module: 6
position: 2
minutes: 35
objectives:
  - Use fitness functions to protect qualities
  - Manage technical debt deliberately
  - Plan for change
skills: [solution-quality-tradeoffs, solution-communication-governance]
sources:
  - title: "Ford, Parsons, Kua: Building Evolutionary Architectures (O'Reilly)"
    url: https://evolutionaryarchitecture.com/
  - title: "Martin Fowler: Technical debt quadrant"
    url: https://martinfowler.com/bliki/TechnicalDebtQuadrant.html
  - title: "ArchUnit: testing architecture rules"
    url: https://www.archunit.org/
---

## Why this matters

No design survives contact with reality unchanged: requirements shift, load grows, vendors change prices, regulations appear, teams reorganise. Architectures that can't evolve get rewritten at great cost. Evolutionary architecture accepts change as normal and builds in ways to **detect drift** from intended qualities and to **change safely**.

## Fitness functions

A **fitness function** is an automated check that a quality attribute or architectural rule still holds: a performance test in CI asserting p95 latency, a dependency rule that modules don't import each other's internals, a security scan, a cost budget alert, a check that every service publishes metrics. They turn architecture from a document into something continuously verified. An example rule for the modular monolith from lesson 2.1: modules may only use each other through their public `api` packages.

```python
# file: check_modules.py
import ast, pathlib, sys

ALLOWED = {"orders": {"customers", "payments"}, "payments": set(), "customers": set(), "reporting": {"orders", "customers", "payments"}}

def violations(root):
    found = []
    for path in pathlib.Path(root).rglob("*.py"):
        module = path.relative_to(root).parts[0]
        for node in ast.walk(ast.parse(path.read_text())):
            if isinstance(node, (ast.Import, ast.ImportFrom)):
                names = [a.name for a in node.names] if isinstance(node, ast.Import) else [node.module or ""]
                for name in names:
                    target = name.split(".")[0]
                    if target in ALLOWED and target != module:
                        if target not in ALLOWED[module]:
                            found.append(f"{path}: '{module}' must not depend on '{target}'")
                        elif ".api" not in name and not name.endswith(".api"):
                            found.append(f"{path}: '{module}' uses '{name}', not '{target}.api'")
    return found

if __name__ == "__main__":
    v = violations(sys.argv[1])
    print("\n".join(v) if v else "architecture rules OK")
    sys.exit(1 if v else 0)
```

```bash
# file: demo.sh
mkdir -p app/orders app/payments app/customers app/reporting
echo "from payments.api import charge"           > app/orders/service.py
echo "from customers.internal.db import Customer" > app/orders/lookup.py
echo "from orders.api import list_orders"          > app/payments/refunds.py
echo "from orders.api import list_orders"          > app/reporting/daily.py
python3 check_modules.py app; echo "exit code: $?"
```

```text
app/orders/lookup.py: 'orders' uses 'customers.internal.db', not 'customers.api'
app/payments/refunds.py: 'payments' must not depend on 'orders'
exit code: 1
```

Run in CI, the check fails the build when someone takes a shortcut, protecting the boundaries that make future extraction possible. Tools such as ArchUnit (Java), import-linter (Python) or dependency-cruiser (JavaScript) do this at scale.

## Technical debt

Martin Fowler's quadrant distinguishes **deliberate** from **inadvertent** and **prudent** from **reckless** debt. Prudent deliberate debt ("we'll launch with nightly stock sync and improve later") is a valid trade-off, if recorded and repaid. Practices:

- Record significant debt as ADRs or backlog items with the cost of carrying it (incidents, slower delivery, risk).
- Budget capacity for repayment (for example 15–20% of each sprint, or dedicated improvement increments).
- Prioritise debt that blocks business goals or carries security and reliability risk (GRC course: debt as risk).
- Track signals: lead time for changes, change failure rate, incident causes, hot spots in the code (files changed most and most complex).

## Planning for change

- **Modularity and clear contracts** so parts can change independently.
- **Reversible decisions** where cheap (feature flags, abstraction at real seams, standard formats).
- **Revisit triggers** in ADRs ("revisit at 50,000 users").
- **Regular architecture check-ups** (every 6–12 months): are qualities still met? are assumptions still true? what's changed in technology, vendors and regulation?
- **Evolutionary roadmap**: next steps tied to business milestones rather than a fixed target picture.

## Common mistakes

- **Rules only in documents**, violated in code within months.
- **Debt nobody records or repays.**
- **Abstraction everywhere "for flexibility"**, adding cost without real change scenarios.
- **Waiting for a rewrite** instead of improving continuously.
- **No revisit of decisions** when assumptions change.

## Try it

Name four fitness functions for the FreshBox solution from lesson 6.1.

Possible answer: (1) a load test in the release pipeline asserting checkout p95 < 1 s at the holiday peak rate; (2) an availability SLO monitor with error budget alerts for ordering; (3) a dependency check ensuring the checkout path makes no synchronous calls to the ERP or loyalty system; (4) a data residency check that all storage resources are in Russian regions and no personal data fields go to non-approved services; plus a monthly cloud cost budget alert per component.

## Summary

- Fitness functions automatically verify quality attributes and architecture rules, keeping designs honest as code changes.
- Treat technical debt deliberately: record it, cost it, budget repayment and prioritise by business impact and risk.
- Plan for change with modularity, reversible decisions, revisit triggers, periodic check-ups and evolutionary roadmaps.

## Key terms

- **Evolutionary architecture:** Architecture designed to change incrementally.
- **Fitness function:** An automated check of an architectural characteristic.
- **Technical debt:** The future cost of shortcuts and outdated design.
- **Technical debt quadrant:** Deliberate/inadvertent × prudent/reckless classification.
- **Revisit trigger:** A condition prompting a decision to be reconsidered.
