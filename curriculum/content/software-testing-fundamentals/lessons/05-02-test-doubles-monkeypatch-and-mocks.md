---
title: "Test doubles: monkeypatch and mocks"
module: 5
position: 2
minutes: 30
objectives:
  - Explain what test doubles are and when to use them
  - Replace input, environment variables and functions with monkeypatch
  - Check printed output with capsys
  - Use unittest.mock.Mock to check how code calls its collaborators
skills: [test-isolation-doubles, pytest-automation]
sources:
  - title: "pytest: How to monkeypatch/mock modules and environments"
    url: https://docs.pytest.org/en/stable/how-to/monkeypatch.html
  - title: "pytest: How to capture stdout/stderr output"
    url: https://docs.pytest.org/en/stable/how-to/capture-stdout-stderr.html
  - title: "Python docs: unittest.mock"
    url: https://docs.python.org/3/library/unittest.mock.html
  - title: "Martin Fowler: Mocks Aren't Stubs"
    url: https://martinfowler.com/articles/mocksArentStubs.html
---

## Why this matters

Real code talks to things that are hard to use in a test: a person typing, an online exchange-rate service, a payment provider, an email server. You can't wait for someone to type during an automated test, you don't want to charge a real card, and a test that fails whenever the internet is slow tells you nothing about your code.

The solution is to replace those parts **during the test** with simple stand-ins you control. These stand-ins are called **test doubles**, after stunt doubles in films.

## Kinds of test doubles

People use several names; the common ones (popularised by Gerard Meszaros and Martin Fowler) are:

| Double | What it does | Example |
| --- | --- | --- |
| **Stub** | Returns fixed answers | An exchange-rate function that always returns 90.5 |
| **Fake** | A simple working version | An in-memory list instead of a real database |
| **Mock** | Records how it was called, so the test can check | A payment object that remembers it was asked to charge 1200 |

The first rule: prefer designs that need no doubles. In lesson 5.1 you passed dates, paths and random generators in as parameters. That's the simplest double of all. When the code can't be changed easily, pytest's **monkeypatch** fixture and Python's **unittest.mock** module help.

## monkeypatch: temporary replacements

`monkeypatch` is a built-in fixture that changes things for the duration of **one test** and puts everything back afterwards, even if the test fails.

### Simulating typed input

```python
def choose_option():
    choice = input("Choose 1 or 2: ")
    if choice == "1":
        return "Option one"
    if choice == "2":
        return "Option two"
    return "Invalid"
```

```python
import pytest

from menu import choose_option


@pytest.mark.parametrize("typed, expected", [
    ("1", "Option one"), ("2", "Option two"), ("3", "Invalid"),
])
def test_choose_option(monkeypatch, typed, expected):
    monkeypatch.setattr("builtins.input", lambda prompt: typed)
    assert choose_option() == expected
```

```text
$ pytest -v
...
test_menu.py::test_choose_option[1-Option one] PASSED                    [ 33%]
test_menu.py::test_choose_option[2-Option two] PASSED                    [ 66%]
test_menu.py::test_choose_option[3-Invalid] PASSED                       [100%]
```

`monkeypatch.setattr("builtins.input", ...)` replaces the built-in `input` with a small function that ignores the prompt and returns the "typed" text. Without it, the test would stop and wait for keyboard input (pytest actually makes `input()` raise an error during tests, so the test would fail instead of hanging). Even better design: keep input in a thin outer function, and put the logic in a function that takes the choice as a parameter.

### Environment variables

```python
import os


def api_url():
    return os.environ.get("API_URL", "https://api.example.com")
```

```python
from config import api_url


def test_default_url(monkeypatch):
    monkeypatch.delenv("API_URL", raising=False)
    assert api_url() == "https://api.example.com"


def test_url_from_environment(monkeypatch):
    monkeypatch.setenv("API_URL", "http://localhost:8000")
    assert api_url() == "http://localhost:8000"
```

`delenv(..., raising=False)` removes the variable if it exists (and doesn't complain if it doesn't), so the first test passes even on a machine where `API_URL` happens to be set. Both changes are undone after each test.

### Replacing a function that uses the network (a stub)

```python
import json
import urllib.request


def fetch_rate(currency):
    """Ask an online service for the price of 1 unit of currency in rubles."""
    url = f"https://rates.example.com/latest?from={currency}&to=RUB"
    with urllib.request.urlopen(url, timeout=5) as response:
        return json.load(response)["rate"]


def to_rubles(amount, currency):
    if amount < 0:
        raise ValueError("amount must not be negative")
    return round(amount * fetch_rate(currency), 2)
```

We want to test the logic in `to_rubles`, not the online service. Replace `fetch_rate` in the `rates` module with a stub:

```python
import pytest

import rates


def test_to_rubles_uses_the_rate(monkeypatch):
    monkeypatch.setattr(rates, "fetch_rate", lambda currency: 90.5)
    assert rates.to_rubles(10, "USD") == 905.0


def test_negative_amount_is_refused(monkeypatch):
    monkeypatch.setattr(rates, "fetch_rate", lambda currency: 90.5)
    with pytest.raises(ValueError):
        rates.to_rubles(-1, "USD")
```

```text
$ pytest -q
..                                                                       [100%]
2 passed in 0.01s
```

No network was used (`rates.example.com` doesn't even exist), and the tests run in milliseconds with the same result every time.

**Patch where the name is looked up.** `to_rubles` finds `fetch_rate` in the `rates` module, so that's where you replace it: `monkeypatch.setattr(rates, "fetch_rate", ...)`. If another module did `from rates import fetch_rate`, it would have its own copy of the name, and you'd patch it in **that** module instead. This is the most common reason a patch "doesn't work".

## capsys: checking printed output

When a function's job is to print, use the built-in `capsys` fixture to capture what it printed:

```python
def print_report(scores):
    for name, score in scores.items():
        print(f"{name}: {score}")
    print(f"Average: {sum(scores.values()) / len(scores):.1f}")
```

```python
from report import print_report


def test_print_report(capsys):
    print_report({"Amir": 90, "Dina": 75})
    captured = capsys.readouterr()
    assert captured.out == "Amir: 90\nDina: 75\nAverage: 82.5\n"
```

`capsys.readouterr()` returns what was printed so far: `.out` for normal output and `.err` for error output.

## Mocks: checking how code calls its collaborators

Sometimes the important behaviour is a **call**: "placing an order charges the customer once and sends one email". `unittest.mock.Mock`, part of Python's standard library, creates objects that accept any call and **record** it:

```python
def place_order(order, payments, mailer):
    payment_id = payments.charge(order["customer"], order["total"])
    mailer.send(order["email"], f"Order paid, payment {payment_id}")
    return payment_id
```

```python
from unittest.mock import Mock

from orders import place_order


def test_place_order_charges_and_emails():
    payments = Mock()
    payments.charge.return_value = "PAY-1"
    mailer = Mock()
    order = {"customer": "C-7", "total": 1200, "email": "dina@example.com"}

    result = place_order(order, payments, mailer)

    assert result == "PAY-1"
    payments.charge.assert_called_once_with("C-7", 1200)
    mailer.send.assert_called_once_with("dina@example.com", "Order paid, payment PAY-1")
```

- `payments.charge.return_value = "PAY-1"` makes the mock's `charge` method return a value (stub behaviour).
- `assert_called_once_with(...)` checks the method was called **exactly once** with those arguments (mock behaviour).

Suppose a bug charges the customer twice. The mock catches it:

```text
E           AssertionError: Expected 'charge' to be called once. Called 2 times.
E           Calls: [call('C-7', 1200), call('C-7', 1200)].
```

(pytest prints a few more lines from inside `unittest.mock` above these; the `E` lines are the important part.)

Passing `payments` and `mailer` in as parameters is what made this easy. That design is called **dependency injection**, and it's the same idea as passing in dates and paths.

## Don't overdo it

Test doubles make tests fast and reliable, but every double is an assumption about how the real thing behaves. If the real rate service changes its reply format, a stubbed test still passes while the real program breaks. So:

- Use doubles at the **edges** of your system (network, payment, email, time, user input), not for your own simple functions.
- Check results rather than every internal call, unless the call **is** the behaviour (like charging a card).
- Keep a few **integration tests** that use the real thing, or a realistic copy of it (lesson 5.3).

## Common mistakes

- **Patching the wrong place.** Patch the name where the code under test looks it up.
- **Calling real services in unit tests.** Slow, flaky, and sometimes costly or dangerous (real emails, real payments).
- **Mocking everything.** Tests then check your mocks, not your code, and break whenever internals change.
- **Undoing patches by hand.** `monkeypatch` undoes changes automatically; don't assign to `builtins.input` yourself.

## Try it

`greet_user()` reads the `USER_NAME` environment variable and prints `Hello, <name>!`, or `Hello, guest!` if it isn't set. Write two tests using `monkeypatch` and `capsys`.

Possible answer:

```python
from greet import greet_user


def test_greets_named_user(monkeypatch, capsys):
    monkeypatch.setenv("USER_NAME", "Dina")
    greet_user()
    assert capsys.readouterr().out == "Hello, Dina!\n"


def test_greets_guest_when_not_set(monkeypatch, capsys):
    monkeypatch.delenv("USER_NAME", raising=False)
    greet_user()
    assert capsys.readouterr().out == "Hello, guest!\n"
```

## Summary

- Test doubles replace hard-to-test parts: stubs return fixed answers, fakes are simple working versions, mocks record calls.
- `monkeypatch` temporarily replaces functions, attributes and environment variables, and undoes everything after the test.
- `capsys` captures printed output.
- `unittest.mock.Mock` records calls; `assert_called_once_with` checks them.
- Patch names where they're looked up, double only the edges, and keep some tests with the real thing.

## Key terms

- **Test double:** Any object or function that stands in for a real one during a test.
- **Stub:** A double that returns fixed answers.
- **Mock:** A double that records calls so the test can check them.
- **monkeypatch:** A pytest fixture for temporary, automatically undone replacements.
- **Dependency injection:** Passing collaborators (services, dates, paths) into code instead of creating them inside it.
