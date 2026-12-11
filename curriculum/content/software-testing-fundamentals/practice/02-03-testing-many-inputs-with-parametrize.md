---
title: Find the bugs in an email validator
kind: homework
submit: text
points: 15
minutes: 40
---

## Task

A colleague wrote this validator and says it's finished. Your job is to test it.

```python
def is_valid_email(email):
    if not isinstance(email, str):
        return False
    if "@" not in email:
        return False
    local, domain = email.split("@", 1)
    if not local or not domain:
        return False
    if "." not in domain:
        return False
    return True
```

1. Save it as `email_validator.py`.
2. In `test_email.py`, write **one** parametrized test with at least **eight** cases, each with a readable `id`. Include at least these:

   | Email | Should be valid? |
   | --- | --- |
   | `user@example.com` | yes |
   | `user@example` | no |
   | `@example.com` | no |
   | `user@.com` | no |
   | `user@example.` | no |
   | `a@b@example.com` | no |

   Add at least two more cases of your own.
3. Run `pytest -v`. Some cases fail: those are bugs in the validator (unless your expected value is wrong; check).
4. Fix `is_valid_email` so that all your cases pass, without changing the expected values.

## What to hand in

- your `test_email.py`;
- the `pytest -v` output **before** the fix (showing which cases failed);
- your fixed `is_valid_email` and the output **after** the fix;
- one sentence per bug you found, saying what it was.

## How it's graded

| Criterion | Points |
| --- | --- |
| One parametrized test with at least eight cases and readable ids | 4 |
| The six required cases have the correct expected values | 3 |
| Failing output before the fix shows the real bugs (`user@.com`, `user@example.` and `a@b@example.com` are accepted by the original) | 4 |
| Fixed validator passes every case, expected values unchanged | 4 |
