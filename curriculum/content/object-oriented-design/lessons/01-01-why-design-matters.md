---
title: Why design matters
module: 1
position: 1
minutes: 25
preview: true
objectives:
  - Explain what makes code easy or hard to change
  - Describe coupling and cohesion
  - Recognise the cost of poor design
skills: [oo-modelling]
sources:
  - title: "Martin Fowler: Is high quality software worth the cost?"
    url: https://martinfowler.com/articles/is-quality-worth-cost.html
  - title: "Wikipedia: Coupling (computer programming)"
    url: https://en.wikipedia.org/wiki/Coupling_(computer_programming)
---

## Why this matters

Most of a program's life is spent being **changed**: new features, bug fixes, new requirements. Code that was quick to write but hard to change slows a team down every week, until simple features take months. Design is the set of decisions that keeps change cheap. This course uses Python for examples, but the ideas apply to Java, C#, Kotlin, C++ and other object-oriented languages.

## What good design buys

Martin Fowler's "design stamina hypothesis": without attention to design, progress is fast at first and then slows as the code becomes tangled; with good internal quality, the team keeps its speed. Good design isn't about beauty: it's about the **cost of the next change**.

Signs of design that's hard to change:

- **Rigidity**: one change forces changes in many places.
- **Fragility**: changing one thing breaks something unrelated.
- **Immobility**: you can't reuse a part without dragging everything else along.
- **Viscosity**: doing it the right way is harder than hacking it.

## Coupling and cohesion

- **Coupling**: how much modules depend on each other's details. **Low coupling** means you can change one without changing the others.
- **Cohesion**: how closely the things inside a module belong together. **High cohesion** means each class or module has one clear purpose.

Aim for **high cohesion, low coupling**.

```python
# Tightly coupled: the report knows the database's structure, the tax rule and the output format
class SalesReport:
    def __init__(self, rows): self.rows = rows      # rows straight from a SQL query: (id, amount, region_code)
    def render(self):
        total = 0
        for r in self.rows:
            amount = r[1] * (1.2 if r[2] in ("RU", "BY") else 1.0)   # VAT rule buried here
            total += amount
        return f"<h1>Total: {total:.2f}</h1>"         # HTML hard-coded

# Lower coupling, higher cohesion: each piece has one job and talks through simple interfaces
from dataclasses import dataclass

@dataclass(frozen=True)
class Sale:
    amount: float
    region: str

class VatPolicy:
    RATES = {"RU": 0.2, "BY": 0.2}
    def gross(self, sale: Sale) -> float:
        return sale.amount * (1 + self.RATES.get(sale.region, 0.0))

class SalesSummary:
    def __init__(self, vat: VatPolicy): self.vat = vat
    def total(self, sales: list[Sale]) -> float:
        return sum(self.vat.gross(s) for s in sales)

def as_text(total: float) -> str: return f"Total: {total:.2f}"
def as_html(total: float) -> str: return f"<h1>Total: {total:.2f}</h1>"

rows = [(1, 100.0, "RU"), (2, 50.0, "KZ"), (3, 200.0, "BY")]
print(SalesReport(rows).render())
sales = [Sale(amount, region) for _, amount, region in rows]
summary = SalesSummary(VatPolicy())
print(as_text(summary.total(sales)), "|", as_html(summary.total(sales)))
```

```text
<h1>Total: 410.00</h1>
Total: 410.00 | <h1>Total: 410.00</h1>
```

Both give the same answer today. But when the VAT rate changes, a new country is added, or the report must be sent as plain text, the second version changes in one obvious place each time, and each part can be tested alone.

## Design is a balance

Too little design produces tangles; too much produces layers of abstraction nobody needs ("speculative generality"). Good designers keep code **simple** and refactor as requirements become clear. Kent Beck's rules of simple design, in priority order: passes the tests, reveals intention, no duplication, fewest elements.

## Common mistakes

- **"We'll clean it up later"** without ever doing it.
- **Over-engineering** for imagined future needs.
- **God classes** that do everything.
- **Judging design by how clever it looks** rather than how easy it is to change.

## Try it

A class `OrderManager` validates orders, calculates prices with discounts, saves to the database, sends confirmation emails and writes logs. Which design problems do you expect, and how would you split it?

Possible answer: low cohesion (many reasons to change) and high coupling to the database, email and pricing rules, so changing the email template risks breaking pricing and nothing can be tested without a database. Split into `OrderValidator`, `PricingService` (with a discount policy), `OrderRepository`, `ConfirmationNotifier`, and a small `PlaceOrder` use case that coordinates them.

## Summary

- Design determines the cost of future change; poor design shows as rigidity, fragility, immobility and viscosity.
- Aim for high cohesion and low coupling: each part has one purpose and few dependencies on others' details.
- Balance simplicity against structure, and refactor as understanding grows.

## Key terms

- **Coupling:** The degree of dependence between modules.
- **Cohesion:** How strongly the parts of a module belong together.
- **God class:** A class that knows and does too much.
- **Speculative generality:** Abstractions built for needs that never arrive.
- **Internal quality:** How easy code is to understand and change.
