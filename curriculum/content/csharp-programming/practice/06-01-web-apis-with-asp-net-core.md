---
title: Build a REST API
kind: homework
submit: [link, text]
points: 20
minutes: 180
---

## Task

Build an ASP.NET Core minimal API for a small domain of your choice (library loans, gym classes, recipe collection):

1. At least two related resources with full CRUD, route groups and correct status codes (200, 201 with Location, 204, 400, 404).
2. Input validation returning validation problems; business logic in services registered with dependency injection.
3. Typed configuration with `IOptions<T>` (for example a maximum page size) and paging on list endpoints.
4. Persistence with EF Core and SQLite (or PostgreSQL) with migrations committed to the repository.
5. OpenAPI document enabled; a `.http` file or curl script exercising every endpoint; at least five integration tests using `WebApplicationFactory`.

## What to hand in

A link to the repository and a text answer with sample requests and responses and test results.

## How it's graded

| Criterion | Points |
| --- | --- |
| Correct endpoints and status codes | 5 |
| Validation and service design with DI | 4 |
| Configuration and paging | 3 |
| EF Core persistence with migrations | 4 |
| Integration tests and documentation | 4 |
