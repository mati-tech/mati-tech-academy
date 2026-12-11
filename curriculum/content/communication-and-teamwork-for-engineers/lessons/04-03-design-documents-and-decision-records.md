---
title: Design documents and decision records
module: 4
position: 3
minutes: 30
objectives:
  - Decide when a design document is worth writing
  - Write a short design document with goals, non-goals and alternatives
  - Record a decision in an architecture decision record (ADR)
  - Review someone else's design document usefully
skills: [technical-documentation]
sources:
  - title: "Malte Ubl: Design Docs at Google (2020)"
    url: https://www.industrialempathy.com/posts/design-docs-at-google/
  - title: "Michael Nygard: Documenting Architecture Decisions (2011)"
    url: https://cognitect.com/blog/2011/11/15/documenting-architecture-decisions
  - title: "Architectural Decision Records (adr.github.io)"
    url: https://adr.github.io/
---

## Why this matters

Some decisions are expensive to change: which database to use, how two services talk to each other, how users log in. If a team makes them in a hallway conversation or a quick chat thread, three things go wrong. People who weren't there don't know the decision was made. Nobody remembers **why**, so a year later someone undoes it and repeats the old mistake. And the problems a colleague could have spotted in ten minutes are found after three months of building.

Writing the design down before building, and recording the decision afterwards, fixes all three. It's one of the most valuable kinds of writing an engineer does.

## Design documents

A **design document** (design doc) describes a problem and how you plan to solve it, before the solution is built. Its main purpose isn't to describe code; it's to **make the decision and its trade-offs visible** so others can improve it early, when changes are cheap.

### When to write one

Malte Ubl's description of design docs at Google gives a useful test: write one when the right solution isn't obvious and there are real **trade-offs** to discuss. Skip it when the solution is clear and the document would only describe how to implement it.

| Write a design doc | Probably don't |
| --- | --- |
| Choosing between several databases for a new service | Fixing a small bug |
| Changing how users log in across all apps | Adding a field to a form |
| A change other teams depend on | A change one person can undo in an hour |

Length depends on the problem. A small improvement may need a "mini design doc" of one to three pages. Large projects at Google often have 10–20 pages, and much more than that usually means the problem should be split.

### What goes in it

Teams use different templates, but most contain these sections:

1. **Context and scope:** the background a reader needs, and what is being built. Facts, not arguments.
2. **Goals and non-goals:** what the design must achieve, and things that might reasonably be goals but are deliberately excluded. Non-goals prevent endless scope arguments: "Non-goal: supporting offline mode in this version."
3. **The design:** an overview first, then the details that matter: a simple diagram of the parts and how they connect, the data that's stored, the interfaces other systems will use.
4. **Alternatives considered:** other reasonable designs, their trade-offs, and why you didn't choose them. This is often the most valuable section, because it shows reviewers you've thought it through, and it answers "Why didn't you just...?" before anyone asks.
5. **Cross-cutting concerns:** security, privacy, cost, monitoring, what happens when something fails.
6. **Open questions:** what you don't know yet. Admitting them invites help.

### A short example

```text
Design: Sending order notifications by SMS
Author: Amir Karimov   Status: In review   Reviewers: Dina, Oleg   Updated: 2026-06-15

Context
Customers can only track orders on our website. About 30% of support calls ask
"Where is my order?"

Goals
- Send an SMS when an order ships and when it is delivered.
- Customers can turn SMS off in their settings.

Non-goals
- Marketing messages. (Different consent rules; separate project.)
- Messages in languages other than Russian and English for now.

Design
The order service publishes an "order shipped" event. A new notification service
receives it, checks the customer's settings, and sends the SMS through an SMS
provider's API. Failed sends are retried 3 times, then logged.

Alternatives considered
A. Send the SMS directly from the order service. Simpler, but a slow SMS provider
   would slow down orders, and we'd repeat the work for future email notifications.
B. Push notifications in our app only. Free, but only 40% of customers use the app.

Cross-cutting concerns
Phone numbers are personal data: the notification service stores no message text,
only delivery status. Cost: about 2 rubles per SMS, roughly 60,000 rubles a month.

Open questions
- Which SMS provider? Comparing two by 19 June.
```

Notice the plain language, the numbers, and that the alternatives are fair: each has a real advantage.

### Reviewing a design doc

Design review works like code review (lesson 3.1): be kind, specific and clear about how important each comment is. Useful questions to ask:

- Does the design meet every goal? Is any non-goal actually essential?
- What happens when each part fails or is slow?
- Is there a simpler alternative that wasn't considered?
- What will this cost to run and maintain?

The author should update the document as the design changes, so it stays true and can help new team members later.

## Architecture decision records (ADRs)

A design doc can be long and is written before a decision. An **architecture decision record** (ADR) is the opposite: a very short record of **one decision that has been made**, kept with the code, usually as a numbered text file in the repository, for example `docs/adr/0007-use-postgresql.md`.

Michael Nygard proposed the format in 2011. An ADR has five parts and should fit on one or two pages:

- **Title:** a short phrase with a number: "ADR 7: Use PostgreSQL for the orders service".
- **Status:** proposed, accepted, deprecated, or superseded (replaced by a later ADR, which it should name).
- **Context:** the facts and forces that led to the decision: technical, business, team. Neutral, not persuasive.
- **Decision:** what was decided, in full sentences, often starting "We will...".
- **Consequences:** what changes as a result: good, bad and neutral. Be honest about the downsides.

```text
# ADR 7: Use PostgreSQL for the orders service

Status: Accepted (2026-06-22)

## Context
The orders service needs transactions across several tables (orders, payments,
stock). The team already runs PostgreSQL for two other services and has
experience with it. We considered MongoDB, which one developer prefers, but
none of the team has run it in production.

## Decision
We will store orders data in PostgreSQL 16, in a new database on the existing
cluster.

## Consequences
- Transactions and the team's existing backup and monitoring tools work as-is.
- Schema changes need migrations, which adds a step to some releases.
- If order volume grows more than ten times, we will need to revisit this
  (see the capacity estimate in the design doc).
```

ADRs are never edited to change a decision. If the team changes its mind, it writes a new ADR, and marks the old one "Superseded by ADR 12". The history stays readable: anyone can see what was decided, when, and why.

## Try it

Your team chose to build a mobile app with Flutter instead of writing two separate native apps (Kotlin for Android and Swift for iOS). The main reasons: there are only three developers; all of them know Dart; and the app has no features that need special phone hardware. The downside: some native features may need extra work later, and Flutter apps are larger to download. Write the ADR.

A possible answer:

```text
# ADR 3: Build the mobile app with Flutter

Status: Accepted (2026-06-24)

## Context
We need apps for Android and iOS. The team has three developers, all experienced
in Dart and none in Swift. The app shows orders and sends notifications; it needs
no special hardware features.

## Decision
We will build one Flutter app for both platforms instead of two native apps.

## Consequences
- One codebase: features reach both platforms at the same time with a small team.
- The app download is larger than a minimal native app would be.
- If we later need features Flutter doesn't support well, we will need
  platform-specific code for them.
```

## Summary

- Write a design doc when the solution isn't obvious and there are trade-offs; skip it for simple changes.
- Typical sections: context and scope, goals and non-goals, the design, alternatives considered, cross-cutting concerns, open questions.
- Alternatives considered shows your reasoning and answers objections early; keep the doc updated as the design changes.
- An ADR records one decision in one or two pages: title, status, context, decision, consequences. Keep ADRs in the repository.
- Never rewrite an accepted ADR; supersede it with a new one so the history stays clear.

## Key terms

- **Design document:** A document that describes a problem, a proposed solution and its trade-offs, written before building.
- **Non-goal:** Something that could reasonably be a goal but is deliberately excluded.
- **Alternatives considered:** The section explaining other options and why they weren't chosen.
- **Architecture decision record (ADR):** A short, numbered record of one significant decision, its context and its consequences.
- **Superseded:** Replaced by a later decision, which the old record points to.
