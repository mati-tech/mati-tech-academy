---
title: Plan, apply and break things safely
kind: homework
submit: [link, text]
points: 15
minutes: 75
---

## Task

Using only the `local` and `random` providers (no cloud account needed):

1. Write a configuration that creates a random password (`random_password`, length 20), a random pet name, and a file `out/config.ini` containing the pet name and an `environment` value.
2. Run `init`, `fmt`, `validate`, `plan` and `apply`. Show the plan summary line.
3. Run `plan` again and show it reports no changes.
4. Change one thing that forces the file to be **replaced** and one thing that changes nothing in the real file (for example a comment). Show both plans and explain them.
5. Delete the file by hand and show how the next plan reacts.
6. Run `terraform state list` and `terraform state show` for the password. What do you notice about where the password is stored?
7. Write a `.gitignore` for the project and `destroy` everything.

## What to hand in

A link to a repository with your `.tf` files, lock file and `.gitignore` (no state files), and a text answer with the outputs and explanations for steps 2–6.

## How it's graded

| Criterion | Points |
| --- | --- |
| Working configuration with dependencies through references | 4 |
| Correct workflow and idempotent second plan | 3 |
| Replacement, no-op and drift explained correctly | 4 |
| State observation about secrets explained | 2 |
| Correct .gitignore and lock file committed | 2 |
