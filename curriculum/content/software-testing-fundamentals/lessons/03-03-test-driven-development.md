---
title: Test-driven development
module: 3
position: 3
minutes: 25
objectives:
  - Describe the red, green, refactor cycle
  - Build a small function test-first in small steps
  - Refactor safely with tests as a safety net
  - Explain when test-driven development helps and when it's harder
skills: [test-design, pytest-automation]
sources:
  - title: "Martin Fowler: Test Driven Development"
    url: https://martinfowler.com/bliki/TestDrivenDevelopment.html
  - title: "pytest: Get started"
    url: https://docs.pytest.org/en/stable/getting-started.html
---

## Why this matters

So far you've written tests for code that already exists. **Test-driven development** (TDD) turns that around: you write a failing test first, then just enough code to make it pass, then clean up. Kent Beck developed the approach in the late 1990s as part of Extreme Programming, and many teams use it today.

TDD isn't required to test well. But practising it teaches valuable habits: thinking about behaviour before implementation, working in small safe steps, and never writing a line of code that no test needs.

## The cycle: red, green, refactor

1. **Red:** write a test for the next small piece of behaviour. Run it and **watch it fail**. (Test runners often show failures in red.)
2. **Green:** write the **simplest** code that makes the test pass. Run all the tests.
3. **Refactor:** improve the code's structure (names, duplication, clarity) without changing what it does. Run the tests again; they must stay green.

Then pick the next behaviour and repeat. Martin Fowler suggests starting by writing a short **list of test cases** you expect to need, then working through it one at a time. He also warns that the most common way to get TDD wrong is to skip the refactoring step.

## A worked example: a password checker

The rule: a password is strong if it has **at least 8 characters and at least one digit**. Test list:

- a short password is weak
- a long password with a digit is strong
- a long password without a digit is weak

### Cycle 1

**Red.** `test_password.py`:

```python
from password import is_strong


def test_short_password_is_weak():
    assert is_strong("abc1") is False
```

`password.py` needs to exist so the import works, so start with an empty function:

```python
def is_strong(password):
    pass
```

```text
$ pytest -q
F                                                                        [100%]
...
E       AssertionError: assert None is False
E        +  where None = is_strong('abc1')
...
1 failed in 0.01s
```

Red, for the right reason: the function returns `None`.

**Green.** The simplest code that passes:

```python
def is_strong(password):
    return False
```

```text
$ pytest -q
.                                                                        [100%]
1 passed in 0.00s
```

Returning `False` for everything looks like cheating, and that's deliberate. It shows the current tests don't yet demand more. The next test will force real logic.

### Cycle 2

**Red.** Add:

```python
def test_long_password_with_digit_is_strong():
    assert is_strong("sunflower7") is True
```

```text
$ pytest -q
.F                                                                       [100%]
...
E       AssertionError: assert False is True
E        +  where False = is_strong('sunflower7')
...
1 failed, 1 passed in 0.01s
```

**Green.**

```python
def is_strong(password):
    return len(password) >= 8
```

```text
$ pytest -q
..                                                                       [100%]
2 passed in 0.00s
```

### Cycle 3

**Red.** The digit rule isn't implemented yet, so this test should fail:

```python
def test_long_password_without_digit_is_weak():
    assert is_strong("sunflowers") is False
```

```text
$ pytest -q
..F                                                                      [100%]
...
E       AssertionError: assert True is False
E        +  where True = is_strong('sunflowers')
...
1 failed, 2 passed in 0.01s
```

**Green.**

```python
def is_strong(password):
    return len(password) >= 8 and any(ch.isdigit() for ch in password)
```

```text
$ pytest -q
...                                                                      [100%]
3 passed in 0.00s
```

**Refactor.** The logic works, but the rule is hidden in one dense line, and 8 is a "magic number". Give things names:

```python
MIN_LENGTH = 8


def has_digit(text):
    return any(ch.isdigit() for ch in text)


def is_strong(password):
    """A strong password has at least MIN_LENGTH characters and a digit."""
    return len(password) >= MIN_LENGTH and has_digit(password)
```

```text
$ pytest -q
...                                                                      [100%]
3 passed in 0.00s
```

Still green, so the refactoring didn't change behaviour. That's what makes refactoring safe: the tests tell you immediately if you broke something.

## Why the red step matters

Seeing a test fail first proves two things: the test actually runs, and it can detect the missing behaviour. A test written after the code that passes on the first run might be checking nothing at all, for example because of a typo in an expected value that happens to match a bug. In cycle 3, if the new test had passed immediately, that would have been a surprise worth investigating.

## When TDD helps, and when it's harder

TDD works best for logic with clear inputs and outputs: calculations, validation, parsing, business rules. It's harder for:

- user interfaces, where the "right" result is partly visual;
- code that talks to external systems (though test doubles help, lesson 5.2);
- exploratory work, when you don't know yet what the behaviour should be. Many developers write a quick throwaway prototype first, then rebuild it test-first.

Even when you don't use TDD, one habit is always worth keeping: when you fix a bug, **write a test that reproduces it first**, watch it fail, then fix the code (lesson 6.2).

## Common mistakes

- **Steps that are too big.** If the green step takes an hour, the test was too big. Pick a smaller behaviour.
- **Skipping red.** Always run the new test before writing the code, and check it fails for the reason you expect.
- **Over-building in green.** Write only what the current tests need. Future features get their own tests.
- **Skipping refactor.** Green code that works but is messy builds up technical debt.
- **Changing behaviour while refactoring.** Refactoring changes structure only. New behaviour starts with a new red test.

## Try it

Using TDD, build `fizzbuzz(n)`: it returns `"Fizz"` for multiples of 3, `"Buzz"` for multiples of 5, `"FizzBuzz"` for multiples of both, and the number as a string otherwise. Write your test list first, then go through red, green, refactor for each item.

A possible test list and order:

1. `fizzbuzz(1) == "1"` (green: `return str(n)`)
2. `fizzbuzz(3) == "Fizz"` (green: add the multiple-of-3 check)
3. `fizzbuzz(5) == "Buzz"`
4. `fizzbuzz(15) == "FizzBuzz"` (this one forces you to think about the order of the checks)

A possible final version after refactoring:

```python
def fizzbuzz(n):
    result = ""
    if n % 3 == 0:
        result += "Fizz"
    if n % 5 == 0:
        result += "Buzz"
    return result or str(n)
```

## Summary

- TDD is a cycle: red (a failing test), green (the simplest code that passes), refactor (clean up while staying green).
- Work from a short list of test cases, one small behaviour at a time.
- Watching the test fail first proves it can detect the problem.
- Tests make refactoring safe; refactoring never changes behaviour.
- Use TDD where behaviour is clear; always reproduce a bug with a failing test before fixing it.

## Key terms

- **Test-driven development (TDD):** Writing a failing test before the code that makes it pass.
- **Red, green, refactor:** The three steps of the TDD cycle.
- **Refactoring:** Changing code's structure without changing its behaviour.
- **Magic number:** An unexplained literal value in code, better replaced by a named constant.
- **Technical debt:** The future cost of messy code that works today.
