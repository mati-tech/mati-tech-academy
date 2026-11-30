---
title: Build it
module: 7
position: 2
minutes: 120
objectives:
  - Build a complete program in small, tested steps
  - Combine functions, collections, loops, files and error handling in one project
  - Keep the code readable with clear names, docstrings and tests
skills: [python-functions, python-data-structures, python-files-exceptions, testing-basics]
sources:
  - title: "The Python Tutorial"
    url: https://docs.python.org/3/tutorial/
  - title: "Python docs: csv module (DictReader, DictWriter)"
    url: https://docs.python.org/3/library/csv.html
  - title: "Python docs: Format specification mini-language"
    url: https://docs.python.org/3/library/string.html#format-specification-mini-language
---

## Why this matters

This is where everything comes together. In this lesson you'll watch a complete program being built step by step: the expense tracker from the previous lesson's spec. Then you'll build **your** project the same way. Building in small steps, and running the program after each one, is how professionals avoid the "I wrote 200 lines and nothing works" trap.

## Step 1: data and calculations, with tests

Start with the logic, not the menu. Each expense is a dictionary; all expenses are a list. Write the calculation functions and test them straight away:

```python
CATEGORIES = ["food", "transport", "home", "fun", "other"]


def add_expense(expenses, amount, category, note=""):
    """Add one expense to the list. Raise ValueError for bad values."""
    if amount <= 0:
        raise ValueError("amount must be more than zero")
    if category not in CATEGORIES:
        raise ValueError(f"unknown category: {category}")
    expenses.append({"amount": amount, "category": category, "note": note})


def total_spent(expenses):
    """Return the sum of all amounts."""
    total = 0
    for e in expenses:
        total += e["amount"]
    return total


def totals_by_category(expenses):
    """Return a dictionary: category -> total amount."""
    totals = {}
    for e in expenses:
        totals[e["category"]] = totals.get(e["category"], 0) + e["amount"]
    return totals


expenses = []
add_expense(expenses, 350, "food", "lunch")
add_expense(expenses, 60, "transport")
add_expense(expenses, 150, "food", "coffee and cake")
assert total_spent(expenses) == 560
assert totals_by_category(expenses) == {"food": 500, "transport": 60}
print("Step 1 works")
```

Run it. If it prints `Step 1 works`, the core of the program is right, before a single menu line exists. Notice that `add_expense` **raises** an error for bad values (module 6): it doesn't need to know whether the value came from the keyboard or a file.

## Step 2: the menu, in memory

Now add a loop that shows a menu and calls the functions. Keep it simple: no files and no validation yet.

```python
CATEGORIES = ["food", "transport", "home", "fun", "other"]


def add_expense(expenses, amount, category, note=""):
    expenses.append({"amount": amount, "category": category, "note": note})


expenses = []
while True:
    print("\n1) Add expense  2) Report  3) Quit")
    choice = input("Choose: ").strip()
    if choice == "1":
        amount = float(input("Amount: "))
        category = input("Category: ").strip().lower()
        add_expense(expenses, amount, category)
        print("Added.")
    elif choice == "2":
        for e in expenses:
            print(e)
    elif choice == "3":
        break
    else:
        print("Please type 1, 2 or 3.")
```

Try it: add two expenses, look at the report, quit. It's rough, but it **runs**, and every next step improves something that already works.

## Step 3: save and load

Data should survive between runs. `csv.DictWriter` writes a list of dictionaries to CSV, using the dictionary keys as column names; `csv.DictReader` reads it back:

```python
import csv


def save_expenses(expenses, path="expenses.csv"):
    """Write all expenses to a CSV file."""
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["amount", "category", "note"])
        writer.writeheader()
        writer.writerows(expenses)


def load_expenses(path="expenses.csv"):
    """Read expenses from a CSV file. Return an empty list if it doesn't exist."""
    expenses = []
    try:
        with open(path, newline="", encoding="utf-8") as f:
            for row in csv.DictReader(f):
                expenses.append({"amount": float(row["amount"]),
                                 "category": row["category"], "note": row["note"]})
    except FileNotFoundError:
        pass
    return expenses


data = [{"amount": 99.5, "category": "fun", "note": "cinema"}]
save_expenses(data, "test.csv")
assert load_expenses("test.csv") == data
assert load_expenses("does-not-exist.csv") == []
print("Step 3 works")
```

Two details matter: amounts come back from the file as **strings**, so `float()` converts them; and a missing file on the first run is normal, so `FileNotFoundError` returns an empty list instead of crashing.

## Step 4: validation and a readable report

Users make typing mistakes. The input functions keep asking until the answer is valid, using `try`/`except` and loops:

```python
def ask_amount():
    """Ask until the user types a positive number."""
    while True:
        try:
            amount = float(input("Amount: "))
            if amount > 0:
                return amount
            print("The amount must be more than zero.")
        except ValueError:
            print("Please type a number, like 350 or 99.90.")


print(f"You entered {ask_amount()}")
```

For the report, **format specifications** line up the columns. Inside `{}` after a colon: `<10` means "left-aligned in 10 characters", `>10.2f` means "right-aligned in 10 characters, 2 decimals":

```python
totals = {"food": 500, "transport": 60}
total = 560
for category, amount in sorted(totals.items(), key=lambda pair: pair[1], reverse=True):
    share = amount / total * 100
    print(f"  {category:<10} {amount:>10.2f}  {share:5.1f}%")
```

```text
  food           500.00   89.3%
  transport       60.00   10.7%
```

`sorted(…, key=lambda pair: pair[1], reverse=True)` sorts the (category, amount) pairs by amount, largest first.

## The complete program

Put the pieces together, add a `main()` function for the menu, and call it under `if __name__ == "__main__":`. Save it as `tracker.py`:

```python
"""Expense tracker: record spending by category and see where the money goes."""
import csv

FILE = "expenses.csv"
CATEGORIES = ["food", "transport", "home", "fun", "other"]


def add_expense(expenses, amount, category, note=""):
    """Add one expense to the list. Raise ValueError for bad values."""
    if amount <= 0:
        raise ValueError("amount must be more than zero")
    if category not in CATEGORIES:
        raise ValueError(f"unknown category: {category}")
    expenses.append({"amount": amount, "category": category, "note": note})


def total_spent(expenses):
    """Return the sum of all amounts."""
    total = 0
    for e in expenses:
        total += e["amount"]
    return total


def totals_by_category(expenses):
    """Return a dictionary: category -> total amount."""
    totals = {}
    for e in expenses:
        totals[e["category"]] = totals.get(e["category"], 0) + e["amount"]
    return totals


def load_expenses(path=FILE):
    """Read expenses from a CSV file. Return an empty list if it doesn't exist."""
    expenses = []
    try:
        with open(path, newline="", encoding="utf-8") as f:
            for row in csv.DictReader(f):
                try:
                    add_expense(expenses, float(row["amount"]), row["category"], row["note"])
                except (ValueError, KeyError):
                    print(f"Skipping a broken row: {row}")
    except FileNotFoundError:
        pass
    return expenses


def save_expenses(expenses, path=FILE):
    """Write all expenses to a CSV file."""
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["amount", "category", "note"])
        writer.writeheader()
        writer.writerows(expenses)


def ask_amount():
    """Ask until the user types a positive number."""
    while True:
        try:
            amount = float(input("Amount: "))
            if amount > 0:
                return amount
            print("The amount must be more than zero.")
        except ValueError:
            print("Please type a number, like 350 or 99.90.")


def ask_category():
    """Ask until the user types one of the categories."""
    options = ", ".join(CATEGORIES)
    while True:
        category = input(f"Category ({options}): ").strip().lower()
        if category in CATEGORIES:
            return category
        print("Please choose one of the categories listed.")


def show_report(expenses):
    if not expenses:
        print("No expenses yet.")
        return
    total = total_spent(expenses)
    print(f"\nTotal spent: {total:.2f}")
    totals = totals_by_category(expenses)
    for category, amount in sorted(totals.items(), key=lambda pair: pair[1], reverse=True):
        share = amount / total * 100
        print(f"  {category:<10} {amount:>10.2f}  {share:5.1f}%")


def main():
    expenses = load_expenses()
    print(f"Loaded {len(expenses)} expenses.")
    while True:
        print("\n1) Add expense  2) Report  3) Save and quit")
        choice = input("Choose: ").strip()
        if choice == "1":
            amount = ask_amount()
            category = ask_category()
            note = input("Note (optional): ").strip()
            add_expense(expenses, amount, category, note)
            print("Added.")
        elif choice == "2":
            show_report(expenses)
        elif choice == "3":
            save_expenses(expenses)
            print(f"Saved {len(expenses)} expenses to {FILE}. Bye!")
            break
        else:
            print("Please type 1, 2 or 3.")


if __name__ == "__main__":
    main()
```

A sample session:

```text
Loaded 0 expenses.

1) Add expense  2) Report  3) Save and quit
Choose: 1
Amount: abc
Please type a number, like 350 or 99.90.
Amount: 350
Category (food, transport, home, fun, other): food
Note (optional): lunch
Added.

1) Add expense  2) Report  3) Save and quit
Choose: 2

Total spent: 350.00
  food           350.00  100.0%

1) Add expense  2) Report  3) Save and quit
Choose: 3
Saved 1 expenses to expenses.csv. Bye!
```

## The tests

Keep the tests in a separate file, `test_tracker.py`, in the same folder. It imports the functions from `tracker.py` (module 4) and checks normal cases, invalid values, an empty list and saving and loading:

```python
from tracker import add_expense, total_spent, totals_by_category, save_expenses, load_expenses


def test_add_and_totals():
    expenses = []
    add_expense(expenses, 350, "food", "lunch")
    add_expense(expenses, 60, "transport")
    add_expense(expenses, 150, "food", "coffee and cake")
    assert total_spent(expenses) == 560
    assert totals_by_category(expenses) == {"food": 500, "transport": 60}


def test_rejects_bad_values():
    expenses = []
    for amount, category in [(0, "food"), (-5, "food"), (100, "cars")]:
        try:
            add_expense(expenses, amount, category)
            assert False, f"{amount}, {category} should be rejected"
        except ValueError:
            pass
    assert expenses == []


def test_save_and_load(path="test_expenses.csv"):
    expenses = []
    add_expense(expenses, 99.5, "fun", "cinema")
    save_expenses(expenses, path)
    assert load_expenses(path) == expenses


def test_empty():
    assert total_spent([]) == 0
    assert totals_by_category([]) == {}


if __name__ == "__main__":
    test_add_and_totals()
    test_rejects_bad_values()
    test_save_and_load()
    test_empty()
    print("All tests passed")
```

Run `python test_tracker.py` after every change. Because `main()` only runs under `if __name__ == "__main__":`, importing `tracker` doesn't start the menu.

> [!NOTE]
> Professional Python projects usually run tests with **pytest**: install it with `pip install pytest` and run `pytest`. It finds every `test_...` function automatically and gives a clear report. The assert-based tests above work with pytest without any changes.

## Now build yours

Follow the same steps with your own spec:

1. **Logic first**, with asserts. Don't write the menu until the calculations pass.
2. **A rough menu** that works in memory.
3. **Save and load.**
4. **Validation and error handling** for every input.
5. **Tidy up:** clear names, docstrings, remove debugging prints, run the tests one last time.

> [!TIP]
> Run the program every few minutes. When something breaks, you'll know it was caused by the last few lines you changed. If you're stuck for more than 20 minutes, go back to module 6: reproduce, print, step through with the debugger.

## Try it

Extend the expense tracker with one "nice to have" feature: a menu option that deletes the last expense, or one that shows only the expenses of a chosen category. Add a test for the new logic.

## Summary

- Build in steps: logic with tests, a rough menu, saving and loading, validation, tidying up.
- Keep calculation functions free of `input()` and `print()` so they can be tested.
- Raise exceptions in logic functions; catch them where you talk to the user.
- Put tests in their own file and run them after every change.

## Key terms

- **Incremental development:** Building a program in small steps, running it after each one.
- **main function:** The function that starts the program, called under `if __name__ == "__main__":`.
- **Format specification:** Instructions after a colon in an f-string that control width, alignment and decimals.
- **pytest:** A popular Python tool that finds and runs tests automatically.
