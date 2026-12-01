---
title: Why version control?
module: 1
position: 1
minutes: 20
objectives:
  - Explain the problems version control solves, for one person and for teams
  - Describe what a commit and a repository are
  - Distinguish Git from GitHub and similar hosting services
  - Explain what "distributed" version control means
skills: [git-version-control]
sources:
  - title: "Pro Git, 1.1: About Version Control"
    url: https://git-scm.com/book/en/v2/Getting-Started-About-Version-Control
  - title: "Pro Git, 1.3: What is Git?"
    url: https://git-scm.com/book/en/v2/Getting-Started-What-is-Git%3F
  - title: "GitHub Docs: About GitHub and Git"
    url: https://docs.github.com/en/get-started/start-your-journey/about-github-and-git
---

## Why this matters

Have you ever had files called `report-final.docx`, `report-final-2.docx` and `report-final-REALLY-final.docx`? Or broken something that worked yesterday and wished you could go back? Or emailed code back and forth with a classmate and lost someone's changes? **Version control** solves all of these. Almost every software team in the world uses it, mostly with a tool called **Git**, and it's often the first thing a new developer is expected to know.

## What version control does

A **version control system** records changes to a set of files over time, so you can:

| Need | What version control gives you |
| --- | --- |
| **History** | Every saved version, with who changed what, when, and why |
| **Undo** | Go back to any earlier version of one file or the whole project |
| **Experiments** | Try an idea on a separate **branch** without touching the working version |
| **Collaboration** | Several people change the same project at the same time, and their work is combined safely |
| **Backup** | Copies of the whole history on other computers and servers |
| **Accountability** | Find which change introduced a bug, and why it was made |

It isn't only for code: documentation, configuration files, websites, data files and even books are kept in Git.

## Repositories and commits

Two words you'll use constantly:

- A **repository** (or **repo**) is a project folder plus its complete history. Git keeps the history in a hidden `.git` folder inside the project.
- A **commit** is a saved snapshot of the project at one moment, with a message describing the change, the author, and the date. Each commit has a unique ID, such as `71487e9`, and points to the commit before it.

The history is a chain of commits:

```text
2d3a81d ── 71487e9 ── c4f9e10
"Add tip     "Round the   "Add a total
calculator"  tip"         function"
```

Unlike pressing Save in an editor, **you decide** when to commit, and you describe each commit. A good history reads like a diary of the project.

## Git and GitHub are different things

| | Git | GitHub (and GitLab, Bitbucket, Gitea…) |
| --- | --- | --- |
| What it is | A version control **program** that runs on your computer | A **website** that hosts Git repositories online |
| Works offline? | Yes | No |
| Made by | Linus Torvalds in 2005 for Linux kernel development; free and open source | Companies and communities offering hosting plus extra features |
| Gives you | Commits, branches, history, merging | Sharing, pull requests, code review, issues, automation (CI) |

You can use Git without GitHub. GitHub is one popular place to share Git repositories and work on them together; this course uses it because it's the most widely used, but the same ideas work on GitLab and others.

## Distributed version control

Git is **distributed**: every copy of a repository (on your laptop, a colleague's laptop, GitHub) contains the **full history**. That means:

- you can commit, look at history and create branches **without a network connection**;
- there's no single point of failure: if the server disappears, every clone is a complete backup;
- you **share** work deliberately, by pushing your commits to another copy and pulling theirs.

```text
 Anna's laptop          GitHub            Ben's laptop
 (full history) ⇄  (full history)  ⇄  (full history)
          push / pull         push / pull
```

## Try it

1. Think of a project of yours (code, a thesis, a website). Describe a moment when version control would have saved you time or work.
2. In your own words, explain the difference between Git and GitHub to a friend who doesn't program.
3. Why can you look at a Git project's whole history on a plane with no internet?

## Summary

- Version control records the history of files, so you can undo, experiment on branches, collaborate and see who changed what and why.
- A repository is a project with its history; a commit is a described snapshot with a unique ID.
- Git is the program; GitHub is a website that hosts Git repositories and adds collaboration tools.
- Git is distributed: every clone has the full history and works offline.

## Key terms

- **Version control:** Recording changes to files over time so earlier versions can be recalled.
- **Repository:** A project together with its complete version history.
- **Commit:** A saved snapshot of the project with a message, author and date.
- **Git:** A free, open-source distributed version control system.
- **GitHub:** A website for hosting and collaborating on Git repositories.
