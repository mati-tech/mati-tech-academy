---
title: Exploring history, tags and the stash
module: 2
position: 4
minutes: 25
objectives:
  - Search the history by date, message and file
  - Compare versions with git diff and find who last changed a line with git blame
  - Mark releases with annotated tags
  - Put unfinished work aside with git stash
skills: [git-version-control]
sources:
  - title: "Pro Git, 2.3: Viewing the Commit History"
    url: https://git-scm.com/book/en/v2/Git-Basics-Viewing-the-Commit-History
  - title: "Pro Git, 2.6: Tagging"
    url: https://git-scm.com/book/en/v2/Git-Basics-Tagging
  - title: "Pro Git, 7.3: Stashing and Cleaning"
    url: https://git-scm.com/book/en/v2/Git-Tools-Stashing-and-Cleaning
  - title: "Git documentation: git-blame"
    url: https://git-scm.com/docs/git-blame
---

## Why this matters

A Git history is only useful if you can find things in it: when a bug appeared, why a line exists, what changed between two releases. And real work gets interrupted: you'll often need to put half-finished changes aside to deal with something urgent. This lesson covers the everyday tools for both.

## Searching the history

`git log` takes filters you can combine:

| Option | Shows commits… |
| --- | --- |
| `--since="2026-03-03 00:00"`, `--until=...` | in a date range |
| `--author="Anna"` | by an author |
| `--grep="README"` | whose message contains a word |
| `-- <file>` | that changed a file |
| `-p` | with their full diffs |
| `-S "text"` | that added or removed a piece of text (handy for finding when a function appeared) |

Everything from 3 March:

```bash
git log --oneline --since="2026-03-03 00:00" --until="2026-03-03 23:59"
```

```text
f7674f9 Merge branch 'add-tests'
0cfa474 Describe the split function in README
9786489 Add tests for tip and total
16210e9 Add split function
```

> [!TIP]
> Give dates **with a time**. Git fills a missing time of day with the current clock time, so `--since="2026-03-03"` run in the afternoon starts in the afternoon of 3 March.

Commits that mention the README in their message, and commits that touched the test file:

```bash
git log --oneline --grep="README"
```

```text
0cfa474 Describe the split function in README
e6d62fe Add usage example to README
2d3a81d Add tip calculator and README
```

```bash
git log --oneline -- test_tip.py
```

```text
9786489 Add tests for tip and total
```

The last change to `README.md`, with its diff:

```bash
git log -p -1 -- README.md
```

```text
commit 0cfa4748558594efa4e06784f91b1698a9852fe3
Author: Anna Kim <anna@example.com>
Date:   Tue Mar 3 09:06:00 2026 +0300

    Describe the split function in README

diff --git a/README.md b/README.md
index 19ba1f9..73656a2 100644
--- a/README.md
+++ b/README.md
@@ -5,3 +5,5 @@ Works out the tip and total for a restaurant bill.
 ## Usage
 
     python tip.py
+
+To share the bill, use `split(bill, percent, people)`.
```

## Comparing versions

`git diff` compares any two commits. Everything that changed between the very first commit and now, as a summary:

```bash
git diff --stat 2d3a81d HEAD
```

```text
 README.md   |  6 ++++++
 test_tip.py |  9 +++++++++
 tip.py      | 15 +++++++++++++--
 3 files changed, 28 insertions(+), 2 deletions(-)
```

Leave out `--stat` for the full line-by-line diff, add `-- tip.py` to limit it to one file, or compare branches: `git diff main add-feature`.

## Who changed this line, and why?

`git blame` shows, for each line, the commit and author that last changed it. `-L 1,4` limits it to lines 1–4:

```bash
git blame -L 1,4 tip.py
```

```text
^2d3a81d (Anna Kim 2026-03-02 09:05:00 +0300 1) def tip(bill, percent):
bd47b4fe (Anna Kim 2026-03-05 09:02:00 +0300 2)     if percent < 0:
bd47b4fe (Anna Kim 2026-03-05 09:02:00 +0300 3)         raise ValueError("percent must not be negative")
71487e9d (Anna Kim 2026-03-02 09:08:00 +0300 4)     return round(bill * percent / 100, 2)
```

(`^` marks lines from the very first commit.) Despite its name, blame isn't about blaming people: it leads you to the commit, and `git show bd47b4f` tells you **why** the line was written. That's where good commit messages pay off. GitHub and VS Code extensions show the same information beside the code.

## Tags: naming releases

A **tag** is a permanent name for a commit, usually a release version. Unlike a branch, it never moves. Use **annotated** tags (`-a`), which store a message, an author and a date:

```bash
git tag -a v1.0 -m "First release: tip, total and split"
git tag
git log --oneline --decorate -2
```

```text
v1.0
bd47b4f (HEAD -> main, tag: v1.0) Add tip percent check
1537be4 Merge branch 'show-currency'
```

Many projects use **semantic versioning**: `MAJOR.MINOR.PATCH`, where a patch fixes bugs, a minor version adds features without breaking anything, and a major version may break existing uses. Tags aren't sent to a remote automatically; you push them with `git push origin v1.0` (module 3). `git switch --detach v1.0` lets you look at the code exactly as it was released.

## Stash: put work aside

You're halfway through a change when you need a clean working directory, for example to switch branches and fix something urgent. You don't want to commit half-finished work. **Stash** it:

```bash
git status --short
git stash push -m "Half-finished percentage validation"
git status --short
git stash list
```

```text
 M tip.py
Saved working directory and index state On main: Half-finished percentage validation
stash@{0}: On main: Half-finished percentage validation
```

The working directory is clean now (the second `status` prints nothing). Do the urgent work, then bring your changes back:

```bash
git stash pop
git status --short
```

```text
On branch main
Changes not staged for commit:
  (use "git add <file>..." to update what will be committed)
  (use "git restore <file>..." to discard changes in working directory)
	modified:   tip.py

no changes added to commit (use "git add" and/or "git commit -a")
Dropped refs/stash@{0} (43cd9bb5f2a0530b8e359d803730e554e47055de)
 M tip.py
```

`pop` re-applies the most recent stash and removes it from the list (`git stash apply` re-applies but keeps it). By default, stash only saves changes to **tracked** files; add `-u` to include new, untracked files. Don't let stashes pile up: they're easy to forget. If work will take a while, a branch with a "work in progress" commit is often clearer.

## Try it

1. List all commits that changed `tip.py`, then show only those from 2 March.
2. Use `git log -S "def split"` to find the commit that introduced the `split` function.
3. Run `git blame` on `README.md`. Which commit wrote each line?
4. Tag your current commit `v1.0` with a message, then look at it with `git show v1.0`.
5. Start a change, stash it, switch to a new branch and back, then pop the stash.

## Summary

- `git log` filters by date (`--since`/`--until`, with times), author, message (`--grep`), file (`-- file`) and content (`-S`); `-p` shows diffs.
- `git diff A B` compares any two commits or branches; `--stat` summarises.
- `git blame` shows which commit last changed each line; follow it with `git show`.
- Annotated tags (`git tag -a v1.0 -m ...`) permanently name releases.
- `git stash push -m ...` saves unfinished work; `git stash pop` brings it back.

## Key terms

- **git blame:** Shows the commit and author that last changed each line of a file.
- **Tag:** A fixed name for a specific commit, often a release version.
- **Annotated tag:** A tag that stores its own message, author and date.
- **Semantic versioning:** Numbering releases as MAJOR.MINOR.PATCH by the kind of change.
- **Stash:** A place to save uncommitted changes temporarily.
