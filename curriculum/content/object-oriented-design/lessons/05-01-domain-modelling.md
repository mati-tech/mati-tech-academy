---
title: Domain modelling
module: 5
position: 1
minutes: 30
objectives:
  - Model entities and value objects
  - Design aggregates that protect invariants
  - Use ubiquitous language
skills: [oo-modelling]
sources:
  - title: "Martin Fowler: Domain-Driven Design"
    url: https://martinfowler.com/bliki/DomainDrivenDesign.html
  - title: "Martin Fowler: Value Object"
    url: https://martinfowler.com/bliki/ValueObject.html
  - title: "Martin Fowler: DDD Aggregate"
    url: https://martinfowler.com/bliki/DDD_Aggregate.html
---

## Why this matters

The hardest part of most business software isn't technology, it's the **domain**: the rules of insurance, logistics, banking or education. **Domain-driven design** (DDD, Eric Evans, 2003) offers tactical patterns for modelling domains in code so the rules are explicit, protected and expressed in the language experts use.

## Ubiquitous language

Developers and domain experts agree on terms and use them **everywhere**: in conversation, documents, class names, method names and tests. If experts say "a student *enrols* in a *course run*", the code has `CourseRun.enrol(student)`, not `insertUserCourseRow()`. Different parts of a large system may use the same word differently ("account" in billing versus identity): DDD calls each consistent area a **bounded context**.

## Value objects and entities

- A **value object** is defined by its values, has no identity and is **immutable**: money, an email address, a date range, coordinates. Two `Money(100, "RUB")` objects are equal. Value objects validate themselves and carry behaviour (adding money, checking overlap of ranges).
- An **entity** has an **identity** that persists while its attributes change: a student, an order, an account.

```python
from __future__ import annotations
from dataclasses import dataclass, field
from decimal import Decimal
from uuid import UUID, uuid4

@dataclass(frozen=True)
class Money:                                               # value object
    amount: Decimal
    currency: str
    def __post_init__(self):
        if self.amount < 0: raise ValueError("money can't be negative")
        if len(self.currency) != 3: raise ValueError("ISO 4217 code expected")
    def __add__(self, other: Money) -> Money:
        if other.currency != self.currency: raise ValueError(f"can't add {self.currency} and {other.currency}")
        return Money(self.amount + other.amount, self.currency)
    def times(self, n: int) -> Money: return Money(self.amount * n, self.currency)
    def __str__(self): return f"{self.amount:.2f} {self.currency}"

@dataclass
class OrderLine:
    sku: str
    unit_price: Money
    qty: int

class OrderAlreadyPaid(Exception): ...

@dataclass
class Order:                                               # entity and aggregate root
    currency: str
    id: UUID = field(default_factory=uuid4)
    _lines: list[OrderLine] = field(default_factory=list)
    paid: bool = False
    MAX_LINES = 20

    def add(self, sku: str, unit_price: Money, qty: int = 1) -> None:
        if self.paid: raise OrderAlreadyPaid("can't change a paid order")
        if qty <= 0: raise ValueError("quantity must be positive")
        if unit_price.currency != self.currency: raise ValueError("currency mismatch")
        for line in self._lines:
            if line.sku == sku:
                line.qty += qty; return
        if len(self._lines) >= self.MAX_LINES: raise ValueError("too many lines")
        self._lines.append(OrderLine(sku, unit_price, qty))

    def total(self) -> Money:
        total = Money(Decimal("0"), self.currency)
        for line in self._lines: total = total + line.unit_price.times(line.qty)
        return total

    def mark_paid(self) -> None: self.paid = True

print(Money(Decimal("100"), "RUB") == Money(Decimal("100"), "RUB"), "(value objects compare by value)")
o = Order("RUB")
o.add("BOOK-1", Money(Decimal("650"), "RUB"), 2)
o.add("PEN-3", Money(Decimal("45.50"), "RUB"), 3)
o.add("BOOK-1", Money(Decimal("650"), "RUB"))
print("total:", o.total(), "| lines:", [(l.sku, l.qty) for l in o._lines])
o.mark_paid()
for attempt in [lambda: o.add("PEN-3", Money(Decimal("45.50"), "RUB")),
                lambda: Money(Decimal("5"), "RUB") + Money(Decimal("5"), "USD")]:
    try: attempt()
    except Exception as e: print(type(e).__name__ + ":", e)
```

```text
True (value objects compare by value)
total: 2086.50 RUB | lines: [('BOOK-1', 3), ('PEN-3', 3)]
OrderAlreadyPaid: can't change a paid order
ValueError: can't add RUB and USD
```

## Aggregates

An **aggregate** is a cluster of objects treated as one unit for changes, with a **root** entity (here `Order`) through which all changes go. Rules:

- The root enforces the aggregate's **invariants** (total consistent, no changes after payment, max lines).
- Outside code holds references only to the root (by ID across aggregates: an `Order` stores `customer_id`, not a `Customer` object).
- One transaction usually changes **one aggregate**; consistency between aggregates is eventual, often through **domain events** (`OrderPaid` → reserve stock).
- Keep aggregates **small**: large aggregates cause locking conflicts and slow loading.

## Other building blocks

- **Repositories** load and save aggregates (one per aggregate root), hiding storage.
- **Domain services** hold domain logic that doesn't belong to one entity (transferring money between two accounts).
- **Domain events** record something meaningful that happened.
- **Factories** create complex aggregates.

## Common mistakes

- **Primitive obsession**: strings and floats for money, emails and IDs, with validation scattered.
- **Anaemic entities** with all rules in services.
- **Huge aggregates** (a `Customer` containing all orders ever).
- **Object references across aggregates**, so loading one loads the database.
- **Technical names** instead of domain language.

## Try it

Model a course enrolment: a course run has a capacity and start date; students enrol and can cancel up to a deadline; a waitlist fills freed places. Identify value objects, entities and aggregates, and an invariant.

Possible answer: value objects: `DateRange`, `Capacity`, `StudentId`. Entities: `CourseRun` (aggregate root), `Enrolment` (inside the aggregate). The aggregate holds enrolments and the waitlist, referencing students by ID. Invariants: active enrolments ≤ capacity; no enrolment after start; cancellation only before the deadline; when a place frees, the first waitlisted student is enrolled (raising an `EnrolmentConfirmed` event for notifications).

## Summary

- Use a ubiquitous language shared with domain experts, within bounded contexts.
- Value objects are immutable and compared by value; entities have identity; aggregates group objects behind a root that enforces invariants.
- Keep aggregates small, reference others by ID, and use repositories, domain services and events around them.

## Key terms

- **Domain-driven design:** Designing software around a rich model of the business domain.
- **Ubiquitous language:** Shared terminology used by experts and code.
- **Bounded context:** A boundary within which a model and language are consistent.
- **Value object:** An immutable object defined by its values.
- **Entity:** An object with a persistent identity.
- **Aggregate:** A consistency boundary with a root entity.
- **Primitive obsession:** Using primitives instead of small domain types.
