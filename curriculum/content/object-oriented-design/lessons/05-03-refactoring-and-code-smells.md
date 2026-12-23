---
title: Refactoring and code smells
module: 5
position: 3
minutes: 30
objectives:
  - Recognise common code smells
  - Refactor safely in small steps
  - Pay down design debt
skills: [design-patterns-refactoring]
sources:
  - title: "Martin Fowler: Refactoring catalogue"
    url: https://refactoring.com/catalog/
  - title: "Refactoring.Guru: code smells"
    url: https://refactoring.guru/refactoring/smells
  - title: "Martin Fowler: Technical Debt Quadrant"
    url: https://martinfowler.com/bliki/TechnicalDebtQuadrant.html
---

## Why this matters

No design is right the first time: requirements change and understanding grows. **Refactoring**, changing the structure of code without changing its behaviour, is how good designs emerge and stay good. Done in small, tested steps, it's safe; done as a big rewrite, it's one of the riskiest things a team can do.

## Code smells

A **smell** is a surface sign that may indicate a deeper problem (Kent Beck and Martin Fowler):

| Smell | Typical refactoring |
|---|---|
| Long method | Extract function |
| Large class | Extract class |
| Long parameter list | Introduce parameter object, preserve whole object |
| Duplicated code | Extract function, pull up method |
| Primitive obsession | Replace primitive with value object |
| Switch on type | Replace conditional with polymorphism |
| Feature envy (method uses another class's data more than its own) | Move function |
| Data clumps (same fields always together) | Extract class |
| Shotgun surgery (one change touches many classes) | Move function, combine into class |
| Divergent change (one class changes for many reasons) | Split by responsibility |
| Message chains (`a.b().c().d()`) | Hide delegate |
| Comments explaining unclear code | Rename, extract function |

## Refactoring safely

1. Make sure **tests cover** the behaviour (add characterisation tests for legacy code: tests that record what it currently does).
2. Take **small steps**, running tests after each.
3. Use **automated IDE refactorings** (rename, extract, move, inline) where possible.
4. **Commit often**; keep refactoring separate from behaviour changes in commits and reviews.
5. Don't mix refactoring with adding features in the same step ("make the change easy, then make the easy change", Kent Beck).

```python
# Before: long function, primitive data, duplicated rules, magic numbers
def invoice_text(customer, items):
    total = 0
    for it in items:
        if it[2] == "book": total += it[1] * it[3] * 0.9
        else: total += it[1] * it[3]
    if customer[1] == "gold": total = total * 0.95
    return customer[0] + ": " + str(round(total, 2))

# After a few small steps: named concepts, one place per rule
from dataclasses import dataclass

BOOK_DISCOUNT, GOLD_DISCOUNT = 0.10, 0.05

@dataclass(frozen=True)
class Customer:
    name: str
    tier: str

@dataclass(frozen=True)
class Item:
    sku: str
    price: float
    category: str
    qty: int
    def line_total(self) -> float:                       # extract function + move to the data it uses
        discount = BOOK_DISCOUNT if self.category == "book" else 0.0
        return self.price * self.qty * (1 - discount)

def invoice_total(customer: Customer, items: list[Item]) -> float:
    subtotal = sum(i.line_total() for i in items)
    return subtotal * (1 - GOLD_DISCOUNT) if customer.tier == "gold" else subtotal

def invoice_text_v2(customer: Customer, items: list[Item]) -> str:
    return f"{customer.name}: {round(invoice_total(customer, items), 2)}"

# Characterisation check: old and new must agree before we delete the old code
cases = [(("Anna", "gold"), [("B1", 650.0, "book", 2), ("P3", 45.5, "pen", 3)]),
         (("Ivan", "basic"), [("B2", 990.0, "book", 1)]),
         (("Olga", "gold"), [])]
for cust, rows in cases:
    old = invoice_text(cust, rows)
    new = invoice_text_v2(Customer(*cust), [Item(*r) for r in rows])
    print(f"{old:16} == {new:16} {old == new}")
```

```text
Anna: 1241.17    == Anna: 1241.17    True
Ivan: 891.0      == Ivan: 891.0      True
Olga: 0.0        == Olga: 0.0        True
```

## Technical debt

**Technical debt** is the extra cost of change caused by design shortcuts. Like financial debt, some is deliberate and sensible (ship a prototype to learn), but it accrues interest. Martin Fowler's quadrant distinguishes reckless vs prudent and deliberate vs inadvertent debt. Practical approaches:

- **Boy Scout rule**: leave code a little cleaner than you found it.
- Refactor **where you're working**, especially before adding a feature to messy code.
- Make large debts **visible** (issues, notes in architecture decision records) and plan them.
- For legacy systems, the **strangler fig** pattern replaces parts gradually rather than in a big rewrite.

## Common mistakes

- **Refactoring without tests.**
- **Big-bang rewrites** that take a year and lose behaviour.
- **Mixing refactoring and feature changes** in one commit.
- **Refactoring code nobody will change again** while hot spots stay messy.
- **Treating every smell as a must-fix**: smells are hints.

## Try it

Name the smells and refactorings: `def create_user(first, last, email, phone, street, city, zip, country, is_admin, send_welcome)` with 80 lines that validate, save, and send email.

Possible answer: long parameter list and data clumps (address fields; name fields) → introduce `Address` and `PersonName` value objects (or a `NewUser` parameter object); flag arguments (`is_admin`, `send_welcome`) → separate functions or explicit options; long method with several responsibilities → extract `validate`, `save` and `send_welcome_email`, then move email sending to a notifier injected into a `RegisterUser` use case.

## Summary

- Code smells hint at design problems; each has typical refactorings.
- Refactor in small, tested, committed steps, separate from behaviour changes, using IDE automation.
- Manage technical debt deliberately: clean as you go, make large debts visible, and replace legacy gradually.

## Key terms

- **Refactoring:** Changing structure without changing behaviour.
- **Code smell:** A surface indication of a possible design problem.
- **Characterisation test:** A test capturing current behaviour of legacy code.
- **Technical debt:** Extra future cost caused by design shortcuts.
- **Strangler fig:** Gradually replacing a legacy system piece by piece.
