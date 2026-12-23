---
title: What a solutions architect does
module: 1
position: 1
minutes: 25
preview: true
objectives:
  - Describe the solutions architect role
  - Distinguish solution, enterprise and software architecture
  - Explain how architects create value
skills: [solution-requirements-design, solution-communication-governance]
sources:
  - title: "AWS Well-Architected Framework"
    url: https://aws.amazon.com/architecture/well-architected/
  - title: "The Open Group: TOGAF Standard"
    url: https://www.opengroup.org/togaf
  - title: "Martin Fowler: Who needs an architect?"
    url: https://martinfowler.com/ieeeSoftware/whoNeedsArchitect.pdf
---

## Why this matters

Organisations rarely fail because nobody could write the code. They fail because they built the wrong thing, chose a platform that couldn't scale, bought software that couldn't integrate, or discovered security and cost problems after launch. A **solutions architect** connects the business problem to a technical solution that works, is affordable, and can be built and run by the people available. It's one of the most common next steps for experienced engineers and consultants.

## Three kinds of architecture

| | Enterprise architecture | Solutions architecture | Software architecture |
|---|---|---|---|
| Scope | Whole organisation: capabilities, portfolio, standards, roadmaps | One business problem or programme, end to end | The internal structure of one system |
| Time horizon | Years | Months to a couple of years | The life of the codebase |
| Typical questions | Which platforms do we standardise on? Which capabilities do we need in 3 years? | How do we deliver online ordering for our 200 shops, using which systems, integrated how? | How is the order service structured into modules? |
| Main audience | Executives, portfolio boards | Business sponsors, delivery teams, vendors | Developers |

Solutions architects work in the middle: they apply enterprise standards and roadmaps to a concrete problem, and hand clear designs and constraints to software architects and teams. In small companies one person may do all three.

## What the work looks like

- **Understand the problem**: business goals, users, processes, constraints, success measures (lesson 1.2).
- **Explore options**: build, buy, SaaS, extend existing systems; architecture styles; integration approaches.
- **Decide and justify**: compare options against quality attributes and cost, record decisions (lesson 1.3).
- **Design end to end**: applications, data, integrations, infrastructure, security, operations, migration.
- **Communicate**: diagrams and documents for different audiences; proposals in presales (module 5).
- **Guide delivery**: answer questions, review designs and changes, adjust as reality teaches.
- **Manage risk**: technical, vendor, delivery and operational risks.

Architects create value by **reducing expensive mistakes** (choices that are hard to reverse), **making trade-offs explicit** so the business can choose, and **aligning** many teams and vendors on one coherent design.

## Skills of a good architect

Broad technical knowledge (cloud, integration, data, security, operations) with depth in a few areas; business understanding (processes, cost, value); communication (writing, diagrams, listening, persuading); judgement about trade-offs; and humility: designs are hypotheses that delivery will test. Architects who stop coding or talking to teams entirely tend to design things that can't be built ("ivory tower" architecture).

## Common mistakes

- **Starting with technology** ("let's use Kubernetes") before understanding the problem.
- **Designing alone** and handing over a finished document.
- **Ignoring operations, support and cost.**
- **Over-engineering** for scale that will never come.
- **Disappearing after the design**, leaving teams to discover the gaps.

## Try it

A retail chain asks you to "design a mobile app for loyalty points". Before drawing anything, list the questions you'd ask.

Possible answer: What business outcome is expected (repeat visits, average basket, data about customers)? Who are the users (customers, cashiers, marketing staff) and how many? Is there an existing loyalty system, POS, CRM or e-commerce platform to integrate with? How are points earned and redeemed, online and in stores? What are the constraints (budget, launch date, in-house skills, app stores, data residency under 152-FZ for customer data)? Which qualities matter most (availability at checkout, security of accounts, performance at peak sales)? Is buying a loyalty SaaS an option? How will success be measured?

## Summary

- Solutions architects connect a business problem to an end-to-end technical solution, between enterprise and software architecture.
- The work spans understanding the problem, exploring options, deciding with explicit trade-offs, designing end to end, communicating and guiding delivery.
- Value comes from avoiding costly irreversible mistakes and aligning people; it needs breadth, business sense, communication and judgement.

## Key terms

- **Solutions architecture:** Designing an end-to-end solution for a business problem.
- **Enterprise architecture:** Organisation-wide structure, standards and roadmaps.
- **Software architecture:** The internal structure of a single system.
- **Trade-off:** Gaining one quality at the expense of another.
- **Stakeholder:** Anyone with an interest in the solution.
