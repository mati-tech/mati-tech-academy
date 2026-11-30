---
title: Plan your project
module: 7
position: 1
minutes: 30
objectives:
  - Choose a project that fits what you've learned
  - Write a short specification with features, data and functions
  - Plan how you'll test the project
skills: [python-functions, python-data-structures]
sources:
  - title: "The Python Tutorial"
    url: https://docs.python.org/3/tutorial/
  - title: "GitHub Docs: About READMEs"
    url: https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/about-readmes
---

## Why this matters

You now know enough Python to build a real, useful program. The final module takes you through how developers build software: **plan** it, **build** it step by step, and **publish** it. A short plan written before coding saves hours of rewriting and gives you something to show: employers love seeing that you can explain what you built and why.

## Choosing a project

A good first project:

- solves a **small, real problem**, ideally one you have;
- runs in the **terminal**, with input and printed output;
- **stores data in a file**, so it remembers things between runs;
- uses **lists or dictionaries**, **functions**, **loops** and **error handling**;
- can be finished in a few evenings.

| Idea | What it does |
| --- | --- |
| **Expense tracker** | Record spending by category, show totals, save to CSV (the worked example in the next lesson) |
| **Study planner** | Add subjects and study sessions, show hours per subject and per week |
| **Quiz game** | Ask questions loaded from a file, keep score and save high scores |
| **Contact book** | Add, search, edit and delete contacts saved in a CSV file |
| **Habit tracker** | Mark habits as done each day and show streaks |
| **Reading list** | Track books to read, reading and finished, with ratings |

> [!TIP]
> Start smaller than you think. A finished small project beats an ambitious one that never works. You can always add features after the first version runs.

## Writing a specification

A **specification** ("spec") describes what the program will do, before you write it. Half a page is enough. Use these headings:

1. **Goal:** one or two sentences: who it's for and what problem it solves.
2. **Features:** split into **must have** (the first version) and **nice to have** (later).
3. **Inputs and outputs:** what the user types and what the program shows.
4. **Data:** what you store, in which Python structure, and in which file format.
5. **Functions:** the main functions, each with a one-line description.
6. **Testing:** which functions you'll test with asserts, and which cases.

## Example spec: expense tracker

**Goal.** Help me see where my money goes each month. I type each expense in the terminal; the program shows totals by category.

**Must have**

- Add an expense: amount, category (food, transport, home, fun, other) and an optional note.
- Show the total spent and the total per category, largest first, with percentages.
- Save expenses to a file and load them again when the program starts.
- Reject invalid input (letters as amounts, negative amounts, unknown categories) and ask again.

**Nice to have**

- Dates, and totals per month.
- Delete or edit an expense.
- Export a report to a text file.

**Inputs and outputs.** A menu: `1) Add expense  2) Report  3) Save and quit`. The report prints lines like `food  500.00  89.3%`.

**Data.** A list of dictionaries, one per expense: `{"amount": 350.0, "category": "food", "note": "lunch"}`. Saved in `expenses.csv` with the columns `amount,category,note`.

**Functions**

| Function | Job |
| --- | --- |
| `add_expense(expenses, amount, category, note)` | Validate and add one expense |
| `total_spent(expenses)` | Return the total |
| `totals_by_category(expenses)` | Return a dictionary of totals per category |
| `load_expenses(path)` / `save_expenses(expenses, path)` | Read and write the CSV file |
| `ask_amount()` / `ask_category()` | Ask until the input is valid |
| `show_report(expenses)` | Print the report |
| `main()` | The menu loop |

**Testing.** Asserts for `total_spent` and `totals_by_category` (normal and empty lists), for `add_expense` rejecting zero, negative and unknown categories, and for saving then loading giving back the same data.

Notice how the spec separates **logic** (calculations you can test) from **input and output** (asking and printing). That makes testing much easier.

## Breaking the work into steps

Plan to build in small steps, running the program after each one:

1. The data structure and the calculation functions, with tests.
2. The menu loop with "add" and "report", keeping data only in memory.
3. Saving and loading the file.
4. Input validation and error handling.
5. Tidying up: names, docstrings, comments, a README.

## Try it

Write the spec for **your** project using the six headings. Keep "must have" to 3–5 features. If you can't decide, take the expense tracker and change it: add dates, or turn it into a study-time tracker.

## Summary

- Pick a small, real problem that uses files, collections, functions, loops and error handling.
- Write a short spec: goal, features (must have / nice to have), inputs and outputs, data, functions, testing.
- Separate logic from input/output so the logic can be tested.
- Build in small steps and run the program after each one.

## Key terms

- **Specification (spec):** A short description of what a program should do, written before building it.
- **Must have:** A feature the first version needs.
- **Nice to have:** A feature that can wait for a later version.
- **Logic:** The part of a program that calculates and decides, as opposed to input and output.
