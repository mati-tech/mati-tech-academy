---
title: "Capstone: a tested library system"
kind: capstone
submit: [link, text]
points: 100
minutes: 720
---

## The brief

Build a small library-loans module in Python and give it a professional test suite: designed test cases, automated tests with pytest, fixtures, test doubles, coverage, continuous integration, and a bug found by exploration and fixed with a regression test. The result is a portfolio project that shows employers you can test like a member of a real team.

## The requirements for the code

Write `library.py` with a class `Library` that follows these rules. They're your **specification**: test against them, not against what your code happens to do.

1. `add_book(isbn, title, author, copies=1)` adds a book. The ISBN is a string of exactly 13 digits; the title and author must not be blank; `copies` is a whole number from 1 to 20. Adding an ISBN that already exists adds to its copies, but the total may not exceed 20. Invalid input raises `ValueError` with a clear message.
2. `register_member(member_id, name)`: member IDs look like `M` followed by 4 digits (for example `M0042`). Duplicate IDs raise `ValueError`.
3. `lend(isbn, member_id, today)` lends one copy and returns the due date, **14 days** after `today` (a `datetime.date`, passed in). It raises `ValueError` if the book or member doesn't exist, if no copies are available, or if the member already has **3** books on loan.
4. `return_book(isbn, member_id, today)` returns a copy and gives the late fee in rubles: **0** if returned on or before the due date, otherwise **10 rubles per day late**, up to a maximum of **300 rubles**.
5. `available(isbn)` returns the number of copies available to lend.
6. `send_overdue_reminders(today, notifier)` calls `notifier.send(member_id, message)` once for each loan that is overdue on `today`, and returns how many reminders were sent. In the real system the notifier sends emails; in tests it must be a double.

Keep it in memory (no database needed). You may add other files and helper functions.

## The requirements for the tests

1. **Test design document** (`TESTING.md`): for each numbered rule, the equivalence partitions and boundary values you chose, as tables. At least: ISBN length, copies (including the 20 limit when adding to an existing book), member ID format, the 3-loan limit, the due date, and the late fee (on time, 1 day late, the day the fee reaches 300, and beyond).
2. **pytest suite** in a `tests/` folder with a `pytest.ini` (lesson 4.1):
   - at least **30** test cases (parametrized cases count individually);
   - tests for every rule, valid and invalid, with `pytest.raises` and `match` for errors;
   - **parametrize** with readable IDs for the boundary tables;
   - **fixtures** in `conftest.py`, for example an empty library, and a library with books and members;
   - dates passed in, never `date.today()` in tests (lesson 5.1);
   - a `Mock` notifier for `send_overdue_reminders`, checking calls with `assert_called_once_with`, `assert_not_called` or `call_count`.
3. **Coverage** at least 90% with **branch** coverage, and the report in your README. Explain any line you chose not to cover.
4. **Continuous integration**: a GitHub Actions workflow that runs the tests on every push and pull request, passing on `main`.
5. **One exploratory session** (45 minutes, with a charter) against your own finished code, using an interactive Python session or a small script. Write a **bug report** for at least one problem you find (in your code, or in the specification: an ambiguity counts), then fix it with a **regression test** that you show failing first. If you genuinely find nothing, report the most surprising behaviour and add a test that pins it down.

## What to hand in

- A link to your public GitHub repository, containing `library.py`, `tests/`, `pytest.ini`, `TESTING.md`, the workflow, a `.gitignore`, and a `README.md` with how to install and run the tests and the coverage report.
- A link to a green CI run on `main`.
- As text: your exploratory charter and notes, your bug report, the failing and then passing output of the regression test, and a short reflection (6–10 sentences): which rule was hardest to test and why, one bug your tests caught while you were writing the code, and what you would test next with more time.

Don't put real people's names, emails or other personal data in the project; use invented ones.

## How it's graded

| Criterion | Points |
| --- | --- |
| `TESTING.md`: complete partitions and boundary values for every rule, including invalid ones | 15 |
| Tests cover every rule, valid and invalid; exceptions tested with `pytest.raises` and `match` | 15 |
| Boundary tests are parametrized with readable IDs, and actually test the boundaries in `TESTING.md` | 10 |
| Fixtures in `conftest.py`; tests are independent and pass in any order; dates are injected | 10 |
| Notifier tested with a `Mock`, checking calls and the case with no overdue loans | 10 |
| Code meets the specification (the reviewer also tries their own test cases against it) | 10 |
| Branch coverage at least 90%, report in README, uncovered lines explained | 8 |
| Working CI on push and pull request, green on `main` | 8 |
| Exploratory session, a clear bug report, and a regression test shown failing then passing | 10 |
| README, `.gitignore`, clear commit history and reflection | 4 |

## Hints

- Write `TESTING.md` **before** the code. It forces you to read the rules carefully, and you'll find questions (is a fee of exactly 300 reached at 30 days late?) before they become bugs.
- Work test-first for the fee and due-date rules: they're pure calculations and perfect for TDD.
- `datetime.date(2026, 6, 1) + datetime.timedelta(days=14)` gives the due date; subtracting two dates gives a `timedelta` whose `.days` is the number of days.
- Run `coverage run --branch -m pytest` and open the HTML report; partial branches often point to a missing invalid-input test.
- Commit after each rule is tested and implemented. A history of small, clear commits is part of what reviewers look at.
