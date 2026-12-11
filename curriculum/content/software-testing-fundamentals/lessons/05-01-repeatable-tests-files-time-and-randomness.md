---
title: "Repeatable tests: files, time and randomness"
module: 5
position: 1
minutes: 25
objectives:
  - Explain why flaky and order-dependent tests are dangerous
  - Find hidden dependencies on files, the current date, randomness and test order
  - Use tmp_path for file tests
  - Make code testable by passing in dates and random generators
skills: [test-isolation-doubles]
sources:
  - title: "pytest: How to use temporary directories and files in tests"
    url: https://docs.pytest.org/en/stable/how-to/tmp_path.html
  - title: "pytest: Flaky tests"
    url: https://docs.pytest.org/en/stable/explanation/flaky.html
  - title: "Python docs: random (reproducibility and random.Random)"
    url: https://docs.python.org/3/library/random.html
---

## Why this matters

A test that sometimes passes and sometimes fails, with no change to the code, is called a **flaky test**. Flaky tests are worse than no tests: people learn to ignore red results ("it's just that flaky one again"), and then they ignore a real failure too. A good test is **repeatable**: same code, same result, every time, in any order, on any machine.

Flakiness almost always comes from a **hidden dependency**: something the test relies on that it doesn't control.

## Hidden dependency 1: files and test order

```python
def test_write_file():
    with open("data.txt", "w") as f:
        f.write("hello")


def test_read_file():
    with open("data.txt") as f:
        assert f.read() == "hello"
```

```text
$ pytest -q
..                                                                       [100%]
2 passed in 0.00s
```

Both pass, because pytest runs them in file order and the first test creates the file. Now run the second test alone, on a fresh checkout without `data.txt`:

```text
$ pytest -q test_file.py::test_read_file
F                                                                        [100%]
...
E       FileNotFoundError: [Errno 2] No such file or directory: 'data.txt'
```

`test_read_file` secretly depends on `test_write_file`. That breaks as soon as someone runs one test, reorders the file, or runs tests in parallel. It also leaves `data.txt` behind in the project folder, where the next run might read stale data.

Rules for independent tests:

- Each test creates everything it needs (or gets it from a fixture).
- Each test passes when run alone, as part of the suite, and in any order.
- Each test leaves nothing behind.

### tmp_path: a fresh folder for every test

The built-in fixture **`tmp_path`** gives each test its own new, empty temporary folder, as a `pathlib.Path`:

```python
def write_greeting(path, name):
    path.write_text(f"Hello, {name}!\n")
```

```python
from file_writer import write_greeting


def test_write_greeting(tmp_path):
    file = tmp_path / "greeting.txt"
    write_greeting(file, "Alice")
    assert file.read_text() == "Hello, Alice!\n"


def test_where_is_tmp_path(tmp_path):
    print(tmp_path)
    assert list(tmp_path.iterdir()) == []
```

```text
$ pytest -q -s
./tmp/pytest-of-student/pytest-0/test_where_is_tmp_path0
.
2 passed in 0.01s
```

(The dot before `/tmp` is the first test's pass mark; the path itself starts at `/tmp`. The number after `pytest-` goes up with each run. On Windows the folder is inside your user's temporary folder.)

Each test gets a different folder, created inside your system's temporary directory, so tests can't see each other's files and nothing lands in your project. pytest keeps the folders from the last three runs, so you can inspect files after a failure, and deletes older ones.

Useful `pathlib` methods: `path / "name"` to build a path, `write_text()` and `read_text()`, `exists()`, `mkdir()`, `iterdir()`.

The best design passes the **path** into your function instead of hard-coding a file name inside it. Then tests can point it at `tmp_path`, and the real program at the real file.

## Hidden dependency 2: the current date and time

```python
def test_year():
    assert datetime.date.today().year == 2026
```

This passes all year, then fails on 1 January 2027. Code that calls `today()` or `now()` internally has the same problem. The fix is the same idea as with files: **pass the date in**, with today as the default:

```python
import datetime


def season(date=None):
    if date is None:
        date = datetime.date.today()
    if date.month in (12, 1, 2):
        return "winter"
    if date.month in (3, 4, 5):
        return "spring"
    if date.month in (6, 7, 8):
        return "summer"
    return "autumn"
```

```python
import datetime

import pytest

from greeting import season


@pytest.mark.parametrize("month, expected", [
    (1, "winter"), (3, "spring"), (6, "summer"), (9, "autumn"), (12, "winter"),
])
def test_season(month, expected):
    assert season(datetime.date(2026, month, 15)) == expected
```

These tests give the same result on any day of the year. If you can't change the code, lesson 5.2 shows how to replace functions during a test.

Watch out for related traps: **time zones** (a test written in Moscow fails on a server set to UTC around midnight), and **timing** (`sleep(1)` and "it should finish within 100 ms" fail on slow machines).

## Hidden dependency 3: randomness

Code that uses random numbers gives different results each run, so its tests can be flaky too. Two options:

- **Test properties that are always true**, whatever the random values.
- **Use a seeded generator**, so the "random" sequence is the same every time.

Python's `random.Random(seed)` creates a generator that always produces the same sequence for the same seed. Pass the generator in:

```python
import random


def roll_many(count, rng=random):
    return [rng.randint(1, 6) for _ in range(count)]
```

```python
import random

from dice import roll_many


def test_rolls_are_between_1_and_6():
    rolls = roll_many(1000, random.Random(42))
    assert min(rolls) >= 1 and max(rolls) <= 6


def test_same_seed_same_rolls():
    assert roll_many(5, random.Random(42)) == roll_many(5, random.Random(42))
```

```text
$ python -c "import random; from dice import roll_many; print(roll_many(5, random.Random(42)))"
[6, 1, 1, 6, 3]
```

Run that command as often as you like: with seed 42 you always get the same five rolls.

## Hidden dependency 4: the environment

Other things a test may silently rely on: environment variables (an `API_KEY` set on your laptop but not on the build server), the current working folder (`open("data.txt")` depends on where you ran pytest), installed fonts or locale settings, and the network. A test that calls a real online service fails whenever the service is slow or down, and that has nothing to do with your code. Lesson 5.2 shows how to replace these in tests.

## Finding order dependence

Two quick checks: run a suspicious test alone (`pytest file.py::test_name`), and run the suite in a different order. The third-party plugin **pytest-randomly** shuffles the test order on every run (`pip install pytest-randomly`), which exposes hidden dependencies quickly. It prints the seed it used, so you can repeat a failing order.

## Common mistakes

- **Writing files into the project folder** in tests. Use `tmp_path`.
- **Calling `today()` or `now()` deep inside logic.** Pass dates in, so tests can choose them.
- **Re-running a flaky test until it passes.** Find the hidden dependency instead; flakiness sometimes reveals a real bug, such as a race condition.
- **Tests that need a particular order.** Every test must pass alone.

## Try it

This function and test are hard to test reliably. Say why, and rewrite the function so a test can control the input.

```python
def is_weekend():
    return datetime.date.today().weekday() >= 5
```

Possible answer: the result depends on the day you run the test, so any test of it fails on some days. Pass the date in:

```python
def is_weekend(date=None):
    date = date or datetime.date.today()
    return date.weekday() >= 5


def test_saturday_is_weekend():
    assert is_weekend(datetime.date(2026, 6, 13)) is True   # a Saturday


def test_monday_is_not_weekend():
    assert is_weekend(datetime.date(2026, 6, 15)) is False  # a Monday
```

## Summary

- Flaky tests destroy trust; they come from hidden dependencies.
- Tests must be independent: create what they need, pass alone and in any order, leave nothing behind.
- Use `tmp_path` for files; pass paths, dates and random generators into your code so tests can control them.
- Seeded generators (`random.Random(42)`) give the same sequence every time.

## Key terms

- **Flaky test:** A test that passes or fails without any change to the code.
- **Hidden dependency:** Something a test relies on without controlling it, such as a file, the date or another test.
- **Test isolation:** Each test being independent of every other test and of the environment.
- **tmp_path:** A built-in pytest fixture giving each test a fresh temporary folder.
- **Seed:** A starting value that makes a random number generator produce the same sequence every time.
