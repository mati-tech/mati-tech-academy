---
title: Defining and shipping work
module: 4
position: 1
minutes: 30
objectives:
  - Write clear problem statements and user stories
  - Slice work into increments
  - Work through delivery with the team
skills: [product-discovery, product-strategy-roadmapping]
sources:
  - title: "Jeff Patton: User Story Mapping"
    url: https://jpattonassociates.com/user-story-mapping/
  - title: "Bill Wake: INVEST in good stories"
    url: https://xp123.com/invest-in-good-stories-and-smart-tasks/
  - title: "Cucumber: Gherkin reference (Given-When-Then)"
    url: https://cucumber.io/docs/gherkin/reference/
---

## Why this matters

Discovery tells you what's worth building; delivery turns it into working software in customers' hands. Vague requirements produce endless clarification, rework and features that miss the point; over-detailed specifications kill engineers' ability to find better solutions. The product manager's job in delivery is to make the problem, the boundaries and "done" crystal clear, and to slice work so value reaches customers early.

## Problem first

Start any piece of work with a short **problem statement** the whole team understands:

> **Problem**: 60% of new shop owners abandon setup at the payment step. Interviews show they don't understand which payment option to choose and fear fees. **Outcome**: increase completion of payment setup from 40% to 60% within 6 weeks of release. **Constraints**: must work with our two payment providers; no change to fees. **Out of scope**: adding new providers.

## User stories and acceptance criteria

A **user story** captures a need from the user's view: "As a new shop owner, I want to see what each payment option costs me per sale, so I can choose without fear of hidden fees." Good stories follow **INVEST**: independent, negotiable, valuable, estimable, small, testable.

**Acceptance criteria** define done, often in Given–When–Then form:

```gherkin
Feature: Choosing a payment option during setup

  Scenario: Shop owner compares fees before choosing
    Given I am a new shop owner at the payment step
    When I open the payment options
    Then I see each option's fee per sale for an example 1,000-rouble order
    And I see when money arrives in my account

  Scenario: Shop owner can start selling without card payments
    Given I am at the payment step
    When I choose "cash or transfer on delivery only"
    Then my shop can be published
    And I see a reminder that I can add card payments later
```

Criteria like these double as test cases and reduce misunderstandings.

## Story mapping and slicing

Jeff Patton's **story map** lays out the user's journey left to right (activities and steps) and options top to bottom; drawing a line across it defines a **release slice** that delivers an end-to-end path. Slice by:

- Workflow steps (the simplest happy path first).
- Business rules (one payment provider, then two).
- Data variations (one product type, then variants).
- Platforms (web first, then mobile).
- "Manual first" (staff do a step by hand before it's automated).

Small slices let you release behind **feature flags**, measure, and adjust (Technical Leadership lesson 4.1).

## During delivery

- Be available daily to answer questions and make trade-off decisions.
- Review work early and often (demos of work in progress, not just at the end).
- Keep stakeholders informed with honest status (Technical Leadership lesson 4.3).
- Protect the team from mid-sprint scope additions; route new ideas through discovery.
- Plan the measurement: events instrumented, dashboards ready before launch.

## Common mistakes

- **Solution specs without a problem.**
- **Stories as technical tasks** ("create table payments").
- **Missing acceptance criteria**, so "done" is argued about.
- **Huge stories** that take weeks.
- **Forgetting analytics instrumentation** until after release.

## Try it

Write a user story with three acceptance criteria for letting café customers reorder their usual coffee in one tap.

Possible answer: Story: "As a regular customer, I want to reorder my usual drink with one tap, so I can skip the queue on busy mornings." Criteria: (1) Given I have ordered at least once, when I open the app, then my last order is shown at the top with a "Reorder" button; (2) when I tap Reorder, then I see a confirmation with price and pick-up time before paying; (3) given an item from my last order is unavailable, when I tap Reorder, then I'm told which item is missing and can replace or remove it.

## Summary

- Start with a problem statement: problem, outcome, constraints, out of scope.
- Write INVEST user stories with Given–When–Then acceptance criteria that define done and become tests.
- Slice with story maps into end-to-end increments, release behind flags, stay close to the team and plan measurement before launch.

## Key terms

- **Problem statement:** A short description of the problem, outcome and boundaries.
- **User story:** A need expressed from the user's point of view.
- **INVEST:** Independent, negotiable, valuable, estimable, small, testable.
- **Acceptance criteria:** Conditions that define when a story is done.
- **Story map:** A visual of user activities and steps used to plan releases.
- **Feature flag:** A switch to turn functionality on or off without deploying.
