---
title: Documenting architecture with C4
module: 5
position: 1
minutes: 35
objectives:
  - Draw context, container and component diagrams
  - Write a solution design document
  - Keep documentation useful
skills: [solution-communication-governance]
sources:
  - title: "Simon Brown: The C4 model"
    url: https://c4model.com/
  - title: "Structurizr DSL documentation"
    url: https://docs.structurizr.com/dsl
  - title: "arc42 architecture documentation template"
    url: https://arc42.org/
---

## Why this matters

A design that exists only in the architect's head, or in a diagram of unexplained boxes and arrows, can't guide a team, convince a sponsor or survive staff changes. Good documentation answers the questions each audience actually has, at the right level of detail, and stays close enough to reality to be trusted. The **C4 model** gives a simple, widely used way to draw architecture at four levels of zoom.

## The four levels

1. **System context**: the solution as one box, its users and the external systems it talks to. For everyone, including non-technical stakeholders.
2. **Containers**: the deployable or runnable parts (web app, mobile app, API, database, message broker, batch job) and how they communicate. For architects, developers and operations.
3. **Components**: the main building blocks inside one container. For the developers of that container.
4. **Code**: classes or modules, usually generated from code if needed at all.

Most solutions need levels 1 and 2 always, level 3 for important containers, and rarely level 4. Supplementary diagrams cover deployment (where containers run: regions, zones, clusters) and dynamic views (the sequence of a key flow).

## Diagrams as code

Writing diagrams as text keeps them in version control and reviewable. A Structurizr DSL model of an online ordering solution:

```text
workspace "Online ordering" {
  model {
    customer = person "Customer" "Orders products online"
    staff = person "Store staff" "Prepares and hands over orders"
    ordering = softwareSystem "Online Ordering" {
      web = container "Web shop" "Browsing and checkout" "React SPA"
      api = container "Ordering API" "Orders, carts, availability" "Java / Spring Boot"
      db = container "Orders database" "Orders, customers" "PostgreSQL" "Database"
      queue = container "Event broker" "OrderConfirmed and other events" "Kafka"
      worker = container "Notification worker" "Emails and SMS" "Python"
    }
    erp = softwareSystem "ERP" "Stock, invoicing" "Existing"
    payments = softwareSystem "Payment provider" "Card payments" "External"
    customer -> web "Uses" "HTTPS"
    web -> api "Calls" "JSON/HTTPS"
    api -> db "Reads/writes" "SQL"
    api -> payments "Creates payments" "HTTPS"
    api -> queue "Publishes events"
    queue -> worker "Delivers events"
    queue -> erp "Delivers orders (via integration adapter)"
    staff -> api "Manages orders via store app"
  }
  views {
    systemContext ordering { include * autolayout lr }
    container ordering { include * autolayout lr }
  }
}
```

Every element has a **name, responsibility and technology**, and every arrow says **what** flows and **how**. Tools (Structurizr, PlantUML with the C4 library, Mermaid's C4 support, draw.io templates) render the same model consistently.

## Diagram hygiene

- A **title**, a **key/legend**, and a short description on every diagram.
- Arrows **one-directional with labels**; avoid unlabelled double-headed arrows.
- Consistent notation (people, systems, containers, databases) across diagrams.
- No more than about 15–20 elements per diagram; split if needed.
- Show **external dependencies** clearly; they're often the biggest risks.

## The solution design document

A design document collects what diagrams can't say. A practical structure (inspired by arc42):

1. Goals and scope; stakeholders.
2. Requirements summary: key functional flows, quality attribute scenarios, constraints, assumptions (lesson 1.2).
3. Context and container views.
4. Key decisions (link to ADRs, lesson 1.3) and alternatives considered.
5. Data: stores, ownership, flows, classification and residency.
6. Integration: interfaces, patterns, contracts.
7. Cross-cutting concerns: security, reliability, performance, observability, cost.
8. Deployment and operations; migration and cut-over plan.
9. Risks and technical debt; open questions.

Keep it as short as the audience can use; link details rather than inlining them.

## Keeping it alive

Store docs next to code (docs-as-code), update diagrams in the same pull request as the change, review them in architecture reviews (lesson 5.3), and delete outdated documents. A small, accurate set beats a large, stale one.

## Common mistakes

- **Boxes without labels or technologies**, arrows without meaning.
- **One giant diagram** mixing levels of detail.
- **Documents written once** and never updated.
- **No decisions recorded**, only the final picture.
- **Writing for the architect** instead of the reader.

## Try it

Sketch (in words or DSL) the system context for a hospital's patient appointment booking system.

Possible answer: system "Appointment Booking" in the centre; people: patients (book, reschedule, cancel via web/app), call-centre agents (book on behalf of patients), clinicians (see schedules); external systems: hospital information system (doctors' schedules, patient records), national health portal (patients sign in and book, for example Gosuslugi integration in Russia), SMS/email notification provider, payment provider (paid services), identity provider for staff (SSO). Arrows labelled with what flows: "reads schedules / writes appointments (HL7 FHIR API)", "sends reminders (HTTPS API)".

## Summary

- C4 zooms through context, containers, components and code; most solutions need context and container views, plus deployment and key dynamic views.
- Diagrams as code keep models versioned and consistent; label every element and arrow with responsibility, technology and what flows.
- A solution design document adds requirements, decisions, data, integration, cross-cutting concerns, operations and risks; keep it short, close to code and current.

## Key terms

- **C4 model:** Context, containers, components and code diagrams.
- **Container (C4):** A separately runnable or deployable unit.
- **Diagrams as code:** Describing diagrams in text tools like Structurizr DSL or PlantUML.
- **arc42:** A template for architecture documentation.
- **Docs-as-code:** Keeping documentation in version control with the code.
