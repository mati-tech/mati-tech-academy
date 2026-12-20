---
title: User stories and acceptance criteria
module: 3
position: 1
minutes: 30
objectives:
  - Write user stories with the INVEST criteria
  - Write acceptance criteria, including Given-When-Then
  - Split large stories into thin vertical slices
skills: [agile-planning-forecasting]
sources:
  - title: "Mike Cohn: User Stories Applied"
    url: https://www.mountaingoatsoftware.com/books/user-stories-applied
  - title: "Bill Wake: INVEST in Good Stories"
    url: https://xp123.com/invest-in-good-stories-and-smart-tasks/
  - title: "Cucumber: Gherkin reference"
    url: https://cucumber.io/docs/gherkin/reference/
---

## Why this matters

Backlog items are how product ideas become work. Vague items ("improve search") lead to misunderstandings, rework and arguments at the Sprint Review. Well-written user stories keep the focus on users and value, and good acceptance criteria tell everyone exactly when an item is finished. Splitting big stories into thin slices is what makes short sprints possible.

## User stories

A **user story** describes a need from the user's point of view:

> As a **[type of user]**, I want **[capability]** so that **[benefit]**.

> As a **student**, I want **to cancel my study room booking** so that **the room is free for someone else when my plans change**.

A story is a **placeholder for a conversation** (Ron Jeffries' "3 Cs": Card, Conversation, Confirmation). The card is short; the details come from talking with the Product Owner and users; the confirmation is the acceptance criteria. Not every backlog item must be a user story: bugs, technical work and experiments can be written in other forms, but always with a clear purpose.

## INVEST

Good stories are:

| Letter | Meaning | Check |
| --- | --- | --- |
| **I**ndependent | Can be built in any order | Few dependencies on other stories |
| **N**egotiable | Details can be discussed | Not a fixed contract |
| **V**aluable | Delivers value to users or the business | Someone cares when it's done |
| **E**stimable | The team can size it | Enough is understood |
| **S**mall | Fits comfortably in a sprint | A few days of work |
| **T**estable | You can tell when it's done | Clear acceptance criteria |

## Acceptance criteria

Specific conditions the story must meet. Two common styles:

- **Checklist**: "Bookings can be cancelled until 1 hour before start", "The room shows as free immediately", "A confirmation email is sent".
- **Given–When–Then** (Gherkin, used in behaviour-driven development and automated tests):

```text
Feature: Cancel a study room booking

  Scenario: Cancelling more than one hour before the start
    Given Amir has booked room 3 for today at 15:00
    And the time is 13:30
    When Amir cancels the booking
    Then the booking status is "cancelled"
    And room 3 is shown as free at 15:00
    And Amir receives a cancellation email

  Scenario: Cancelling less than one hour before the start
    Given Amir has booked room 3 for today at 15:00
    And the time is 14:30
    When Amir tries to cancel the booking
    Then he sees "Bookings can't be cancelled less than 1 hour before the start"
    And the booking stays active
```

Scenarios cover the main path, edge cases and errors, and can become automated tests (Cucumber, Behave, SpecFlow).

## Splitting stories: thin vertical slices

A **vertical slice** goes through all layers (interface, logic, data) to deliver a small piece of real value, instead of a horizontal layer ("build the database for bookings"). Splitting patterns:

| Pattern | "Pay for an order" split into |
| --- | --- |
| **Workflow steps** | Enter card details → confirm payment → show receipt |
| **Business rules** | Pay by card → apply a discount code → pay in instalments |
| **Happy path first, then variations** | Successful payment → declined card → 3-D Secure check |
| **Data types / platforms** | Visa/Mastercard → Mir → SBP (fast payments) |
| **Simple then complex** | Fixed price → dynamic delivery fees |
| **Spike** (time-boxed research) | "Investigate payment provider X's API for 1 day" before estimating |

Each slice must still be valuable and testable on its own.

## Common mistakes

- **Technical tasks disguised as stories** ("As a developer I want a database table").
- **Stories with no "so that"**, losing the reason.
- **Acceptance criteria missing or vague.**
- **Horizontal splitting** (front end story, back end story) that delivers no value alone.

## Try it

Write a user story with Given-When-Then acceptance criteria (one success and one failure scenario) for "users can reset their password", and split it into two thinner stories.

Possible answer: "As a registered user, I want to reset my password by email so that I can get back into my account if I forget it." Success: Given Dina has an account with dina@example.com, When she requests a reset, Then she receives a link valid for 2 hours, And using it lets her set a new password. Failure: Given the link is older than 2 hours, When Dina opens it, Then she sees "This link has expired" and can request a new one. Splits: (1) request a reset email and set a new password via the link; (2) expiry, rate limiting and notification email after the password changes.

## Summary

- User stories express a user, a capability and a benefit; they're placeholders for conversations.
- INVEST describes good stories; acceptance criteria (checklists or Given-When-Then) confirm them.
- Split stories into thin vertical slices that each deliver value.

## Key terms

- **User story:** A short description of a need from a user's view.
- **Acceptance criteria:** Conditions a story must meet to be accepted.
- **Given-When-Then:** A structured format for scenarios.
- **Vertical slice:** A small piece of value through all system layers.
- **Spike:** A time-boxed investigation to reduce uncertainty.
