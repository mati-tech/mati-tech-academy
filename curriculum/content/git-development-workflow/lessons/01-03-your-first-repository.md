---
title: Your first repository
module: 1
position: 3
minutes: 30
objectives:
  - Create a repository with git init
  - Explain the working directory, the staging area and the repository
  - Record changes with git add and git commit
  - Check the state and history with git status, git diff and git log
skills: [git-version-control]
sources:
  - title: "Pro Git, 2.1: Getting a Git Repository"
    url: https://git-scm.com/book/en/v2/Git-Basics-Getting-a-Git-Repository
  - title: "Pro Git, 2.2: Recording Changes to the Repository"
    url: https://git-scm.com/book/en/v2/Git-Basics-Recording-Changes-to-the-Repository
  - title: "Pro Git, 2.3: Viewing the Commit History"
    url: https://git-scm.com/book/en/v2/Git-Basics-Viewing-the-Commit-History
---

## Why this matters

Four commands, `init`, `status`, `add` and `commit`, cover most of what you'll do with Git every day. In this lesson you'll create a repository for a small project, a **tip calculator** that we'll keep developing for the rest of the course, and make your first commits. Type along: you learn Git with your fingers.

## Create a repository

Make a project folder and turn it into a repository:

```bash
mkdir tip-calculator
cd tip-calculator
git init
```

```text
Initialized empty Git repository in /home/anna/tip-calculator/.git/
```

`git init` creates the hidden `.git` folder where Git keeps the history. The folder is otherwise unchanged. (Never edit files inside `.git` by hand.)

`git status` is the command you'll run most. It tells you where you are and what has changed:

```bash
git status
```

```text
On branch main

No commits yet

nothing to commit (create/copy files and use "git add" to track)
```

## Add some files

In your editor, create two files in the folder. `README.md`:

```text
# Tip calculator

Works out the tip and total for a restaurant bill.
```

and `tip.py`:

```python
def tip(bill, percent):
    return bill * percent / 100


if __name__ == "__main__":
    print(tip(48.50, 15))
```

Now ask Git again:

```bash
git status
```

```text
On branch main

No commits yet

Untracked files:
  (use "git add <file>..." to include in what will be committed)
	README.md
	tip.py

nothing added to commit but untracked files present (use "git add" to track)
```

**Untracked** means Git sees the files but isn't keeping their history yet.

## Three areas

Git moves your changes through three places:

```text
 Working directory  ──git add──▶  Staging area  ──git commit──▶  Repository
 (the files you edit)            (the next commit)              (the saved history)
```

- The **working directory** is the files you see and edit.
- The **staging area** (also called the **index**) is where you assemble the next commit: you choose exactly which changes go in.
- The **repository** is the history of commits in `.git`.

Why the middle step? Because you often change several things at once, and good commits contain **one** logical change (next lesson). Staging lets you commit them separately.

## Stage and commit

```bash
git add README.md tip.py
git status
```

```text
On branch main

No commits yet

Changes to be committed:
  (use "git rm --cached <file>..." to unstage)
	new file:   README.md
	new file:   tip.py
```

`git add .` would stage everything in the current folder; naming files is more deliberate. Now save the snapshot with a message (`-m`):

```bash
git commit -m "Add tip calculator and README"
```

```text
[main (root-commit) 2d3a81d] Add tip calculator and README
 2 files changed, 9 insertions(+)
 create mode 100644 README.md
 create mode 100644 tip.py
```

`2d3a81d` is the start of the commit's ID (your IDs will be different: they're calculated from the content, author and time). `root-commit` means it's the first one.

## Look at the history

```bash
git log
```

```text
commit 2d3a81de3d2dcf9c83b08f916f28482f2241de61
Author: Anna Kim <anna@example.com>
Date:   Mon Mar 2 09:05:00 2026 +0300

    Add tip calculator and README
```

The full ID is 40 characters long; Git accepts any unique beginning, usually 7 characters. (If a long log fills the screen, press **q** to leave it.)

## Change, check, commit again

Running `tip.py` prints `7.275`: not a sensible amount of money. Edit `tip.py` so the function rounds to cents:

```python
def tip(bill, percent):
    return round(bill * percent / 100, 2)
```

See what Git noticed, and **exactly** what changed with `git diff`:

```bash
git status
git diff
```

```text
On branch main
Changes not staged for commit:
  (use "git add <file>..." to update what will be committed)
  (use "git restore <file>..." to discard changes in working directory)
	modified:   tip.py

no changes added to commit (use "git add" and/or "git commit -a")
diff --git a/tip.py b/tip.py
index fa2d982..5c68618 100644
--- a/tip.py
+++ b/tip.py
@@ -1,5 +1,5 @@
 def tip(bill, percent):
-    return bill * percent / 100
+    return round(bill * percent / 100, 2)
 
 
 if __name__ == "__main__":
```

Lines starting with `-` were removed, lines with `+` were added, and the others are context. Always read the diff before committing: it catches debugging leftovers and accidental changes. Then stage and commit:

```bash
git add tip.py
git commit -m "Round the tip to two decimals"
git log --oneline
```

```text
[main 71487e9] Round the tip to two decimals
 1 file changed, 1 insertion(+), 1 deletion(-)
71487e9 Round the tip to two decimals
2d3a81d Add tip calculator and README
```

`git log --oneline` shows one line per commit, newest first. The program now prints `7.28`.

## The everyday loop

```text
edit files → git status → git diff → git add <files> → git commit -m "message" → repeat
```

## Try it

1. Create the `tip-calculator` repository and make both commits.
2. Add a function `total(bill, percent)` that returns the bill plus the tip, and commit it. Check `git log --oneline`.
3. Change two files, but stage and commit only one of them. What does `git status` show afterwards?
4. Run `git diff --staged` after `git add` but before committing. What does it show that `git diff` doesn't?
5. Create a repository for a project of your own and make a first commit.

## Summary

- `git init` creates a repository; `git status` shows the current state.
- Changes move from the working directory, to the staging area (`git add`), to the repository (`git commit -m`).
- `git diff` shows unstaged changes line by line; `git diff --staged` shows what will be committed.
- `git log` (and `git log --oneline`) shows the history; commit IDs are unique and can be shortened.

## Key terms

- **Working directory:** The project files you see and edit.
- **Staging area (index):** Where the next commit is assembled.
- **Untracked file:** A file Git sees but doesn't keep history for yet.
- **Diff:** A line-by-line description of the differences between two versions.
- **Commit ID (hash):** A unique identifier calculated from a commit's content and details.
