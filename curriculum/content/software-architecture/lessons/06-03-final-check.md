---
title: Final check
module: 6
position: 3
minutes: 30
objectives:
  - Review the main ideas of the whole course
  - Design an architecture for a realistic case
  - Show the course outcomes in a final quiz
skills: [architecture-styles-patterns, architecture-quality-tradeoffs, architecture-documentation-decisions]
sources:
  - title: "Martin Fowler: Software Architecture Guide"
    url: https://martinfowler.com/architecture/
  - title: "The C4 model"
    url: https://c4model.com/
---

## You've reached the end

You can now make, document and evolve architecture deliberately: turn goals into quality attribute scenarios and trade-offs; align boundaries with teams; choose layered, hexagonal, modular monolith, microservice and event-driven styles; find bounded contexts and manage module dependencies; design contracts and integration; apply data ownership, outbox, saga, resilience and observability patterns; document with C4 and ADRs; evaluate with scenarios and fitness functions; and migrate incrementally while leading through communication and guardrails. The final quiz checks the ideas; the capstone asks you to architect a real system.

## Review: what you can now do

| Module | You can… |
| --- | --- |
| 1. Foundations | Define architecture; write quality scenarios; align with Conway's law and team topologies |
| 2. Styles | Apply layered and hexagonal designs; choose monolith, modular monolith or microservices; design event flows |
| 3. Boundaries | Find bounded contexts; measure and enforce dependencies; design evolvable contracts |
| 4. Distributed concerns | Own data, use outbox and sagas; apply resilience patterns; define SLOs and observability |
| 5. Documenting | Draw C4 diagrams as code; write ADRs; evaluate with ATAM-style reviews and fitness functions |
| 6. Evolution | Migrate with strangler fig and branch by abstraction; govern and communicate effectively |

## Design for a realistic case

Before the quiz, sketch an architecture for a regional online learning platform: 200,000 students, live classes, recorded video, quizzes, certificates, payments in two countries, four development teams.

- **Drivers**: exam-time peaks (10× normal quiz traffic), 99.9% availability for quizzes during exams, fast feature delivery for four teams, data residency for one country, cost discipline.
- **Style**: a modular monolith for catalogue, enrolment, learning and certificates (owned by two teams), plus separate services where needs differ: video (bought platform behind an ACL), live classes (vendor integration), quiz submission service (independent scaling for exam peaks), payments integration per country (ACL around each provider).
- **Data**: each module/service owns its schema or database; events via outbox (`StudentEnrolled`, `QuizSubmitted`, `PaymentSucceeded`); read models for dashboards; residency handled by deploying the payment and personal-data stores in-country.
- **Resilience**: quiz submissions queued and acknowledged quickly, graded asynchronously; timeouts and circuit breakers to video and live vendors with clear fallbacks.
- **Operations**: OpenTelemetry, SLOs per critical journey (submit quiz, enrol, pay), canary releases, load tests before exam periods.
- **Documentation and governance**: C4 context and container diagrams in Structurizr DSL, ADRs for each of the above choices, import-linter rules for module boundaries, a quarterly scenario review.

## Where to go next

- **Courses here:** System Design (scaling building blocks and case studies), Cloud Architecture and Design, Object-Oriented Design, CI/CD Pipelines, Site Reliability Engineering topics.
- **Books:** *Fundamentals of Software Architecture* (Richards, Ford), *Software Architecture in Practice* (Bass, Clements, Kazman), *Building Evolutionary Architectures* (Ford et al.), *Domain-Driven Design* (Evans), *Team Topologies* (Skelton, Pais), *Designing Data-Intensive Applications* (Kleppmann).
- **Practice:** architecture katas, writing ADRs for your current project, drawing its C4 diagrams, and running a lightweight scenario review with your team.

## Key terms

- **Quality attribute scenario:** A measurable quality requirement.
- **Bounded context:** A consistent model and language boundary.
- **Transactional outbox:** Consistent state change and event publication.
- **ADR:** Architecture decision record.
- **Fitness function:** An automated architecture check.
