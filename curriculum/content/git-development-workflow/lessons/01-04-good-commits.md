---
title: Good commits
module: 1
position: 4
minutes: 25
objectives:
  - Split work into small, focused commits by staging selectively
  - Write clear commit messages with a short summary and an explanatory body
  - Fix the last commit with --amend, and know when not to
  - Inspect commits with git show and git log --stat
skills: [git-version-control]
sources:
  - title: "Pro Git, 5.2: Contributing to a Project (commit guidelines)"
    url: https://git-scm.com/book/en/v2/Distributed-Git-Contributing-to-a-Project
  - title: "Pro Git, 2.4: Undoing Things (amend)"
    url: https://git-scm.com/book/en/v2/Git-Basics-Undoing-Things
  - title: "Git documentation: git-add (--patch)"
    url: https://git-scm.com/docs/git-add
---

## Why this matters

A history of commits called "stuff", "fix" and "more changes" is almost useless. A history of small commits with clear messages is a superpower: you can see why every line exists, find the change that introduced a bug, undo one change without losing others, and help reviewers understand your work. Good commits cost a few seconds each and pay back for years.

## One logical change per commit

A commit should do **one thing** you can describe in one sentence: "Add total function", "Fix rounding of tips", "Update README with usage". Signs a commit is too big: the message needs "and", or it mixes a bug fix with an unrelated new feature and formatting changes.

Suppose you've added a `total` function to `tip.py` **and** added a usage section to `README.md`:

```bash
git status
```

```text
On branch main
Changes not staged for commit:
  (use "git add <file>..." to update what will be committed)
  (use "git restore <file>..." to discard changes in working directory)
	modified:   README.md
	modified:   tip.py

no changes added to commit (use "git add" and/or "git commit -a")
```

These are two separate changes, so make two commits by staging one file at a time:

```bash
git add tip.py
git commit -m "Add total function"
git add README.md
git commit -m "Fix typo in README and add usage"
git log --oneline
```

```text
[main 37528ad] Add total function
 1 file changed, 4 insertions(+)
[main 8a56ced] Fix typo in README and add usage
 1 file changed, 4 insertions(+)
8a56ced Fix typo in README and add usage
37528ad Add total function
71487e9 Round the tip to two decimals
2d3a81d Add tip calculator and README
```

When two unrelated changes are in the **same file**, `git add -p` (patch mode) shows each changed section ("hunk") and asks whether to stage it: answer `y` (yes), `n` (no), `s` (split it smaller) or `q` (quit). VS Code's Source Control panel can also stage selected lines.

## Fixing the last commit: --amend

That second message is wrong: there was no typo. If you **haven't shared the commit yet**, `--amend` replaces the last commit with a corrected one:

```bash
git commit --amend -m "Add usage example to README"
git log --oneline
```

```text
[main e6d62fe] Add usage example to README
 Date: Mon Mar 2 10:01:00 2026 +0300
 1 file changed, 4 insertions(+)
e6d62fe Add usage example to README
37528ad Add total function
71487e9 Round the tip to two decimals
2d3a81d Add tip calculator and README
```

The commit got a **new ID** (`e6d62fe` instead of `8a56ced`): amending creates a new commit rather than editing the old one. You can also amend to add a forgotten file: `git add forgotten.py`, then `git commit --amend --no-edit`.

> [!WARNING]
> Only amend commits that exist **only on your computer**. Once you've pushed a commit and others may have it (module 3), rewriting it causes trouble for everyone. Make a new commit instead.

## Writing good messages

A widely used convention, recommended in the Pro Git book:

```text
Show the total for a sample bill

Running the file now prints the tip and the total, so it is easier to
check the functions by hand.
```

- **Summary line:** about 50 characters or fewer, starting with a capital letter, no full stop at the end.
- **Imperative mood:** "Add total function", not "Added" or "Adds". Read it as "If applied, this commit will… add total function".
- **Blank line**, then an optional **body** explaining **why** the change was made and anything surprising. The diff already shows *what* changed.

Each `-m` adds a paragraph, so you can write a body without opening an editor:

```bash
git commit -m "Show the total for a sample bill" -m "Running the file now prints the tip and the total, so it is easier to check the functions by hand."
git log -1
```

```text
[main 9309ed9] Show the total for a sample bill
 1 file changed, 2 insertions(+), 1 deletion(-)
commit 9309ed916797126ab045b11746b9c96bd32e0954
Author: Anna Kim <anna@example.com>
Date:   Mon Mar 2 10:03:00 2026 +0300

    Show the total for a sample bill
    
    Running the file now prints the tip and the total, so it is easier to check the functions by hand.
```

(Running `git commit` with no `-m` opens your editor for a longer message.) Some teams use a structured format such as **Conventional Commits** (`feat: add total function`, `fix: round tip to cents`); follow whatever your team uses.

| Poor message | Better message |
| --- | --- |
| `fix` | `Fix rounding of tips under one cent` |
| `changes` | `Add usage example to README` |
| `Updated stuff in tip.py and README and tests` | Three commits, each with its own message |

## Looking at commits

`git show` displays one commit: its message and its changes. `HEAD` means "the commit you're on now", usually the latest. Add `--stat` for a summary of files instead of the full diff:

```bash
git show --stat HEAD
```

```text
commit 9309ed916797126ab045b11746b9c96bd32e0954
Author: Anna Kim <anna@example.com>
Date:   Mon Mar 2 10:03:00 2026 +0300

    Show the total for a sample bill
    
    Running the file now prints the tip and the total, so it is easier to check the functions by hand.

 tip.py | 3 ++-
 1 file changed, 2 insertions(+), 1 deletion(-)
```

And `git log --stat` does the same for several commits:

```bash
git log --oneline --stat -3
```

```text
9309ed9 Show the total for a sample bill
 tip.py | 3 ++-
 1 file changed, 2 insertions(+), 1 deletion(-)
e6d62fe Add usage example to README
 README.md | 4 ++++
 1 file changed, 4 insertions(+)
37528ad Add total function
 tip.py | 4 ++++
 1 file changed, 4 insertions(+)
```

`-3` limits the output to the last three commits. `git show e6d62fe` shows any commit by its ID.

## Try it

1. Make two unrelated changes in your tip calculator (for example, a new function and a README edit) and commit them separately.
2. Make two unrelated changes **in the same file** and use `git add -p` to commit them separately.
3. Commit with a deliberately bad message, then fix it with `--amend`. Compare the IDs before and after.
4. Rewrite these messages well: `asdf`, `fixed bug`, `Changes to the tip calculator, also README and some cleanup`.
5. Run `git log --stat` on a project of yours. Which commit was the biggest? Was it one logical change?

## Summary

- One logical change per commit; stage selectively with `git add <file>` or `git add -p`.
- Messages: a short imperative summary (about 50 characters), a blank line, then a body explaining why.
- `git commit --amend` replaces the last commit with a new one; only amend commits you haven't shared.
- `git show` and `git log --stat` show what each commit changed; `HEAD` is the current commit.

## Key terms

- **Atomic commit:** A commit that contains exactly one logical change.
- **Hunk:** A block of changed lines in a diff.
- **Amend:** Replacing the most recent commit with a corrected one.
- **HEAD:** A pointer to the commit you currently have checked out.
- **Imperative mood:** Writing a message as a command, such as "Add total function".
