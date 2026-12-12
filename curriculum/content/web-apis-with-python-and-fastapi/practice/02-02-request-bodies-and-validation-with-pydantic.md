---
title: A validated events API
kind: homework
submit: [link, text]
points: 20
minutes: 120
---

## Task

Build a FastAPI app (data in memory is fine) for event registrations.

1. Models: `EventCreate` (title 3–100 characters, `starts_at` as a `datetime` that must be in the future, `capacity` 1–10,000, optional `description` up to 2,000 characters), `EventPublic` (adds `id` and `registered`), and `RegistrationCreate` (name, email).
2. Endpoints:
   - `POST /events` → 201 with `Location`;
   - `GET /events` with `limit` (1–50) and `offset`, and an optional `upcoming_only` boolean;
   - `GET /events/{id}` → 404 if missing;
   - `POST /events/{id}/registrations` → 201, or **409** when the event is full or the email is already registered for it.
3. Use `extra="forbid"` on input models and show what happens when a client sends an unknown field.
4. Show at least six requests with curl (or an API client), including three that fail with 404, 409 and 422, with their responses.
5. Explain in a paragraph why `registered` isn't part of `EventCreate`.

## What to hand in

A link to your repository and a text answer with the requests, responses and explanation.

## How it's graded

| Criterion | Points |
| --- | --- |
| Correct models with constraints and a custom validator for the date | 6 |
| Endpoints with correct status codes and Location header | 6 |
| 409 rules implemented correctly | 3 |
| Demonstrated requests including failures | 3 |
| Clear explanation of input vs output models | 2 |
