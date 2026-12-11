---
title: Bug reports and tickets
module: 2
position: 2
minutes: 25
objectives:
  - Write a bug report with a clear summary, steps to reproduce, and expected and actual results
  - Tell severity and priority apart
  - Write a ticket or user story with clear acceptance criteria
skills: [technical-documentation]
sources:
  - title: "Mozilla: Bug Writing Guidelines"
    url: https://bugzilla.mozilla.org/page.cgi?id=bug-writing.html
  - title: "Agile Alliance Glossary: User Stories"
    url: https://agilealliance.org/glossary/user-story
  - title: "Martin Fowler: Given When Then"
    url: https://martinfowler.com/bliki/GivenWhenThen.html
---

## Why this matters

A bug that can't be reproduced usually can't be fixed. And a task that isn't clearly described usually gets built wrong, or never finished, because nobody knows what "done" means. Bug reports and tickets are the most common technical documents you'll write, and the people who write them well are valued in every team: developers, testers, support staff and managers alike.

## A good bug report

Mozilla, which receives bug reports for Firefox from people all over the world, publishes guidelines for writing them. The core parts are:

| Part | What to write |
| --- | --- |
| **Summary** (title) | A short, specific description of the problem, about 10 words. Describe the problem, not your proposed fix. |
| **Environment** | Version of the software, operating system, browser, device: whatever might matter. |
| **Steps to reproduce** | Numbered, precise, minimal steps that make the bug happen, starting from a known state. |
| **Expected result** | What should have happened. |
| **Actual result** | What did happen, including exact error messages. |
| **Extra information** | Screenshots, logs, how often it happens, whether it worked before. |

Mozilla calls the steps to reproduce the most important part. If a developer can follow your steps and see the bug themselves, they're halfway to fixing it.

### Write the summary like a search query

Others will look for your bug before filing their own, so the summary should contain the words they'd search for.

| Weak summary | Strong summary |
| --- | --- |
| Doesn't work | Search returns no results when query contains an apostrophe |
| URGENT!!! Checkout broken | Checkout button does nothing on iPhone Safari 18 |
| Add try/catch to upload function | Uploading a photo over 10 MB shows a blank page |

The last row shows a common mistake: the weak version proposes a fix. The person reading may know a better fix; describe the **problem**.

### Steps to reproduce: precise and minimal

```text
Steps to reproduce:
1. Log in as a customer account with at least one order (test account: demo-customer).
2. Open My orders.
3. Click "Download invoice" on any order from before 1 January 2026.

Expected result: a PDF invoice downloads.
Actual result:   a page with "Error 500 - Internal Server Error". Orders from 2026 work fine.
Frequency:       every time (tried 5 orders, 2 browsers).
```

- Start from a **known state** (logged in as which kind of user, with what data).
- Include the detail that **narrows the cause**: here, only orders from before 2026 fail. That single line could save the developer an hour.
- Remove unnecessary steps. If the bug happens without step 4, delete step 4.

### Other habits

- **One bug per report.** Two problems in one report means one gets forgotten when the other is fixed.
- **Search for duplicates first.** If it's already reported, add your new details there instead.
- **Facts, not guesses**, in expected and actual results. If you have a theory about the cause, add it separately and label it as a guess.
- **Never paste passwords, personal data or secret keys** into a bug report. Use test accounts and remove sensitive values from logs.

## Severity and priority

Teams often rate bugs on two different scales:

- **Severity:** how bad the effect is. Data loss or a security hole is critical; a typo is minor.
- **Priority:** how soon the team will fix it, which also depends on how many people it affects and business needs.

They often differ. A typo in the company name on the home page has low severity but may have high priority. A crash in a feature that three people use once a year may be severe but low priority. When you report, state the **impact** honestly ("blocks all customers from paying" or "cosmetic"), and let whoever plans the work set the priority.

## Tickets and user stories

Not every ticket is a bug. Work items for new features or changes are often written as **user stories**: a short description from the point of view of the person who benefits. The Agile Alliance glossary describes the widely used template:

```text
As a <type of user>, I want <goal>, so that <reason>.
```

```text
As a customer, I want to download my invoices as PDF files,
so that I can send them to my accountant without contacting support.
```

The "so that" part is important. It tells the team **why**, which lets them suggest better solutions and make good decisions about details nobody wrote down.

### Acceptance criteria: the definition of done

**Acceptance criteria** are the conditions a ticket must meet to be considered finished. They turn a vague wish into something testable. A popular style is **Given / When / Then**, developed by Daniel Terhorst-North and Chris Matts as part of behaviour-driven development and described by Martin Fowler as a way of specifying behaviour with examples:

```text
Given I'm logged in as a customer with at least one paid order
When I click "Download invoice" on an order
Then a PDF downloads with the order number in the file name
And the PDF shows the company's tax number and the order total

Given I'm logged in as a customer with no orders
When I open My orders
Then I see "You have no orders yet" and no download buttons
```

- **Given** sets up the situation, **When** is the action, **Then** is the result you can check.
- Cover the **normal case** and the important **edge cases**, like the empty state above.
- Each criterion should be clear enough that a tester and a developer would agree whether it passes.

A good ticket also states what's **out of scope**, such as "Invoices for refunds are not part of this ticket", so the work doesn't silently grow.

## Example: from complaint to bug report

A support message says: "A customer says she can't pay, the button is broken, please fix ASAP!!" Here's how a good team member turns it into a report after checking:

```text
Summary: "Pay now" button does nothing on Android Chrome when card number contains spaces

Environment: production, web shop 3.8.1; Android 14, Chrome 131 (also seen on Samsung Internet)

Steps to reproduce:
1. Add any product to the cart and go to checkout.
2. Enter card number with spaces, e.g. the test card 4242 4242 4242 4242.
3. Fill the other fields with valid test data and tap "Pay now".

Expected result: payment is submitted and the confirmation page opens.
Actual result:   nothing happens; the browser console shows
                 "TypeError: cannot read properties of null (reading 'replace')".
Notes: works if the card number is typed without spaces. Works on desktop Chrome.
Impact: customers on Android who type spaces can't pay. Support has 6 reports since Monday.
```

## Try it

Turn this vague ticket into a user story with at least three acceptance criteria in Given/When/Then form:

```text
Ticket: password reset
Users should be able to reset their password.
```

One possible answer:

```text
As a registered user who forgot my password, I want to reset it by email,
so that I can get back into my account without contacting support.

Given I'm on the login page
When I click "Forgot password" and enter my registered email
Then I receive an email with a reset link that works for 2 hours

Given I enter an email address that isn't registered
When I submit the form
Then I see the same message as for registered addresses (so accounts can't be discovered)

Given I've used a reset link once
When I open the same link again
Then I see "This link has already been used" and can request a new one

Out of scope: resetting passwords by SMS.
```

## Summary

- A bug report needs a specific summary, the environment, numbered steps to reproduce, the expected result and the actual result.
- Steps to reproduce are the most important part: precise, minimal, from a known state, with details that narrow the cause.
- File one bug per report, search for duplicates, separate facts from guesses and never include secrets.
- Severity is how bad the effect is; priority is how soon it will be fixed.
- Write feature tickets as user stories (as a / I want / so that) with testable Given/When/Then acceptance criteria and a clear scope.

## Key terms

- **Steps to reproduce:** The exact actions that make a bug happen.
- **Expected result:** What should happen.
- **Actual result:** What really happens.
- **Severity:** How serious a bug's effect is.
- **Priority:** How soon the team plans to deal with a bug or task.
- **User story:** A short description of a feature from the user's point of view, with the reason it matters.
- **Acceptance criteria:** Testable conditions a ticket must meet to be considered done.
