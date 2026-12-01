---
title: Pull requests and code review
module: 3
position: 2
minutes: 35
objectives:
  - Follow the GitHub flow from branch to merged pull request
  - Open a clear pull request and link it to an issue
  - Review someone else's code helpfully, and respond to review feedback
  - Choose a merge method, clean up afterwards, and protect the main branch
skills: [github-collaboration]
sources:
  - title: "GitHub Docs: GitHub flow"
    url: https://docs.github.com/en/get-started/using-github/github-flow
  - title: "GitHub Docs: About pull requests"
    url: https://docs.github.com/en/pull-requests/collaborating-with-pull-requests/proposing-changes-to-your-work-with-pull-requests/about-pull-requests
  - title: "GitHub Docs: Reviewing proposed changes in a pull request"
    url: https://docs.github.com/en/pull-requests/collaborating-with-pull-requests/reviewing-changes-in-pull-requests/reviewing-proposed-changes-in-a-pull-request
  - title: "GitHub Docs: About merge methods on GitHub"
    url: https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/configuring-pull-request-merges/about-merge-methods-on-github
  - title: "Google Engineering Practices: How to do a code review"
    url: https://google.github.io/eng-practices/review/reviewer/
---

## Why this matters

On almost every team, nobody pushes straight to `main`. Changes arrive as **pull requests** (PRs): a proposal to merge a branch, where teammates review the code, automated tests run, and the discussion is recorded next to the change. Pull requests catch bugs, spread knowledge across the team, and are also how you contribute to open-source projects. Reviewing well and receiving reviews well are skills employers value as much as writing code.

## The GitHub flow

```text
1. Update main  →  2. Create a branch  →  3. Commit and push
       ↑                                         ↓
 7. Delete the branch  ←  6. Merge  ←  5. Review and fix  ←  4. Open a pull request
```

The rule behind it: `main` always works, and every change reaches it through a reviewed pull request.

## 1–3: branch, commit, push

Start from an up-to-date `main`:

```bash
git switch main
git pull
git switch -c add-tip-table
```

Add a small feature: print the tip for some common percentages. In `tip.py`, below the line that prints the total:

```python
    for percent in (10, 15, 20):
        print(f"{percent}%: {tip(48.50, percent):.2f} EUR")
```

Commit and push the **branch**:

```bash
git add tip.py
git commit -m "Print a table of tips for common percentages"
git push -u origin add-tip-table
```

```text
[add-tip-table 203d2c1] Print a table of tips for common percentages
 1 file changed, 2 insertions(+)
To github.com:anna/tip-calculator.git
 * [new branch]      add-tip-table -> add-tip-table
branch 'add-tip-table' set up to track 'origin/add-tip-table'.
```

## 4: open the pull request

On GitHub, a banner offers **Compare & pull request** for the branch you just pushed (or use **Pull requests → New pull request**, or `gh pr create` in the terminal). Choose `main` as the base and your branch as the compare branch, then write:

- **A clear title**, like a good commit summary: "Print a table of tips for common percentages".
- **A description** that answers: what does this change, why, and how can a reviewer check it? Screenshots help for visual changes.
- **A link to the issue** it solves: writing `Closes #12` closes issue 12 automatically when the PR is merged.

```text
Adds a small table to the program's output showing the tip at 10%, 15% and 20%,
so users can compare without running the program three times.

How to test: run `python tip.py` and check the three new lines.

Closes #12
```

Keep pull requests **small**: one feature or fix. A 50-line PR gets a careful review in minutes; a 2,000-line PR gets "looks good to me" and hides bugs. If work isn't ready but you want early feedback, open it as a **draft** pull request.

## 5: review

Reviewers open the **Files changed** tab, comment on specific lines, and finish with **Review changes**: **Comment**, **Approve**, or **Request changes**. They can also propose an exact edit as a **suggestion** that the author applies with one click.

### Reviewing well

| Do | Avoid |
| --- | --- |
| Check correctness, readability, tests, security (module 4 of the Cybersecurity course) and whether it solves the problem | Rewriting the code in your own personal style |
| Comment on the **code**, not the person: "This loop runs twice for each item; could we…?" | "Why would you do it this way?" |
| Explain **why**, and point to docs or examples | Bare "wrong" or "no" |
| Say what's good, too | Only criticism |
| Mark small points clearly, e.g. "nit: typo in comment" | Blocking a PR over trivial preferences |
| Review promptly; a PR waiting days slows the whole team | Leaving reviews for later and forgetting |

### Responding to a review

- Assume good intent; a review is about the code, not about you.
- Fix what you agree with **by pushing new commits to the same branch**: the pull request updates automatically. (Commit, then `git push`; no new PR needed.)
- If you disagree, explain why, politely, and be open to being wrong. If a discussion goes in circles, talk in person or on a call.
- Reply to or resolve each comment so reviewers can see what changed.

## 6: merge

Once approved and the automated checks pass (module 4), someone clicks **Merge pull request**. GitHub offers up to three methods:

| Method | Result on main | Typical use |
| --- | --- | --- |
| **Create a merge commit** | All the branch's commits, plus a merge commit | Keeps the full history of how the work happened |
| **Squash and merge** | One single commit containing all the changes | Tidy history; good when a branch has many small "fix typo" commits |
| **Rebase and merge** | The branch's commits replayed onto main, no merge commit | Straight history while keeping individual commits |

Teams usually agree on one method and can restrict the others in the repository settings.

## 7: clean up

Delete the branch on GitHub (there's a button after merging; repositories can do it automatically). Then update your local copy and remove the merged branch:

```bash
git switch main
git pull
git log --oneline -3
git branch -d add-tip-table
git fetch --prune
git branch -a
```

```text
Updating bd47b4f..74d5c61
Fast-forward
 tip.py | 2 ++
 1 file changed, 2 insertions(+)
74d5c61 Merge pull request #1 from anna/add-tip-table
203d2c1 Print a table of tips for common percentages
bd47b4f Add tip percent check
Deleted branch add-tip-table (was 203d2c1).
From github.com:anna/tip-calculator
 - [deleted]         (none)     -> origin/add-tip-table
* main
  remotes/origin/main
```

`git fetch --prune` removes your local records of remote branches that no longer exist; `git branch -a` lists local and remote branches.

## Protecting main

In the repository's **Settings → Branches** (branch protection rules or rulesets), a team can require that changes to `main`:

- arrive through a pull request, with at least one approving review;
- pass required status checks, such as the automated tests (module 4);
- can't be force-pushed or deleted.

Then the GitHub flow isn't just a habit: GitHub enforces it.

## Contributing to projects you can't push to: forks

For open-source projects, you usually don't have permission to push branches. Instead you **fork** the repository (your own copy on GitHub), push your branch to your fork, and open a pull request from your fork to the original. Read the project's `CONTRIBUTING.md` first: it explains how they like contributions.

## Try it

1. Push your tip calculator to GitHub (lesson 3.1), create an issue "Show tips for common percentages", and complete the whole GitHub flow with a pull request that closes it.
2. Ask a classmate to review your pull request, or review theirs, using at least one line comment and one suggestion.
3. Push a second commit to the same branch after the review. What happens to the pull request?
4. Try a squash merge on another small pull request and compare the history on `main` with the merge-commit version.
5. Turn on a branch protection rule (or ruleset) for `main` that requires a pull request. Then try to push straight to `main`.

## Summary

- GitHub flow: update main, branch, commit, push, open a pull request, review, merge, delete the branch.
- Good pull requests are small, with a clear title, a description of what, why and how to test, and `Closes #N` for issues.
- Review the code kindly and specifically; respond to reviews by pushing more commits to the same branch.
- Merge with a merge commit, squash, or rebase; then pull main, delete the branch and `git fetch --prune`.
- Branch protection enforces reviews and checks; forks let you contribute without push access.

## Key terms

- **Pull request:** A proposal to merge one branch into another, with review and discussion.
- **Code review:** Teammates reading and commenting on changes before they're merged.
- **Draft pull request:** A pull request marked as not yet ready for final review.
- **Squash merge:** Combining all of a branch's commits into one when merging.
- **Branch protection:** Repository rules that restrict how a branch can be changed.
- **Fork:** Your own copy of someone else's repository on GitHub.
