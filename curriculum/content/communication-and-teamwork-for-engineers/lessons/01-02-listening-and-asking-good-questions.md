---
title: Listening and asking good questions
module: 1
position: 2
minutes: 25
objectives:
  - Use active listening to check that you've understood
  - Ask clarifying questions before starting work
  - Ask for help with context, what you tried, and expected and actual results
  - Recognise when you're asking about your attempted solution instead of your real goal
skills: [clear-writing]
sources:
  - title: "Go Wiki: How to ask for help"
    url: https://go.dev/wiki/HowToAsk
  - title: "Google Technical Writing One: Audience"
    url: https://developers.google.com/tech-writing/one/audience
  - title: "Mozilla: Bug Writing Guidelines"
    url: https://bugzilla.mozilla.org/page.cgi?id=bug-writing.html
---

## Why this matters

Many expensive mistakes in software start with a misunderstanding that nobody noticed: the engineer heard "export all users" and built it, when the manager meant "export the users in this filter". Both people were sure they agreed.

Communication goes in two directions. Before you can explain things well, you need to receive information well: listen carefully, check your understanding and ask the right questions. When you're stuck, how you ask for help decides whether you get an answer in five minutes or in two days.

## Active listening

**Active listening** means focusing on understanding the other person, rather than waiting for your turn to speak, and then showing what you understood so mistakes come out early.

Three habits make the difference:

1. **Give your attention.** Close the other window. In a call, don't type replies to other messages.
2. **Summarise back.** In your own words, repeat what you understood: "So the goal is that a customer can download their own invoices as PDF, not that support staff can export everyone's, right?"
3. **Ask about the gaps.** "What should happen if a customer has no invoices yet?"

Summarising back feels slow, but it's the cheapest bug fix there is. A misunderstanding caught in a two-minute conversation costs nothing; one caught after a week of coding costs a week.

## Clarifying questions before you start

When you receive a task, check that you can answer these before writing code:

| Question | Why it matters |
| --- | --- |
| What problem does this solve, and for whom? | Knowing the goal lets you choose a better solution than the one first suggested |
| How will we know it's done? | You need a clear finish line, ideally something you can test |
| What's out of scope? | Stops the task growing silently |
| When is it needed, and how important is it compared with my other work? | Lets you plan honestly |
| Who decides if something's unclear? | You'll know who to ask instead of guessing |

Ask these as **specific** questions, not "any details?". Specific questions get specific answers:

```text
Vague:    Can you tell me more about the export feature?
Specific: Should the export include deleted users? And is CSV enough, or do you also need Excel?
```

> [!TIP]
> Ask questions in writing when the answer is a decision someone else should be able to find later. A short message such as "Confirming: CSV only, deleted users excluded" creates a record.

## Asking for help well

Getting stuck is normal. Staying stuck for a day because you didn't want to bother anyone isn't. A common team rule is: try on your own for a fixed time (for example 30 to 60 minutes), then ask. But ask in a way that makes helping easy.

A good help request has five parts:

1. **Goal:** what you're trying to achieve, not just the step you're stuck on.
2. **What happens:** the exact error message or behaviour, copied, not paraphrased.
3. **What you expected** instead.
4. **What you tried** and what each attempt showed.
5. **Context:** versions, environment, and a small example or the relevant code.

```text
I'm trying to run the project's tests locally (goal).
`pytest` stops with: ModuleNotFoundError: No module named 'app' (what happens).
I expected the 42 tests to run, as they do in CI (expected).
I activated the virtual environment and ran `pip install -r requirements.txt`; same error.
Running `python -m pytest` works, though (tried).
Python 3.12 on Ubuntu 24.04 in WSL, branch main at commit 3f2a1c9 (context).
Any idea why plain `pytest` can't find the package?
```

This message can be answered in one reply. Notice the detail that `python -m pytest` works: it's a strong clue, and the writer only found it because they tried things before asking.

### Make a small example

For coding problems, the most useful thing you can include is a **minimal example**: the smallest piece of code that still shows the problem. The Go community's guide to asking for help asks for an example people can compile and run. Making one often solves the problem by itself, because cutting the code down shows you which part matters.

### Use numbers, not adjectives

"It's slow" or "it uses a lot of memory" can't be checked. "The page takes 8 seconds with 10,000 rows and under 1 second with 100" can. The Go guide makes the same point: give measurable constraints, such as an amount of data, instead of "needs to work fast".

## Ask about the goal, not only your attempt

Sometimes people ask how to make their chosen solution work, when a different approach would solve the real problem much more easily. This is often called the **XY problem**: you want to do X, you decided Y is the way, you got stuck on Y, and you ask only about Y.

```text
Y question: How do I get the last three characters of a file name in Python?
Real goal:  I want to check whether a file is a PDF.
Better:     The last three characters fail for ".jpeg" and "report.PDF". Checking the
            file's real type, or at least a case-insensitive extension, is more reliable.
```

Including your **goal** in every help request avoids this. Helpers can then say "there's an easier way" instead of helping you down the wrong road.

## Example

A new developer receives the task "Add a date filter to the orders page." Before starting, they write:

```text
Thanks! A few questions before I start on the orders date filter:
1. Filter by order date or delivery date?
2. A date range (from–to), or quick options like "last 7 days" too?
3. Should the filter be remembered when the user comes back to the page?
4. Is this needed for the Friday release, or next sprint?
My assumption if I don't hear back: order date, from–to range, not remembered, next sprint.
```

The last line is a useful habit: stating your assumptions lets work continue if the answer is slow, and makes it easy for the other person to correct you with one word.

## Try it

Rewrite this help request using the five parts. Invent reasonable details where needed.

```text
my code doesnt work, the login is broken, help pls
```

One possible answer:

```text
I'm adding "remember me" to the login form (goal). After my change, logging in with
correct details shows "Invalid CSRF token" (what happens) instead of opening the dashboard
(expected). It worked before I added the checkbox. I cleared cookies and tried two browsers,
same result (tried). The change is in my branch login-remember, file templates/login.html
(context). Could someone who knows our CSRF setup take a look?
```

## Summary

- Active listening: give attention, summarise back what you understood, and ask about gaps.
- Before starting a task, clarify the goal, the definition of done, the scope, the timing and who decides.
- Ask specific questions, and state your assumptions so work can continue.
- A good help request gives the goal, what happens, what you expected, what you tried and the context; include a minimal example and real numbers.
- Always mention your real goal to avoid the XY problem.

## Key terms

- **Active listening:** Focusing on understanding someone and checking that understanding by summarising it back.
- **Clarifying question:** A specific question that removes uncertainty about a task.
- **Minimal example:** The smallest piece of code or set of steps that still shows a problem.
- **XY problem:** Asking about your attempted solution (Y) instead of your real goal (X).
- **Assumption:** Something you believe is true but haven't confirmed; state it so others can correct it.
