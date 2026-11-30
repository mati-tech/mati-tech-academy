---
title: A tested toolbox of functions
kind: homework
submit: [text, file]
points: 15
minutes: 45
---

## Task

Create `toolbox.py` with these four functions, each with a docstring:

1. `count_vowels(text)`: returns how many vowels (a, e, i, o, u, upper or lower case) are in the text.
2. `ticket_price(age)`: returns 0 for children under 7, 150 for ages 7–17, 300 for ages 18–64 and 100 for 65 and over.
3. `average(numbers)`: returns the average of a list of numbers, or `0` for an empty list.
4. `password_strength(password)`: returns `"weak"` if it's shorter than 8 characters, `"medium"` if it's at least 8 characters but has no digit, and `"strong"` if it's at least 8 characters and contains at least one digit. (Hint: loop over the characters and use `.isdigit()`.)

For **each** function, write a `test_...` function with at least four asserts, including edge cases (for example: ages 6, 7, 17, 18, 64 and 65; an empty string; an empty list).

At the bottom, call all the test functions inside `if __name__ == "__main__":` so running `python toolbox.py` runs every test.

## What to hand in

Your `toolbox.py` and the output of running it (every test passing).

## How it's graded

| Criterion | Points |
| --- | --- |
| All four functions return correct results | 6 |
| At least four asserts per function | 4 |
| Edge cases tested (boundaries, empty values) | 3 |
| Tests run under if __name__ == "__main__" and pass | 2 |
