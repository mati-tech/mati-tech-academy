---
title: Testing a validator's exceptions
kind: homework
submit: text
points: 15
minutes: 30
---

## Task

1. Create `username.py`:

   ```python
   def validate_username(username):
       if not username:
           raise ValueError("Username cannot be empty")
       if len(username) < 3:
           raise ValueError("Username must be at least 3 characters")
       if " " in username:
           raise ValueError("Username cannot contain spaces")
       return True
   ```

2. In `test_username.py`, write **five** tests:
   - a valid username returns `True` (use `is True`);
   - an empty username raises `ValueError` with a message containing `cannot be empty`;
   - `"ab"` raises `ValueError` with a message containing `at least 3`;
   - `"abc"` (exactly 3 characters) is valid;
   - `"bad name"` raises `ValueError` with a message containing `spaces`.
3. Run `pytest -v` and confirm all five pass.
4. Prove your tests work: comment out the line `raise ValueError("Username cannot contain spaces")` together with the `if` above it, and run again. Copy the failure message.
5. Restore the code.

## What to hand in

Your `test_username.py`, the passing `pytest -v` output, and the failure output from step 4, as text.

## How it's graded

| Criterion | Points |
| --- | --- |
| Every exception test uses `with pytest.raises(ValueError, match=...)` with only the call inside | 4 |
| The match patterns fit the real messages | 3 |
| Valid cases use `is True`, including the 3-character boundary | 3 |
| All five tests pass, with output shown | 2 |
| Step 4 output shows `DID NOT RAISE` for the spaces test | 3 |
