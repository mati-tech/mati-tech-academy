---
title: "Capstone: your Python project on GitHub"
kind: capstone
submit: [link, text]
points: 100
minutes: 600
---

## The brief

Build and publish the project you planned in "Plan your project": a terminal program that solves a small, real problem. It's your first portfolio piece, so make it something you'd be happy to show an employer.

Your project must:

1. **Run** with `python <file>.py` on a computer with Python 3, with no extra packages.
2. Use **at least four functions** of your own, each with a docstring, and a `main()` function called under `if __name__ == "__main__":`.
3. Use **lists and/or dictionaries** to hold its data.
4. **Save data to a file** (text or CSV) and load it again on the next run.
5. **Validate input** and handle errors with `try`/`except`: letters where numbers are expected, a missing file, invalid choices. It must not crash with a traceback during normal use.
6. Include **at least five assert tests** for your logic functions, in a `test_….py` file, including edge cases.
7. Be **published on GitHub** with:
   - a `README.md` (what it does, features, how to run it, how to run the tests);
   - a `.gitignore` that keeps out `__pycache__/` and personal data files;
   - **at least three commits** with clear messages.

## What to hand in

- The link to your public GitHub repository.
- A short note (5–10 sentences): what the project does, the hardest bug you met and how you fixed it, and what you'd add next.

## How it's graded

| Criterion | Points |
| --- | --- |
| Runs as described and solves the problem in the spec | 15 |
| Functions: at least four, each with one job and a docstring; main() under `__name__` | 15 |
| Data held in lists/dictionaries and saved to and loaded from a file | 15 |
| Input validation and error handling; no crashes in normal use | 15 |
| At least five assert tests, including edge cases, all passing | 15 |
| GitHub: README, .gitignore, at least three clear commits | 15 |
| Code readability (names, comments) and the reflection note | 10 |
| **Total** | **100** |

## Hints

Use the expense tracker in "Build it" as a model for structure, not as your project: change the problem, the data or the features. Commit after each working step, not only at the end.
