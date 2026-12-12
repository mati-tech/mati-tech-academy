---
title: "Capstone: a complete .NET application"
kind: capstone
submit: [link, text]
points: 100
minutes: 1200
---

## The brief

Build a complete application in C# and .NET for a realistic scenario, for example a clinic appointment system, a small shop's inventory and orders, a student course registration system, or a personal finance tracker. It must include a web API and a second client: a console app, a Blazor or other web front end, or a desktop app.

## Requirements

**Domain and design (20 points)**

- A domain model with classes, records, enums and interfaces; encapsulated business rules (for example no double bookings, stock can't go negative); nullable reference types with no warnings.
- A solution with separate projects (for example Core, Api, Client, Tests).

**Data and logic (25 points)**

- EF Core persistence with migrations, relationships and at least one non-trivial LINQ report (grouping and aggregation).
- Business logic in services behind interfaces, registered with dependency injection.
- Proper exception handling and validation with correct HTTP status codes.

**API and client (20 points)**

- Minimal API or controllers with paging, filtering and OpenAPI documentation; configuration with typed options and no secrets in Git.
- A client that calls the API asynchronously with HttpClient and handles errors gracefully.

**Quality (25 points)**

- Unit tests (xUnit) for business rules with fakes or mocks, and integration tests for key endpoints.
- A CI workflow (GitHub Actions) running `dotnet build` and `dotnet test`.
- Logging with ILogger and a health-check endpoint.

**Documentation (10 points)**

- README with setup steps, architecture diagram, API overview and known limitations.

## What to hand in

A link to the repository (and a deployed URL or demo video if possible) and a text summary of design decisions, test results and next steps.

## How it's graded

| Criterion | Points |
| --- | --- |
| Domain model and solution design | 20 |
| Data access, business logic and error handling | 25 |
| API and client | 20 |
| Tests, CI and operations | 25 |
| Documentation | 10 |
