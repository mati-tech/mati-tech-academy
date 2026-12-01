---
title: Resolving conflicts
module: 2
position: 2
minutes: 30
objectives:
  - Explain when and why merge conflicts happen
  - Read conflict markers and decide on the correct result
  - Resolve a conflict, finish the merge, or abort it
  - Reduce how often conflicts happen
skills: [git-branching]
sources:
  - title: "Pro Git, 3.2: Basic Merge Conflicts"
    url: https://git-scm.com/book/en/v2/Git-Branching-Basic-Branching-and-Merging
  - title: "Git documentation: git-merge (How conflicts are presented)"
    url: https://git-scm.com/docs/git-merge
  - title: "VS Code documentation: Merge conflicts"
    url: https://code.visualstudio.com/docs/sourcecontrol/overview
---

## Why this matters

Sooner or later, two branches change **the same lines** of the same file, and Git can't know which version you want. That's a **merge conflict**. Conflicts are normal, not a sign that something broke, and resolving them takes a minute once you know how to read them. Many beginners panic and start deleting folders; after this lesson, you won't.

## Creating a conflict

Two changes to the tip calculator's output happen at the same time. On a branch, the output gets a currency (`-a` stages every changed tracked file, so `commit -am` adds and commits in one step):

```bash
git switch -c show-currency
```

Change the two `print` lines in `tip.py` to:

```python
    print("Tip: EUR", tip(48.50, 15))
    print("Total: EUR", total(48.50, 15))
```

```bash
git commit -am "Show the currency in the output"
git switch main
```

Meanwhile on `main`, someone formats the same two lines to always show two decimals:

```python
    print(f"Tip: {tip(48.50, 15):.2f}")
    print(f"Total: {total(48.50, 15):.2f}")
```

```bash
git commit -am "Always show two decimals in the output"
```

Now merge:

```bash
git merge show-currency
```

```text
Auto-merging tip.py
CONFLICT (content): Merge conflict in tip.py
Automatic merge failed; fix conflicts and then commit the result.
```

## Where you are now

```bash
git status
```

```text
On branch main
You have unmerged paths.
  (fix conflicts and run "git commit")
  (use "git merge --abort" to abort the merge)

Unmerged paths:
  (use "git add <file>..." to mark resolution)
	both modified:   tip.py

no changes added to commit (use "git add" and/or "git commit -a")
```

Git merged everything it could and stopped with the merge **in progress**. `git status` lists the conflicted files ("both modified") and tells you your two ways out.

## Reading conflict markers

Open the file:

```bash
cat tip.py
```

```text
...
if __name__ == "__main__":
<<<<<<< HEAD
    print(f"Tip: {tip(48.50, 15):.2f}")
    print(f"Total: {total(48.50, 15):.2f}")
=======
    print("Tip: EUR", tip(48.50, 15))
    print("Total: EUR", total(48.50, 15))
>>>>>>> show-currency
```

| Marker | Meaning |
| --- | --- |
| `<<<<<<< HEAD` | Start of **your** version: the branch you're on (`main`) |
| `=======` | Divider |
| `>>>>>>> show-currency` | End of **their** version: the branch you're merging in |

Everything outside the markers merged cleanly.

## Option 1: abort

If you're not ready, or you merged the wrong branch, go back to exactly how things were before the merge:

```bash
git merge --abort
git status
```

```text
On branch main
nothing to commit, working tree clean
```

## Option 2: resolve

Start the merge again:

```bash
git merge show-currency
```

Now decide what the code **should** be. That might be your version, their version, or (very often) a combination. Here both changes are good: we want two decimals **and** the currency. Edit the file so that the whole block, markers included, becomes:

```python
    print(f"Tip: {tip(48.50, 15):.2f} EUR")
    print(f"Total: {total(48.50, 15):.2f} EUR")
```

Delete **all** the marker lines. Run the program to check it works. Then tell Git the conflict is resolved by staging the file, and finish the merge:

```bash
git add tip.py
git status
git commit --no-edit
git log --oneline --graph -5
```

```text
On branch main
All conflicts fixed but you are still merging.
  (use "git commit" to conclude merge)

Changes to be committed:
	modified:   tip.py

[main 1537be4] Merge branch 'show-currency'
*   1537be4 Merge branch 'show-currency'
|\  
| * 0a0b8e5 Show the currency in the output
* | a204294 Always show two decimals in the output
|/  
*   f7674f9 Merge branch 'add-tests'
...
```

`--no-edit` keeps the message Git prepared ("Merge branch 'show-currency'"); plain `git commit` opens your editor with that message so you can add notes about how you resolved the conflict.

> [!WARNING]
> Never commit a file that still contains `<<<<<<<`, `=======` or `>>>>>>>`. Search for them before committing (`git diff --check` warns about leftover markers), and run the program or tests after resolving.

## Using an editor

VS Code highlights conflicts and shows buttons above each one: **Accept Current Change** (yours), **Accept Incoming Change** (theirs), **Accept Both Changes**, and a **merge editor** that shows both versions side by side with the result below. They only edit the file for you: you still need to check the result, `git add` and commit.

## Fewer, smaller conflicts

- **Merge or pull from main often**, so your branch never drifts far.
- **Keep branches short-lived** and changes small.
- **Talk to your team** before large changes to shared files, such as renaming things everywhere or reformatting a whole file.
- **Agree on formatting tools** (such as Black for Python or Prettier for JavaScript) so whitespace and style changes don't cause conflicts.

## Try it

1. Recreate the conflict in your tip calculator and resolve it by combining both changes.
2. Create another conflict and abort the merge with `git merge --abort`. Check with `git status` that nothing changed.
3. Create a conflict in `README.md` where you keep **only** the incoming version.
4. Open a conflicted file in VS Code and try its merge buttons.
5. Why does it make sense that conflicts are only reported when the **same lines** change, not when the same file changes?

## Summary

- A conflict happens when two branches change the same lines; Git stops the merge and marks the file.
- `<<<<<<< HEAD` … `=======` … `>>>>>>> branch` show your version and theirs.
- Resolve by editing to the correct result, removing all markers, testing, `git add`, then `git commit`.
- `git merge --abort` returns to the state before the merge.
- Merge often, keep branches small, and agree on formatting to avoid conflicts.

## Key terms

- **Merge conflict:** A situation where Git can't combine changes automatically because both sides changed the same lines.
- **Conflict markers:** The lines Git inserts to show the competing versions.
- **Unmerged path:** A file with an unresolved conflict.
- **Abort:** Cancelling an in-progress merge and returning to the previous state.
