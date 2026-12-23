---
title: Contracts and error handling
module: 6
position: 1
minutes: 30
objectives:
  - Specify preconditions, postconditions and invariants
  - Design exception hierarchies
  - Fail fast at boundaries
skills: [oo-modelling]
sources:
  - title: "Wikipedia: Design by contract"
    url: https://en.wikipedia.org/wiki/Design_by_contract
  - title: "Python docs: errors and exceptions"
    url: https://docs.python.org/3/tutorial/errors.html
  - title: "Alexis King: Parse, don't validate"
    url: https://lexi-lambda.github.io/blog/2019/11/05/parse-don-t-validate/
---

## Why this matters

Every method makes promises and has expectations. When those are implicit, callers guess, errors surface far from their cause, and failures are handled inconsistently (some code returns `None`, some returns `-1`, some throws, some logs and continues). Explicit **contracts** and a deliberate error-handling design make failures predictable and debugging fast.

## Design by contract

Bertrand Meyer's **design by contract** (from the Eiffel language) specifies:

- **Preconditions**: what must be true before a call (the caller's obligation): `amount > 0`.
- **Postconditions**: what the method guarantees afterwards: `balance == old balance − amount`.
- **Invariants**: what is always true of the object (lesson 1.2).

Most languages express contracts with checks at the start of methods, type systems, assertions in tests and documentation. LSP (lesson 3.2) is about subtypes keeping these contracts.

## Parse, don't validate

Instead of checking raw input in many places, convert it **once** at the boundary into types that can only hold valid values (value objects). After that, the type proves validity, and inner code doesn't re-check.

```python
from dataclasses import dataclass
import re

class DomainError(Exception):
    """Base for errors the caller can act on."""
class ValidationError(DomainError):
    def __init__(self, field, message): super().__init__(f"{field}: {message}"); self.field = field
class NotFound(DomainError): ...
class Conflict(DomainError): ...

@dataclass(frozen=True)
class Email:
    value: str
    @classmethod
    def parse(cls, raw: str) -> "Email":
        v = raw.strip().lower()
        if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[a-z]{2,}", v):
            raise ValidationError("email", f"{raw!r} is not a valid address")
        return cls(v)

class Users:
    def __init__(self): self._by_email: dict[Email, str] = {}
    def register(self, email: Email, name: str) -> str:        # receives an Email, so no re-validation
        if email in self._by_email: raise Conflict(f"{email.value} already registered")
        self._by_email[email] = name
        return f"user:{len(self._by_email)}"
    def find(self, email: Email) -> str:
        try: return self._by_email[email]
        except KeyError: raise NotFound(email.value) from None

def handle_register(payload: dict, users: Users) -> tuple[int, str]:    # boundary: maps errors to responses
    try:
        email = Email.parse(payload.get("email", ""))
        return 201, users.register(email, payload.get("name", ""))
    except ValidationError as e: return 422, str(e)
    except Conflict as e: return 409, str(e)
    # anything else is a bug: let it propagate to the framework's 500 handler and logs

users = Users()
for p in [{"email": " Anna@Example.com ", "name": "Anna"}, {"email": "anna@example.com"}, {"email": "not-an-email"}]:
    print(handle_register(p, users))
try:
    users.find(Email.parse("boris@example.com"))
except NotFound as e:
    print("NotFound:", e)
```

```text
(201, 'user:1')
(409, 'anna@example.com already registered')
(422, "email: 'not-an-email' is not a valid address")
NotFound: boris@example.com
```

## Designing error handling

- **Exceptions for exceptional or contract-violating situations**; return values (`Optional`, result types) for expected outcomes like "not found" where the caller must decide. Kotlin and Rust favour result types; Python, Java and C# use exceptions widely. Be consistent within a codebase.
- A small **exception hierarchy** per domain (`DomainError` → `ValidationError`, `NotFound`, `Conflict`) lets boundaries map errors to HTTP status codes or UI messages in one place.
- **Fail fast**: detect invalid states as early as possible, close to the cause.
- **Translate** low-level exceptions at layer boundaries (a database `UniqueViolation` becomes `Conflict`) and keep the cause (`raise ... from e`).
- **Don't swallow** exceptions (`except: pass`); catch only what you can handle.
- Clean up with `with` statements, `try/finally`, `using` (C#), try-with-resources (Java).

## Common mistakes

- **Catch-all handlers** that hide bugs.
- **Returning `None` or `-1`** for errors that callers forget to check.
- **Validation duplicated** at every layer, or missing at the boundary.
- **Leaking infrastructure exceptions** (`psycopg.errors...`) into the domain or UI.
- **Using exceptions for normal control flow** in hot loops.

## Try it

A `transfer(from_id, to_id, amount)` service can fail because the amount is invalid, an account doesn't exist, funds are insufficient, the accounts are the same, or the database is down. How should each be handled?

Possible answer: parse `amount` into a `Money` value object at the boundary (ValidationError → 422); same account is a precondition violation (ValidationError); missing account → NotFound (404); insufficient funds → a domain error such as `InsufficientFunds` (409 or a clear UI message), raised by the account aggregate; database down → let the infrastructure exception propagate (or translate to a retryable `ServiceUnavailable`), logged with the cause, returning 503 with retry advice.

## Summary

- Contracts make expectations explicit: preconditions, postconditions and invariants.
- Parse input once at boundaries into valid types; fail fast close to the cause.
- Use a small, consistent error design: domain exception hierarchies, translation at boundaries, no swallowing.

## Key terms

- **Design by contract:** Specifying preconditions, postconditions and invariants.
- **Precondition:** What must hold before a call.
- **Postcondition:** What a call guarantees afterwards.
- **Fail fast:** Detecting and reporting errors as early as possible.
- **Exception translation:** Converting low-level exceptions into domain ones at boundaries.
- **Parse, don't validate:** Turning input into types that guarantee validity.
