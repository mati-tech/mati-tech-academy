---
title: Documentation and READMEs
module: 2
position: 3
minutes: 30
objectives:
  - Choose the right kind of documentation for what a reader needs
  - Write a README that gets a newcomer started
  - Write a pull request description that makes reviewing easy
  - Keep documentation close to the code and up to date
skills: [technical-documentation]
sources:
  - title: "Diátaxis: Start here"
    url: https://www.diataxis.fr/start-here/
  - title: "GitHub Docs: About READMEs"
    url: https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/about-readmes
  - title: "Google Engineering Practices: Writing good CL descriptions"
    url: https://google.github.io/eng-practices/review/developer/cl-descriptions.html
  - title: "Google Technical Writing One: Documents"
    url: https://developers.google.com/tech-writing/one/documents
---

## Why this matters

Every project you join, you'll start by reading its documentation, if it has any. Every project you leave, someone will continue from yours. Good documentation means a new team member is productive on day one instead of day ten, and that you don't answer the same question twenty times. It's also the first thing employers see when they open the GitHub projects on your CV.

## Four kinds of documentation

Documentation fails most often by mixing purposes: a "getting started" guide that turns into a list of every option, or a reference page full of stories. The **Diátaxis** framework, used by organisations such as Canonical for Ubuntu's documentation, divides documentation into four kinds by what the reader needs:

| Kind | Reader's need | Example |
| --- | --- | --- |
| **Tutorial** | "Teach me": learning by doing, guided step by step | "Build your first bot in 15 minutes" |
| **How-to guide** | "Help me do this task": a competent user with a goal | "How to add a new language to the app" |
| **Reference** | "Give me the facts": accurate, complete information to look up | A list of every configuration option and command |
| **Explanation** | "Help me understand": background and reasons | "Why we use event sourcing for orders" |

You don't need all four for a small project. But when you write a page, decide which **one** it is, and keep it to that job. Move background into an explanation, options into a reference, and so on.

## The README

A **README** is the front page of a project: the file named `README.md` that GitHub displays when someone opens the repository. GitHub's documentation describes it as the place to tell people why the project is useful, what they can do with it and how to use it, and lists what it typically contains:

- what the project does;
- why the project is useful;
- how users can get started;
- where users can get help;
- who maintains and contributes to the project.

A practical structure:

```text
# Project name

One or two sentences: what it is and who it's for.

## Features
- 3 to 6 bullet points.

## Getting started
### Requirements
### Install
1. Numbered steps, each a command or action.
2. ...
### Run
The command, and what you should see.

## Usage
The most common tasks, with examples.

## Configuration
Settings and environment variables (or a link to a reference page).

## Contributing / Getting help
How to report bugs, ask questions, and run the tests.

## License
```

Rules that make a README work:

1. **Test the getting-started steps** on a clean machine or a fresh folder. Most broken READMEs fail here: a missing step that the author's computer didn't need.
2. **Show expected output**, so readers know they succeeded.
3. **Put the most common path first.** Rare options go in a reference section or another page.
4. **Keep it current.** A wrong README is worse than a short one.

> [!TIP]
> Ask someone who has never seen your project to follow your README while you watch silently. Every place they hesitate is a sentence you need to add.

## Pull request descriptions

A **pull request** (PR) asks your team to review and merge a change. Its description is the reviewer's starting point, and later it becomes history that explains **why** the code is the way it is. Google's engineering practices for change descriptions say:

- The **first line** is a short summary of what the change does, written as a command ("Add…", "Fix…", "Delete…", not "Adding…"), followed by a blank line.
- The **body** explains the problem being solved, why this approach was chosen, and any shortcomings, with links to bugs or design docs. It should give future readers enough context, because external links may stop working.

A template that covers what reviewers need:

```text
Fix invoice download for orders placed before 2026

Problem: orders created before 1 January 2026 have no tax_region value, so the invoice
template crashed with Error 500 (bug #1287).

Change: the template now falls back to the customer's billing country when tax_region is
missing. Old orders get the same tax text they had when they were created.

Testing: added tests for orders with and without tax_region; downloaded 20 old invoices on
staging and compared them with the archived PDFs.

Not included: filling in tax_region for old orders in the database (separate ticket #1290).
```

Small pull requests with clear descriptions get reviewed faster and more carefully. If a description needs many paragraphs to explain unrelated changes, split the pull request.

## Comments in code

Code shows **what** happens; comments should explain **why**, when the reason isn't obvious:

```python
# Retry up to 3 times: the payment provider returns 503 for a few seconds
# during its nightly maintenance (support ticket PP-4471).
for attempt in range(3):
    ...
```

A comment that only repeats the code ("add 1 to i") adds nothing and goes out of date. If code needs a long comment to be understood, consider making the code itself clearer first.

## Keep documentation with the code

Documentation that lives far from the code (an old wiki page, a document on someone's laptop) quickly goes out of date. Many teams keep docs in the same repository as the code, written in Markdown, and update them **in the same pull request** that changes the behaviour. A reviewer can then check both together. This approach is often called **docs as code**.

## Example: a README for a small tool

```text
# rates-bot

A Telegram bot that sends the day's ruble exchange rates to a group every morning at 09:00.

## Getting started

Requirements: Python 3.12, a Telegram bot token (from @BotFather).

1. Clone the repository and enter the folder:
   git clone https://github.com/example/rates-bot && cd rates-bot
2. Create a virtual environment and install dependencies:
   python3 -m venv .venv && . .venv/bin/activate && pip install -r requirements.txt
3. Copy the example settings and add your token:
   cp .env.example .env   (then edit BOT_TOKEN and CHAT_ID)
4. Run it:
   python bot.py
   You should see: "Bot started, next message at 09:00".

## Usage
- /rates sends the current rates immediately.
- /time 08:30 changes the daily time.

## Getting help
Open an issue on GitHub with the steps you followed and the full error message.
```

(The repository address and bot are invented for this example.)

## Try it

1. Open the README of a project you use or have built. Which of GitHub's five points (what, why, getting started, help, maintainers) are missing?
2. Classify each page into a Diátaxis kind: (a) "Configuration options" (a table of every setting); (b) "Deploying to a new server"; (c) "Your first project: a to-do app"; (d) "Why we chose PostgreSQL".
3. Rewrite this PR title as a good first line: "some fixes".

Answers: 2. (a) reference, (b) how-to guide, (c) tutorial, (d) explanation. 3. Depends on the change, but specific and imperative, for example "Fix crash when cart is empty and add test".

## Summary

- Decide which kind each page is (tutorial, how-to guide, reference or explanation) and keep it to that job.
- A README says what the project does, why it's useful, how to get started, where to get help and who maintains it; test the getting-started steps.
- A pull request description starts with a short imperative summary and explains the problem, the approach, the testing and what's not included.
- Comments explain why, not what.
- Keep documentation next to the code and update it in the same pull request.

## Key terms

- **README:** The front-page document of a project, usually `README.md`.
- **Tutorial:** Documentation that teaches by guiding a learner through doing something.
- **How-to guide:** Documentation that helps a competent user complete a specific task.
- **Reference:** Accurate, complete technical information for looking things up.
- **Explanation:** Documentation that gives background and reasons.
- **Docs as code:** Keeping documentation in the code repository and changing it with the code.
