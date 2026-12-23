---
title: Abstraction and interfaces
module: 1
position: 3
minutes: 30
objectives:
  - Design abstractions around behaviour
  - Use interfaces and abstract classes
  - Program to an interface
skills: [oo-modelling]
sources:
  - title: "Python docs: abc — abstract base classes"
    url: https://docs.python.org/3/library/abc.html
  - title: "Python docs: typing.Protocol"
    url: https://docs.python.org/3/library/typing.html#typing.Protocol
  - title: "Wikipedia: Abstraction (computer science)"
    url: https://en.wikipedia.org/wiki/Abstraction_(computer_science)
---

## Why this matters

An abstraction lets code use something without knowing how it works. A checkout that talks to "a payment gateway" rather than "the YooKassa HTTP API" can switch providers, run in tests with a fake, and support new methods without changing. Choosing the right abstractions is the heart of design.

## What makes a good abstraction

A good abstraction:

- is defined by **behaviour** the client needs ("charge this amount"), not by the implementation's details ("POST JSON to /v3/payments");
- is **small**: only what clients actually use;
- uses the **client's language** (domain terms);
- **hides** what is likely to change (provider, storage, format).

A **leaky abstraction** forces clients to know about hidden details (provider-specific error codes, SQL in method names).

## Interfaces and abstract classes

- An **interface** declares operations without implementation. Java, C# and Kotlin have `interface`; C++ uses pure virtual classes; Python has **abstract base classes** (`abc.ABC`) and **protocols** (structural typing).
- An **abstract class** may also hold shared code and state, but you can't instantiate it.

```python
from abc import ABC, abstractmethod
from dataclasses import dataclass
from decimal import Decimal
from typing import Protocol

@dataclass(frozen=True)
class PaymentResult:
    ok: bool
    reference: str = ""
    error: str = ""

class PaymentGateway(ABC):                          # nominal: implementations must inherit
    @abstractmethod
    def charge(self, amount: Decimal, card_token: str) -> PaymentResult: ...

class FakeGateway(PaymentGateway):                  # for tests and local development
    def __init__(self, fail_over: Decimal = Decimal("10000")):
        self.fail_over, self.charges = fail_over, []
    def charge(self, amount, card_token):
        if amount > self.fail_over:
            return PaymentResult(False, error="limit exceeded")
        self.charges.append(amount)
        return PaymentResult(True, reference=f"fake-{len(self.charges)}")

class Notifier(Protocol):                           # structural: anything with send() fits
    def send(self, to: str, text: str) -> None: ...

class ConsoleNotifier:                              # doesn't inherit from Notifier
    def send(self, to, text): print(f"to {to}: {text}")

def checkout(total: Decimal, card: str, email: str, gateway: PaymentGateway, notifier: Notifier) -> bool:
    result = gateway.charge(total, card)            # checkout knows only the abstractions
    notifier.send(email, f"paid {total}, ref {result.reference}" if result.ok else f"payment failed: {result.error}")
    return result.ok

gw = FakeGateway()
checkout(Decimal("2500"), "tok_1", "anna@example.com", gw, ConsoleNotifier())
checkout(Decimal("50000"), "tok_1", "anna@example.com", gw, ConsoleNotifier())
try:
    PaymentGateway()
except TypeError as e:
    print("TypeError:", e)
```

```text
to anna@example.com: paid 2500, ref fake-1
to anna@example.com: payment failed: limit exceeded
TypeError: Can't instantiate abstract class PaymentGateway without an implementation for abstract method 'charge'
```

## Program to an interface

"Program to an interface, not an implementation" (from the *Design Patterns* book): declare parameters and fields with the abstraction type, and choose the concrete class in one place (the composition root, lesson 3.3). Then:

- new implementations (another bank, SMS notifications) plug in without editing `checkout`;
- tests use fakes, with no network and no real money;
- the code reads in domain terms.

## Don't abstract everything

An interface with exactly one implementation that will never change adds indirection without benefit. Introduce abstractions at **boundaries** (external services, storage, time, randomness) and where **variation** really exists or is clearly coming. You can extract an interface later when a second need appears; good IDEs make that refactoring easy.

## Common mistakes

- **Interfaces that mirror one implementation** (`YooKassaGatewayInterface` with provider-specific methods).
- **Header interfaces** listing every method of a class rather than what clients need.
- **Leaky abstractions** returning provider-specific types or exceptions.
- **Abstracting stable details** (wrapping the standard library's string functions).
- **Type checks on implementations** (`if isinstance(gw, FakeGateway)`), defeating the abstraction.

## Try it

An application reads configuration from environment variables, calls `datetime.now()` throughout to check deadlines, and stores files on the local disk. Which abstractions would you introduce and why?

Possible answer: a `Clock` with `now()` (deterministic tests of deadlines), a `FileStorage` with `save(name, data)` and `open(name)` (local disk now, S3-compatible storage later, in-memory for tests), and a small typed `Settings` object read once at start-up (so code doesn't depend on environment variable names). Each hides something that varies or is hard to test.

## Summary

- Good abstractions describe the behaviour clients need in domain language and hide what's likely to change.
- Interfaces, abstract classes and protocols express abstractions; program to them and choose implementations in one place.
- Abstract at boundaries and real variation points, not everywhere.

## Key terms

- **Abstraction:** A simplified view exposing what clients need and hiding details.
- **Interface:** A set of operations without implementation.
- **Abstract class:** A class that can't be instantiated and may contain shared code.
- **Protocol:** A structural interface: anything with matching methods fits.
- **Leaky abstraction:** One that exposes hidden details to clients.
