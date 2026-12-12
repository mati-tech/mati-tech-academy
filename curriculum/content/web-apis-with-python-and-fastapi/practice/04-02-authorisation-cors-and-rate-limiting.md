---
title: Secure the notes API
kind: homework
submit: [link, text]
points: 20
minutes: 180
---

## Task

Build a personal notes API where each user sees only their own notes.

1. `POST /auth/register` (email, password of at least 12 characters, stored as a slow salted hash) and `POST /auth/token` (OAuth2 password flow returning a JWT that expires in 15 minutes).
2. A `get_current_user` dependency; `GET /me`.
3. Notes: `POST /notes`, `GET /notes` (only the user's, paginated), `GET/PATCH/DELETE /notes/{id}` returning **404** for notes that belong to someone else.
4. An `admin` role that may `GET /admin/stats` (number of users and notes); ordinary users get 403.
5. CORS allowing only `http://localhost:5173`, read from settings.
6. Rate-limit `/auth/token` to 5 attempts per minute per IP (any working approach; explain its limits with several instances).
7. Write at least eight tests with TestClient, including: no token → 401; expired token → 401; user B can't read, change or delete user A's note; non-admin → 403; the password hash never appears in responses.

## What to hand in

A link to the repository and a text answer with the test output and a short description of each security control.

## How it's graded

| Criterion | Points |
| --- | --- |
| Correct password hashing and token issuing/verification | 5 |
| Object-level authorisation on every note endpoint | 5 |
| Admin role enforced | 2 |
| CORS and rate limiting configured and explained | 3 |
| Eight meaningful security tests passing | 5 |
