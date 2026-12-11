---
title: Fixtures for a small project
kind: homework
submit: text
points: 15
minutes: 40
---

## Task

1. Set up this layout:

   ```text
   inventory/
   ├── pytest.ini
   ├── inventory.py
   └── tests/
       ├── conftest.py
       ├── test_stock.py
       └── test_removal.py
   ```

2. `inventory.py`:

   ```python
   class Inventory:
       def __init__(self):
           self.items = {}

       def add(self, name, qty):
           if qty <= 0:
               raise ValueError("quantity must be positive")
           self.items[name] = self.items.get(name, 0) + qty

       def remove(self, name, qty):
           if self.items.get(name, 0) < qty:
               raise ValueError("not enough stock")
           self.items[name] -= qty

       def quantity(self, name):
           return self.items.get(name, 0)
   ```

3. Configure `pytest.ini` so that `pytest`, run from `inventory/`, finds and imports everything (lesson 4.1).
4. In `tests/conftest.py`, write a fixture `stocked` that returns an `Inventory` with 10 pens and 5 notebooks. Give it a docstring.
5. In `tests/test_stock.py`, write at least three tests using `stocked` (for example: the starting quantities, adding more pens, an unknown item has quantity 0).
6. In `tests/test_removal.py`, write at least three tests: removing some pens, removing more than available raises `ValueError`, and a test proving that a change made in one test isn't visible in another.
7. Run `pytest -v` and `pytest --fixtures-per-test -q tests/test_stock.py`.

## What to hand in

Your `pytest.ini`, `conftest.py` and both test files, plus the output of the two commands in step 7, as text.

## How it's graded

| Criterion | Points |
| --- | --- |
| `pytest.ini` correct: pytest finds the tests and imports `inventory` from the project folder | 3 |
| Fixture in `conftest.py` with a docstring, used from both files without importing it | 4 |
| At least six meaningful tests, including the `ValueError` case with `pytest.raises` | 4 |
| A test that clearly shows tests don't share state | 2 |
| Both outputs shown; the fixture's docstring appears in the second | 2 |
