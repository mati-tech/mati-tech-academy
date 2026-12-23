---
title: Single responsibility and open–closed
module: 3
position: 1
minutes: 30
objectives:
  - Split classes by reasons to change
  - Extend behaviour without modifying code
  - Avoid speculative generality
skills: [solid-design-principles]
sources:
  - title: "Robert C. Martin: The Single Responsibility Principle"
    url: https://blog.cleancoder.com/uncle-bob/2014/05/08/SingleReponsibilityPrinciple.html
  - title: "Wikipedia: SOLID"
    url: https://en.wikipedia.org/wiki/SOLID
  - title: "Wikipedia: Open–closed principle"
    url: https://en.wikipedia.org/wiki/Open%E2%80%93closed_principle
---

## Why this matters

**SOLID** is five principles collected by Robert C. Martin that describe how to keep object-oriented code easy to change. They're guidelines, not laws, but their violations are behind many painful codebases. This lesson covers the first two.

## Single responsibility principle (SRP)

"A module should have one, and only one, reason to change." Martin later phrased it as: a module should be responsible to **one actor** (one group of people who request changes).

An `Employee` class with `calculate_pay()` (used by finance), `report_hours()` (used by operations) and `save()` (owned by the database team) has three reasons to change. A change requested by finance can break the operations report if they share helper code.

Signs of SRP violations: classes named `Manager`, `Processor`, `Utils`; methods touching unrelated fields; many imports from unrelated areas; tests that need lots of unrelated setup.

SRP doesn't mean "one method per class": it means **group things that change together, separate things that change for different reasons** (cohesion again).

## Open–closed principle (OCP)

"Software entities should be open for extension but closed for modification." Add new behaviour by **adding code** (a new class, a new registered handler), not by editing tested code, at the points where variation is expected.

```python
from abc import ABC, abstractmethod
from dataclasses import dataclass

@dataclass
class Order:
    subtotal: float
    customer_tier: str
    coupon: str | None = None
    items: int = 1

class DiscountRule(ABC):
    @abstractmethod
    def discount(self, order: Order) -> float: ...

class TierDiscount(DiscountRule):
    RATES = {"gold": 0.10, "silver": 0.05}
    def discount(self, order): return order.subtotal * self.RATES.get(order.customer_tier, 0)

class CouponDiscount(DiscountRule):
    def __init__(self, codes: dict[str, float]): self.codes = codes
    def discount(self, order): return self.codes.get(order.coupon, 0.0)

class BulkDiscount(DiscountRule):                  # added later: a new class, no edits to the calculator
    def discount(self, order): return order.subtotal * 0.03 if order.items >= 10 else 0.0

class PriceCalculator:                             # closed for modification
    def __init__(self, rules: list[DiscountRule], max_share: float = 0.3):
        self.rules, self.max_share = rules, max_share
    def total(self, order: Order) -> float:
        d = min(sum(r.discount(order) for r in self.rules), order.subtotal * self.max_share)
        return round(order.subtotal - d, 2)

calc = PriceCalculator([TierDiscount(), CouponDiscount({"WINTER": 500.0})])
order = Order(subtotal=8000, customer_tier="gold", coupon="WINTER", items=12)
print("before bulk rule:", calc.total(order))
calc = PriceCalculator([TierDiscount(), CouponDiscount({"WINTER": 500.0}), BulkDiscount()])
print("with bulk rule:  ", calc.total(order))
print("cap applies:     ", calc.total(Order(subtotal=1000, customer_tier="gold", coupon="WINTER", items=12)))
```

```text
before bulk rule: 6700.0
with bulk rule:   6460.0
cap applies:      700.0
```

New discount types are new classes; the calculator and its tests don't change. Plug-in architectures, middleware pipelines and event handlers all apply OCP.

## Don't over-apply

You can't make code open to every possible change, and trying produces abstraction nobody needs. Apply OCP where change has **happened or is clearly coming** ("fool me once"): the first time you add a third discount type with an `elif`, extract the abstraction.

## Common mistakes

- **God classes** serving several actors.
- **Splitting too finely**, scattering one concept across many tiny classes.
- **Growing `if/elif` chains** for each new variant.
- **Plug-in frameworks** built before a second variant exists.

## Try it

A `ReportService` loads data from PostgreSQL, computes statistics, renders HTML and emails it every Monday. Finance now wants PDFs and operations wants a Telegram message. Apply SRP and OCP.

Possible answer: split into `SalesDataSource` (data access), `SalesStatistics` (calculations), `ReportRenderer` interface with `HtmlRenderer` and `PdfRenderer`, and `ReportDelivery` interface with `EmailDelivery` and `TelegramDelivery`; a small `WeeklyReport` job composes one source, one statistics object, a renderer and a delivery per audience. New formats and channels are new classes.

## Summary

- SRP: a module should have one reason to change, serving one actor; group what changes together.
- OCP: extend behaviour by adding code at expected variation points, not by editing tested code.
- Apply both pragmatically, when change has shown where flexibility is needed.

## Key terms

- **SOLID:** Five OO design principles (SRP, OCP, LSP, ISP, DIP).
- **Single responsibility principle:** One reason to change per module.
- **Open–closed principle:** Open for extension, closed for modification.
- **Actor:** A group of stakeholders who request changes to a module.
- **Extension point:** A place designed for adding behaviour.
