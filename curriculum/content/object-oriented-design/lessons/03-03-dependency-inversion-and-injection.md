---
title: Dependency inversion and injection
module: 3
position: 3
minutes: 30
objectives:
  - Depend on abstractions
  - Inject dependencies
  - Structure layers with ports and adapters
skills: [solid-design-principles]
sources:
  - title: "Wikipedia: Dependency inversion principle"
    url: https://en.wikipedia.org/wiki/Dependency_inversion_principle
  - title: "Martin Fowler: Inversion of Control Containers and the Dependency Injection pattern"
    url: https://martinfowler.com/articles/injection.html
  - title: "Alistair Cockburn: Hexagonal architecture"
    url: https://alistair.cockburn.us/hexagonal-architecture/
---

## Why this matters

If business rules call the database driver, the HTTP client and the clock directly, they can't be tested without those things, and swapping any of them means editing the rules. **Dependency inversion** flips the arrows so that the important code (policies) doesn't depend on details (infrastructure).

## The dependency inversion principle (DIP)

1. High-level modules should not depend on low-level modules; both should depend on **abstractions**.
2. Abstractions should not depend on details; details should depend on abstractions.

The trick is **ownership**: the high-level module defines the interface it needs (`OrderRepository`, `PaymentGateway`), and infrastructure **implements** it. Source-code dependencies now point from infrastructure towards the domain, against the flow of control.

```text
Without DIP:   PlaceOrder ──► PostgresOrderTable ──► psycopg
With DIP:      PlaceOrder ──► OrderRepository (interface, owned by the domain)
                                   ▲
               PostgresOrderRepository ──► psycopg
```

## Dependency injection (DI)

**Dependency injection** is how objects get their dependencies: passed in from outside (usually the constructor) instead of created inside.

```python
from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone
from typing import Protocol

class Clock(Protocol):
    def now(self) -> datetime: ...

class LoanRepository(Protocol):
    def overdue(self, as_of: datetime) -> list["Loan"]: ...

class Notifier(Protocol):
    def send(self, to: str, text: str) -> None: ...

@dataclass
class Loan:
    member_email: str
    title: str
    due: datetime

class RemindOverdueLoans:                                   # high-level policy: no I/O details
    def __init__(self, loans: LoanRepository, notifier: Notifier, clock: Clock):
        self.loans, self.notifier, self.clock = loans, notifier, clock
    def run(self) -> int:
        now = self.clock.now()
        overdue = self.loans.overdue(now)
        for loan in overdue:
            days = (now - loan.due).days
            self.notifier.send(loan.member_email, f"'{loan.title}' is {days} day(s) overdue")
        return len(overdue)

# Test doubles: no database, no email server, no real time
class FixedClock:
    def __init__(self, t): self.t = t
    def now(self): return self.t

@dataclass
class InMemoryLoans:
    items: list[Loan] = field(default_factory=list)
    def overdue(self, as_of): return [l for l in self.items if l.due < as_of]

class RecordingNotifier:
    def __init__(self): self.sent = []
    def send(self, to, text): self.sent.append((to, text))

t0 = datetime(2026, 12, 1, 12, tzinfo=timezone.utc)
repo = InMemoryLoans([Loan("anna@example.com", "Dead Souls", t0 - timedelta(days=3)),
                      Loan("ivan@example.com", "Fathers and Sons", t0 + timedelta(days=5))])
notifier = RecordingNotifier()
count = RemindOverdueLoans(repo, notifier, FixedClock(t0)).run()
assert count == 1 and notifier.sent == [("anna@example.com", "'Dead Souls' is 3 day(s) overdue")]
print("reminders sent:", count, notifier.sent)
```

```text
reminders sent: 1 [('anna@example.com', "'Dead Souls' is 3 day(s) overdue")]
```

In production, a **composition root** (the `main` function, app factory or framework startup) creates the real implementations (`PostgresLoans`, `SmtpNotifier`, `SystemClock`) and wires them together, the only place that knows all concrete classes.

DI containers (Spring, ASP.NET Core's built-in container, Dagger and Hilt, Koin, Python's `dependency-injector`) automate wiring in large apps; in small ones, wiring by hand is clearer.

## Ports and adapters

**Hexagonal architecture** (ports and adapters) applies DIP at the application level: the domain and use cases are in the centre; **ports** are the interfaces it defines (inbound: use cases; outbound: repositories, gateways); **adapters** implement them for specific technologies (REST controllers, PostgreSQL, Kafka, SMTP). The centre can be tested completely without infrastructure. Clean architecture and onion architecture are variations on the same idea (covered in Software Architecture).

## Common mistakes

- **`new` inside business logic** (`self.db = PostgresDb()` in a constructor).
- **Service locator** (`Registry.get("db")`) hiding dependencies instead of declaring them.
- **Interfaces owned by infrastructure** (the domain importing `psycopg` types through the "abstraction").
- **Constructors with ten dependencies**: a sign the class does too much (SRP).
- **DI containers in tiny programs** where manual wiring is simpler.

## Try it

A `SubscriptionRenewer` calls `stripe.Charge.create(...)`, `datetime.now()` and `smtplib.SMTP(...)` directly. Refactor it.

Possible answer: define `PaymentGateway`, `Clock` and `Notifier` interfaces in the subscription module; inject them through the constructor; implement `StripeGateway`, `SystemClock` and `SmtpNotifier` adapters; wire them in the composition root; and test the renewer with fakes covering successful renewal, declined card and grace period expiry, all with a fixed clock.

## Summary

- DIP: policies and details both depend on abstractions, which the policy side owns.
- Dependency injection passes collaborators in from outside; a composition root wires real implementations.
- Ports and adapters apply this to whole applications, keeping the core testable without infrastructure.

## Key terms

- **Dependency inversion principle:** Depend on abstractions; details depend on abstractions too.
- **Dependency injection:** Supplying an object's dependencies from outside.
- **Composition root:** The single place where the object graph is built.
- **Port:** An interface defined by the application core.
- **Adapter:** An implementation of a port for a specific technology.
- **Service locator:** A global registry for dependencies, usually an anti-pattern.
