---
title: Objects, classes and encapsulation
module: 1
position: 2
minutes: 30
objectives:
  - Model state and behaviour with classes
  - Protect invariants with encapsulation
  - "Tell, don't ask"
skills: [oo-modelling]
sources:
  - title: "Python docs: classes"
    url: https://docs.python.org/3/tutorial/classes.html
  - title: "Martin Fowler: Tell, Don't Ask"
    url: https://martinfowler.com/bliki/TellDontAsk.html
  - title: "Martin Fowler: Anemic domain model"
    url: https://martinfowler.com/bliki/AnemicDomainModel.html
---

## Why this matters

An object bundles **data** with the **behaviour** that keeps that data valid. When any code anywhere can change an object's fields, rules get broken in places nobody thought to check: a balance goes negative, an order is shipped before it's paid. **Encapsulation** puts the rules next to the data, so they're enforced in one place.

## Objects and invariants

A class defines state (attributes) and behaviour (methods). An **invariant** is a rule that must always hold for a valid object: "balance is never negative", "an order's total equals the sum of its lines", "a meeting's end is after its start". The object's methods are responsible for keeping invariants true.

```python
from decimal import Decimal

class InsufficientFunds(Exception): ...

class Account:
    def __init__(self, owner: str, opening: Decimal = Decimal("0")):
        if opening < 0:
            raise ValueError("opening balance can't be negative")
        self._owner = owner
        self._balance = opening
        self._history: list[tuple[str, Decimal]] = []

    @property
    def balance(self) -> Decimal:                 # read-only from outside
        return self._balance

    def deposit(self, amount: Decimal) -> None:
        if amount <= 0:
            raise ValueError("deposit must be positive")
        self._balance += amount
        self._history.append(("deposit", amount))

    def withdraw(self, amount: Decimal) -> None:
        if amount <= 0:
            raise ValueError("withdrawal must be positive")
        if amount > self._balance:
            raise InsufficientFunds(f"balance {self._balance}, requested {amount}")
        self._balance -= amount
        self._history.append(("withdraw", amount))

    def statement(self) -> list[tuple[str, Decimal]]:
        return list(self._history)                 # a copy, so callers can't edit history

acc = Account("anna", Decimal("100"))
acc.deposit(Decimal("50"))
try:
    acc.withdraw(Decimal("500"))
except InsufficientFunds as e:
    print("refused:", e)
acc.withdraw(Decimal("30"))
print("balance:", acc.balance, "| statement:", acc.statement())
try:
    acc.balance = Decimal("1000000")
except AttributeError as e:
    print("can't set balance directly:", e)
```

```text
refused: balance 150, requested 500
balance: 120 | statement: [('deposit', Decimal('50')), ('withdraw', Decimal('30'))]
can't set balance directly: property 'balance' of 'Account' object has no setter
```

The only ways to change the balance go through methods that check the rules. Python marks internal attributes with a leading underscore (a convention, not enforcement); Java, C# and Kotlin use `private`. Either way, the **public interface** is the small set of methods others should use.

## Tell, don't ask

Instead of **asking** an object for its data and making decisions outside it, **tell** it what to do and let it decide:

```text
# Asking: rules leak into callers, and every caller must repeat them
if account.balance >= amount:
    account.balance -= amount

# Telling: the rule lives in one place
account.withdraw(amount)
```

When behaviour lives in services and objects are just bags of getters and setters, the result is an **anaemic domain model**: rules scattered across the code, duplicated and easy to bypass.

## Designing a class

- Start from **responsibilities** ("what must this object know and do?") rather than fields.
- Keep the public interface **small** and meaningful (`withdraw`, not `set_balance`).
- Validate in the constructor so invalid objects can't exist.
- Return copies or immutable views of internal collections.
- Prefer **immutable value objects** (lesson 5.1) for things like money, dates and addresses.

## Common mistakes

- **Public setters for everything**, so invariants can be broken anywhere.
- **Getters that expose mutable internals** (returning the actual list).
- **Validation only in the UI** or API layer.
- **Anaemic classes** with all logic in "manager" services.
- **Floats for money** (use `Decimal` or integer minor units).

## Try it

Design a `Meeting` class with start time, end time and a list of attendees. Which invariants should it protect, and which methods would you offer?

Possible answer: invariants: end is after start; attendees are unique; maximum attendee count respected. Methods: `reschedule(start, end)` that validates the order, `invite(person)` that rejects duplicates and capacity overflow, `cancel()`, and read-only properties for times and a copy of the attendee list.

## Summary

- Objects bundle data with the behaviour that keeps it valid; invariants are the rules they guarantee.
- Encapsulation hides internal state behind a small public interface that enforces rules in one place.
- Tell objects what to do instead of pulling their data out; avoid anaemic models and exposed internals.

## Key terms

- **Class:** A definition of state and behaviour for a kind of object.
- **Encapsulation:** Hiding internal state behind a controlled interface.
- **Invariant:** A condition that must always hold for an object.
- **Public interface:** The methods and properties others are meant to use.
- **Tell, don't ask:** Asking objects to act rather than querying their data to act outside.
- **Anaemic domain model:** Objects with data but no behaviour.
