---
title: Final check
module: 6
position: 3
minutes: 30
objectives:
  - Review the main ideas of the whole course
  - Design and critique a small system
  - Show the course outcomes in a final quiz
skills: [oo-modelling, solid-design-principles, design-patterns-refactoring]
sources:
  - title: "Refactoring.Guru: design patterns"
    url: https://refactoring.guru/design-patterns
  - title: "Martin Fowler: Refactoring catalogue"
    url: https://refactoring.com/catalog/
---

## You've reached the end

You can now design object-oriented software that stays easy to change: judge designs by coupling and cohesion; encapsulate invariants; design abstractions and program to interfaces; prefer composition and use inheritance for substitutable types; replace conditionals with polymorphism; sketch with UML; apply SOLID; use creational, structural and behavioural patterns where they fit; model domains with value objects, entities and aggregates; design for testability; refactor smells safely; specify contracts and errors; and mix paradigms sensibly. The final quiz checks the ideas; the capstone asks you to design and refactor a real system.

## Review: what you can now do

| Module | You can… |
| --- | --- |
| 1. Foundations | Judge coupling and cohesion; encapsulate invariants; design abstractions and interfaces |
| 2. Relationships | Choose composition over inheritance; use polymorphism; draw class and sequence diagrams |
| 3. SOLID | Apply SRP, OCP, LSP, ISP and DIP; inject dependencies; use ports and adapters |
| 4. Patterns | Use factories, builders, adapters, decorators, facades, composites, strategies, observers, commands and states |
| 5. Practice | Model domains with DDD building blocks; design testable code; refactor smells safely |
| 6. Beyond | Specify contracts and errors; combine OO with functional and data-oriented techniques |

## Design and critique a small system

Before the quiz, design a ride-sharing pricing feature: a fare depends on distance, time, surge level and promo codes; drivers and passengers get notifications; prices must be auditable.

- **Domain**: value objects `Money`, `Distance`, `Duration`, `SurgeMultiplier`, `PromoCode`; an entity and aggregate `Trip` with a state machine (Requested → Accepted → InProgress → Completed or Cancelled) whose root enforces that the fare is set only once on completion.
- **Pricing**: a `FareCalculator` composed of `PricingRule` strategies (base fare, per-km, per-minute, surge, promo, minimum fare), open for new rules; it returns a `FareBreakdown` value object listing each rule's contribution for auditing.
- **Ports**: `TripRepository`, `PromoCodes`, `Notifier`, `Clock`, `EventPublisher`, with adapters for PostgreSQL, the promo service, push notifications and a message broker; decorators add caching to promo lookups and retries to notifications.
- **Events**: `TripCompleted(fare_breakdown)` published for billing, notifications and analytics (observer, eventual consistency between aggregates).
- **Tests**: pure unit tests for each pricing rule and the calculator, aggregate tests for state transitions, a few adapter integration tests.
- **Critique**: avoid a god `PricingService`; keep promo rules out of the trip aggregate; watch the rule order dependency (promo after surge?) and make it explicit.

## Where to go next

- **Courses here:** Software Architecture (larger-scale structure), Secure Coding and Application Security, Software Testing and Quality Assurance, the language courses (Java, C#, Kotlin, C++).
- **Books:** *Design Patterns* (Gamma et al.), *Refactoring* (Fowler), *Domain-Driven Design* (Evans) and *Implementing Domain-Driven Design* (Vernon), *Growing Object-Oriented Software, Guided by Tests* (Freeman and Pryce), *A Philosophy of Software Design* (Ousterhout).
- **Practice:** refactoring katas (Gilded Rose, Tennis, Trip Service), design reviews with colleagues, and reading well-designed open-source code.

## Key terms

- **Coupling and cohesion:** Dependence between modules and focus within one.
- **SOLID:** SRP, OCP, LSP, ISP, DIP.
- **Design pattern:** A named solution to a recurring problem.
- **Aggregate:** A consistency boundary with a root entity.
- **Refactoring:** Improving structure without changing behaviour.
