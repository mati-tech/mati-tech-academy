---
title: Keeping secrets out
module: 3
position: 3
minutes: 30
objectives:
  - Write a .gitignore for secrets, generated files and editor clutter
  - Keep configuration secrets in environment variables with a committed example file
  - Stop tracking a file that was committed by mistake
  - Respond correctly when a secret has been committed or pushed
skills: [github-collaboration]
sources:
  - title: "Pro Git, 2.2: Ignoring Files"
    url: https://git-scm.com/book/en/v2/Git-Basics-Recording-Changes-to-the-Repository
  - title: "Git documentation: gitignore"
    url: https://git-scm.com/docs/gitignore
  - title: "github/gitignore: a collection of .gitignore templates"
    url: https://github.com/github/gitignore
  - title: "GitHub Docs: Removing sensitive data from a repository"
    url: https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/removing-sensitive-data-from-a-repository
  - title: "GitHub Docs: About push protection"
    url: https://docs.github.com/en/code-security/secret-scanning/introduction/about-push-protection
---

## Why this matters

Automated bots scan public repositories for passwords and API keys all the time, and leaked cloud keys can be abused within minutes to run up huge bills or steal data. Committing a secret is one of the most common and expensive beginner mistakes. Repositories also fill up with junk: caches, virtual environments, editor settings. A good `.gitignore` and a few habits prevent both.

## What not to commit

| Don't commit | Examples | Why |
| --- | --- | --- |
| **Secrets** | `.env` files, API keys, passwords, private keys, cloud credentials | Anyone with the repository (or its history) gets them |
| **Generated files** | `__pycache__/`, `*.pyc`, `node_modules/`, build output (`dist/`, `build/`) | They can be recreated, they're big, and they cause pointless conflicts |
| **Virtual environments** | `venv/`, `.venv/` | Machine-specific; recreate them from `requirements.txt` |
| **Personal or system files** | `.vscode/` (often), `.DS_Store` (macOS), `Thumbs.db` (Windows) | They're about your computer, not the project |
| **Large binaries and data** | Videos, datasets, database files | Git keeps every version forever; use dedicated storage |

## .gitignore

A file called `.gitignore` in the project's root lists patterns of files Git should ignore. In the tip calculator, after creating a `.env` file, running Python (which makes `__pycache__/`) and creating a virtual environment, `git status` shows clutter:

```bash
git status --short
```

```text
?? .env
?? __pycache__/
?? venv/
```

Create `.gitignore`:

```text
# Secrets
.env

# Python
__pycache__/
*.pyc
venv/
.venv/

# Editors and operating systems
.vscode/
.DS_Store
```

and commit it, because the whole team should share it:

```bash
git status --short
git add .gitignore
git commit -m "Ignore secrets, caches and virtual environments"
```

```text
?? .gitignore
[main d290832] Ignore secrets, caches and virtual environments
 1 file changed, 12 insertions(+)
 create mode 100644 .gitignore
```

Only `.gitignore` itself is left to add; everything else is now ignored.

| Pattern | Matches |
| --- | --- |
| `.env` | Any file or folder named `.env`, anywhere |
| `*.pyc` | All files ending in `.pyc` |
| `venv/` | Folders named `venv` (the trailing `/` means folders only) |
| `/build` | `build` only in the project's root folder |
| `!keep.log` | Exception: don't ignore `keep.log`, even if an earlier pattern matches it |
| `# text` | A comment |

`git check-ignore -v` explains which rule ignores a file, handy when something is unexpectedly ignored (or isn't):

```bash
git check-ignore -v .env venv/bin/python
```

```text
.gitignore:2:.env	.env
.gitignore:7:venv/	venv/bin/python
```

GitHub's `github/gitignore` repository has ready-made templates for most languages and tools, and you can choose one when creating a repository on GitHub. For files that only **you** create (your editor's files), you can also keep a personal global ignore file, set with `git config --global core.excludesFile ~/.gitignore_global`.

## Secrets in environment variables

Code reads secrets from **environment variables**, not from the source code (the same rule as in the SQL and Cybersecurity courses):

```python
import os

api_key = os.environ.get("EXCHANGE_API_KEY")
if api_key is None:
    raise SystemExit("Set EXCHANGE_API_KEY first (see .env.example)")
```

For local development, put the real values in a `.env` file that's ignored, and load it with a library such as `python-dotenv`. Then commit a **`.env.example`** file with the same variable names and fake values, so others know what to set:

```text
EXCHANGE_API_KEY=replace-with-your-key
```

```bash
git add .env.example
git commit -m "Add example environment file"
```

```text
[main 14fb097] Add example environment file
 1 file changed, 1 insertion(+)
 create mode 100644 .env.example
```

On servers and in CI, set the variables in the platform's settings instead (GitHub has **repository secrets** for Actions, module 4).

## Stopping tracking a file

`.gitignore` only affects **untracked** files. If a file is already committed, ignoring it later changes nothing. Suppose someone committed `settings.json`, which contains an API key:

```bash
git add settings.json
git commit -m "Add settings"
```

To stop tracking it but keep your local copy, remove it from the index with `--cached`, ignore it, and commit:

```bash
git rm --cached settings.json
echo "settings.json" >> .gitignore
git add .gitignore
git commit -m "Stop tracking settings.json"
git status --short
```

```text
rm 'settings.json'
[main a495e9c] Stop tracking settings.json
 2 files changed, 1 insertion(+), 4 deletions(-)
 delete mode 100644 settings.json
```

The file still exists on your computer, and `git status` no longer mentions it. **But the secret is still in the history:**

```bash
git log --oneline -S "sk_test_" -- settings.json
```

```text
a495e9c Stop tracking settings.json
0e87c81 Add settings
```

Anyone can run `git show 0e87c81` and read the key.

## If you commit a secret

> [!WARNING]
> Treat any secret that reached a commit as **compromised**, especially if it was pushed. The first step is always to **revoke or rotate** it: create a new key at the provider and disable the old one. Cleaning the history does not un-leak a key that someone may already have copied.

Then:

1. **Not pushed yet?** Remove it from the commit before anyone sees it: if it's the last commit, `git rm --cached` the file (or edit it) and `git commit --amend`; for older commits, ask for help or reset and redo the commits.
2. **Pushed?** After rotating, you can rewrite the history to remove the file using a tool such as `git filter-repo`, then force-push, and every collaborator must re-clone. GitHub's guide "Removing sensitive data from a repository" explains the steps. Often, rotating the key and moving on is the practical choice.
3. **Prevent it next time:** `.gitignore` from the start, `.env.example` instead of real values, reviewing `git diff --staged` before each commit, and secret scanning. GitHub's **push protection** can block pushes that contain recognised secrets; it's enabled by default for public repositories.

## Try it

1. Add a `.gitignore` to your tip calculator for Python, then create a `.env` file and a `__pycache__` folder and check that `git status` ignores them.
2. Use `git check-ignore -v` on an ignored file and explain its output.
3. Commit a file by mistake, then stop tracking it with `git rm --cached` while keeping it on disk.
4. Find the GitHub `.gitignore` template for a language you use. What does it ignore that you wouldn't have thought of?
5. A classmate pushed a real API key to a public repository yesterday and deleted it today in a new commit. Write down what they should do, in order.

## Summary

- Don't commit secrets, generated files, virtual environments, personal files or large binaries.
- `.gitignore` patterns stop untracked files from being added; commit the `.gitignore`.
- Secrets go in environment variables; commit `.env.example`, never `.env`.
- `git rm --cached` stops tracking a committed file, but it stays in the history.
- A committed secret is compromised: rotate it first, then clean up and prevent repeats.

## Key terms

- **.gitignore:** A file listing patterns of files Git should not track.
- **Environment variable:** A setting given to a program from outside its code.
- **.env.example:** A committed template showing which environment variables a project needs, with fake values.
- **Untrack:** Remove a file from Git's tracking without deleting it (git rm --cached).
- **Rotate a secret:** Replace a credential with a new one and disable the old one.
- **Push protection:** GitHub's check that blocks pushes containing recognised secrets.
