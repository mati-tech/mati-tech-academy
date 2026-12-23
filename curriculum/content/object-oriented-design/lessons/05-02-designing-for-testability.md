---
title: Designing for testability
module: 5
position: 2
minutes: 30
objectives:
  - Write code that's easy to unit test
  - Use test doubles appropriately
  - Let tests drive design
skills: [solid-design-principles]
sources:
  - title: "Martin Fowler: Mocks Aren't Stubs"
    url: https://martinfowler.com/articles/mocksArentStubs.html
  - title: "Martin Fowler: Test Pyramid"
    url: https://martinfowler.com/bliki/TestPyramid.html
  - title: "pytest documentation"
    url: https://docs.pytest.org/
---

## Why this matters

Code that is hard to test is usually hard to change, for the same reasons: hidden dependencies, global state, mixed responsibilities. Designing for testability isn't about tests for their own sake; it's a fast feedback signal about design quality. If a class needs a database, a network and today's date to test one rule, the design is telling you something.

## What makes code hard to test

| Obstacle | Design fix |
|---|---|
| Creating dependencies inside (`self.db = Postgres()`) | Inject them (lesson 3.3) |
| Global state and singletons | Pass state explicitly |
| Hidden time and randomness (`now()`, `random()`) | Inject a clock and a random source |
| Logic mixed with I/O | Separate pure calculations from side effects ("functional core, imperative shell") |
| Huge classes and long methods | Split responsibilities |
| Static calls to frameworks | Wrap them behind ports |

## Functional core, imperative shell

Put decisions in **pure functions or objects** (same input → same output, no side effects) and keep I/O in a thin outer layer. The core gets fast, exhaustive unit tests; the shell gets a few integration tests.

```python
from dataclasses import dataclass
from datetime import date

# Functional core: pure, easy to test exhaustively
@dataclass(frozen=True)
class Fine:
    days_late: int
    amount: int                  # in roubles

def library_fine(due: date, returned: date, per_day: int = 10, grace_days: int = 2, cap: int = 300) -> Fine:
    days_late = max(0, (returned - due).days)
    chargeable = max(0, days_late - grace_days)
    return Fine(days_late, min(chargeable * per_day, cap))

# Tests (pytest style) read as a specification
def test_on_time():         assert library_fine(date(2026, 12, 1), date(2026, 12, 1)) == Fine(0, 0)
def test_within_grace():    assert library_fine(date(2026, 12, 1), date(2026, 12, 3)).amount == 0
def test_charged_after():   assert library_fine(date(2026, 12, 1), date(2026, 12, 6)).amount == 30
def test_capped():          assert library_fine(date(2026, 11, 1), date(2026, 12, 31)).amount == 300
def test_early_return():    assert library_fine(date(2026, 12, 10), date(2026, 12, 1)) == Fine(0, 0)

tests = [test_on_time, test_within_grace, test_charged_after, test_capped, test_early_return]
for t in tests: t()
print(f"{len(tests)} tests passed")

# Imperative shell (not run here): loads loans, calls the core, saves fines, sends emails
# def charge_fines(repo, notifier, clock):
#     for loan in repo.returned_since(clock.today() - timedelta(days=1)):
#         fine = library_fine(loan.due, loan.returned)
#         if fine.amount: repo.add_fine(loan.member_id, fine); notifier.send(...)
```

```text
5 tests passed
```

## Test doubles

| Double | What it does | Use for |
|---|---|---|
| **Dummy** | Passed but never used | Filling parameters |
| **Stub** | Returns canned answers | Providing inputs ("the gateway declines") |
| **Fake** | Working lightweight implementation | In-memory repositories, fake clocks |
| **Spy** | Records calls for later checks | Checking a notification was sent |
| **Mock** | Pre-programmed expectations verified by the framework | Interaction-heavy boundaries |

Prefer **state-based** tests (check results) with fakes and stubs. Overuse of mocks couples tests to implementation details: the test breaks when you refactor, even if behaviour is unchanged. **Don't mock what you don't own**: wrap third-party APIs in adapters, mock the adapter port, and test the adapter itself with integration tests.

## The test pyramid and TDD

- Many fast **unit tests**, fewer **integration tests** (real database in a container, real HTTP between your services), very few slow **end-to-end tests**.
- **Test-driven development** (red → green → refactor): writing a failing test first forces you to design the interface from the caller's side and keeps units small and decoupled. Even without strict TDD, writing tests early gives the same design feedback.

## Common mistakes

- **Testing private methods** instead of behaviour through the public interface.
- **Mocking everything**, producing brittle tests that mirror the code.
- **Tests depending on time, order or network.**
- **Untested shell** with no integration tests at all.
- **Ignoring painful tests** instead of fixing the design that causes the pain.

## Try it

A function `send_birthday_greetings()` reads employees from a CSV file, checks whose birthday is today with `date.today()`, and sends emails with `smtplib`. Redesign it for testability.

Possible answer: a pure core `whose_birthday(employees, today) -> list[Employee]` (handling 29 February); ports `EmployeeSource` (CSV adapter) and `Greeter` (SMTP adapter); a use case `BirthdayGreetings(source, greeter, clock).run()`. Unit tests cover the core with many dates; use case tests use a fake source, a spy greeter and a fixed clock; one integration test checks the CSV adapter and one checks the SMTP adapter against a local test SMTP server.

## Summary

- Hard-to-test code signals design problems: hidden dependencies, global state, mixed I/O and logic.
- Separate a pure functional core from an imperative shell; inject time, randomness and infrastructure.
- Prefer fakes and stubs with state-based tests; don't mock what you don't own; keep a healthy test pyramid.

## Key terms

- **Testability:** How easily code can be verified by automated tests.
- **Functional core, imperative shell:** Pure logic inside, I/O outside.
- **Test double:** A stand-in for a real dependency in tests.
- **Fake:** A lightweight working implementation for tests.
- **Mock:** A double with expectations about interactions.
- **Test-driven development:** Writing a failing test before the code.
