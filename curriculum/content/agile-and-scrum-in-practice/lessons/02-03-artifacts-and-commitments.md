---
title: Artifacts and commitments
module: 2
position: 3
minutes: 30
objectives:
  - Maintain the Product Backlog, Sprint Backlog and Increment
  - Set Product and Sprint Goals
  - Write and use a Definition of Done
skills: [scrum-practice, agile-planning-forecasting]
sources:
  - title: "The Scrum Guide (2020): Scrum Artifacts"
    url: https://scrumguides.org/scrum-guide.html#scrum-artifacts
  - title: "Scrum.org: What is a Definition of Done?"
    url: https://www.scrum.org/resources/what-definition-done
  - title: "Scrum.org: What is a Product Goal?"
    url: https://www.scrum.org/resources/what-is-a-product-goal
---

## Why this matters

Scrum's three artifacts make work transparent: what we might do (Product Backlog), what we plan to do now (Sprint Backlog) and what's actually done (Increment). Each has a **commitment** that gives it focus. Without a clear Definition of Done, "done" means different things to different people, and unfinished work piles up invisibly.

## The three artifacts and their commitments

| Artifact | What it is | Commitment |
| --- | --- | --- |
| **Product Backlog** | An emergent, ordered list of what's needed to improve the product; the single source of work | **Product Goal**: the long-term objective the backlog works toward |
| **Sprint Backlog** | The Sprint Goal (why), selected Product Backlog items (what) and the plan (how); owned by the Developers and updated throughout the sprint | **Sprint Goal**: the single objective for the sprint |
| **Increment** | A concrete, usable step toward the Product Goal; each one adds to all previous increments and is verified | **Definition of Done**: the quality standard an item must meet to be part of the Increment |

## The Product Goal

Describes a future state of the product that the team plans against, for example: "Become the easiest way for students in Kazan to book study rooms, with 70% of bookings made online by June." The team works toward one Product Goal at a time, fulfilling or abandoning it before taking the next.

## The Sprint Goal

A single objective that gives the sprint coherence and flexibility: "Students can cancel and rebook a room themselves." If work turns out different than expected, the Developers negotiate scope with the Product Owner without changing the goal.

## The Increment

Several increments may be created in a sprint; they can be **released at any time**, not only at the Sprint Review. Work that doesn't meet the Definition of Done isn't part of the Increment and returns to the Product Backlog.

## The Definition of Done

A formal description of the quality the Increment must meet. If the organisation has a standard, the team follows it at minimum. An example for a web team:

```text
A backlog item is Done when:
- Code is reviewed and merged to main
- Automated unit and integration tests pass in CI; new code has tests
- Acceptance criteria are verified by someone other than the author
- No known critical or high-severity bugs
- Accessibility check (keyboard, contrast) passed for UI changes
- Deployed to the staging environment and smoke-tested
- User-facing documentation and release notes updated
- Product Owner has seen it working
```

Tips: make it visible on the board; strengthen it over time (in retrospectives); keep it realistic but meaningful. **Acceptance criteria** are specific to one item; the **Definition of Done** applies to all items.

## Keeping artifacts transparent

- Board columns that match real workflow states; items move when they really change state.
- A Product Backlog that's ordered, with the top items refined and small enough for a sprint.
- A Sprint Backlog that the Developers update daily.
- Burn-down or burn-up charts (optional) to see progress toward the Sprint Goal or a release.

## Common mistakes

- **Several "backlogs"** (Excel, email, Jira) instead of one Product Backlog.
- **No Definition of Done**, or a "done-done-done" confusion.
- **Carrying unfinished items** silently into the next sprint as "90% done".
- **Sprint Goals that just list tickets.**

## Try it

Write a Product Goal, a Sprint Goal and a Definition of Done for a team building a mobile app for a gym's class bookings.

Possible answer: Product Goal: "Members book, cancel and pay for classes in the app, so the front desk handles 50% fewer booking calls by summer." Sprint Goal: "Members can book a class and see it in their calendar." DoD: code reviewed; automated tests pass in CI; tested on the two oldest supported Android and iOS versions; acceptance criteria verified; analytics event added; accessibility basics checked; deployed to the internal test track; release notes written.

## Summary

- Product Backlog ↔ Product Goal; Sprint Backlog ↔ Sprint Goal; Increment ↔ Definition of Done.
- Increments are usable, verified and can be released any time; undone work isn't part of them.
- Keep one transparent backlog, a visible, improving Definition of Done and goals that give focus.

## Key terms

- **Product Backlog:** The ordered list of work for the product.
- **Product Goal:** Long-term objective for the product.
- **Sprint Backlog:** The sprint's goal, items and plan.
- **Increment:** A usable, done step toward the Product Goal.
- **Definition of Done:** Quality standard for the Increment.
