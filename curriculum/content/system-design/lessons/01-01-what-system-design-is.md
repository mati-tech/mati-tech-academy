---
title: What system design is
module: 1
position: 1
minutes: 25
preview: true
objectives:
  - Explain what system design covers and why every design is a set of trade-offs
  - Describe the qualities systems are designed for (scalability, reliability, latency, cost, maintainability)
  - Follow a repeatable process for designing a system or answering an interview question
skills: [system-design-fundamentals]
sources:
  - title: "Martin Kleppmann: Designing Data-Intensive Applications, chapter 1"
    url: https://dataintensive.net/
  - title: "AWS Well-Architected Framework: The pillars"
    url: https://docs.aws.amazon.com/wellarchitected/latest/framework/the-pillars-of-the-framework.html
  - title: "The System Design Primer"
    url: https://github.com/donnemartin/system-design-primer
---

## Why this matters

Writing a function that works is programming. Deciding how a whole product fits together so that it still works with a million users, survives a server failing, and doesn't bankrupt the company is **system design**. It's what senior engineers and architects do every week, and it's a standard part of interviews for mid-level and senior roles.

## What it covers

System design answers questions such as:

- Which **components** do we need (web servers, databases, caches, queues, storage) and how do they talk?
- Where does the **data** live, how is it split and copied, and how correct must it be at every moment?
- What happens when **traffic grows 10×**, or when a server, data centre or third-party API **fails**?
- How do we keep it **secure**, **observable** and **cheap enough**?

## Qualities and trade-offs

| Quality | Question |
| --- | --- |
| Scalability | Can it handle more users, data and traffic by adding resources? |
| Availability | Is it up when users need it? (often expressed as 99.9% etc.) |
| Reliability / durability | Does it keep working correctly and never lose data? |
| Latency / performance | How fast does it respond, especially at p95/p99? |
| Consistency | Does everyone see the same, latest data? |
| Cost | Can we afford to build and run it? |
| Maintainability | Can a team understand, change and operate it? |
| Security and privacy | Is data protected and access controlled? |

These qualities pull against each other. Strong consistency across regions costs latency. Five nines of availability costs a lot of money and complexity. A clever distributed design costs maintainability. **There is no perfect design, only one that fits the requirements**, and a good designer says out loud which trade-off they're making and why.

Two warnings:

- **Don't design for Google's scale** if you have 2,000 users. A single well-run server with PostgreSQL handles far more than most products ever need. Complexity has a cost.
- **Don't ignore growth** either: know which part breaks first and how you'd change it.

## A repeatable process

Use the same steps for real projects and interviews:

1. **Clarify requirements:** what must it do (functional) and how well (non-functional: users, latency, availability, consistency)? What's out of scope?
2. **Estimate:** requests per second, storage, bandwidth (next lesson). Numbers decide whether you need one server or a hundred.
3. **Define the API and data model:** main endpoints or events, main entities and how they're accessed.
4. **High-level design:** draw the components and the request flow for the main use cases.
5. **Deep dive:** the hardest parts (the data layer, a hot path, consistency, failure handling).
6. **Address bottlenecks and failures:** what breaks at 10×? What if each component fails?
7. **Summarise trade-offs** and what you'd do next.

In interviews (usually 45–60 minutes), steps 1–3 take about 10 minutes; skipping them is the most common reason candidates fail.

## Common mistakes

- **Jumping straight to technologies** ("Kafka and Kubernetes!") before understanding the problem.
- **Over-engineering** for imaginary scale.
- **No numbers**, so choices can't be justified.
- **Ignoring failure, security and cost.**

## Try it

1. A school wants an online exam system for 3,000 students who all start the exam at 09:00. Which two non-functional requirements matter most?
2. Give an example where you'd deliberately choose a simpler design that scales less.

Possible answers: 1. Handling a sharp spike at 09:00 (scalability for peak load) and reliability/durability of answers (no lost submissions, auto-save), plus availability during the exam window. 2. An internal tool for 50 staff: one application server and one database with backups, instead of microservices, multiple regions and a message broker; it's cheaper, faster to build and easier to run, and could be split later if it ever grows.

## Summary

- System design decides components, data, communication, scaling, failure handling, security and cost.
- Every design trades qualities against each other; state the trade-offs.
- Follow a process: requirements, estimates, API and data model, high-level design, deep dives, bottlenecks and failures, trade-offs.

## Key terms

- **Functional requirement:** What the system must do.
- **Non-functional requirement:** How well it must do it (scale, latency, availability, security).
- **Scalability:** Handling growth by adding resources.
- **Availability:** The share of time a system is usable.
- **Trade-off:** Gaining one quality at the cost of another.
