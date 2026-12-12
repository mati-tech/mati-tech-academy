---
title: A database-backed library API
kind: homework
submit: [link, text]
points: 20
minutes: 180
---

## Task

Build the library API you designed in lesson 3.1's Try it, with SQLModel and SQLite (or PostgreSQL).

1. Tables: `Book` (title, author, isbn unique, year), `Member` (name, email unique), `Loan` (book, member, borrowed_at, due_at, returned_at nullable).
2. Endpoints: CRUD for books and members; `POST /loans` to borrow (409 if the book is already on loan); `POST /loans/{id}/return`; `GET /members/{id}/loans?status=active|returned`; `GET /books?author=…&limit=…&offset=…`.
3. Use a session dependency, separate create/update/public models, `exclude_unset=True` for updates, and a maximum page size.
4. Structure the project with routers (`books`, `members`, `loans`), a `database.py` and a `config.py` reading `DATABASE_URL`.
5. Add Alembic and create an initial migration; then add a column (for example `Book.language`) with a second migration.
6. Explain how you prevent the same book from being borrowed twice at the same time.

## What to hand in

A link to the repository (with a README explaining how to run it) and a text answer with example requests and your explanation for step 6.

## How it's graded

| Criterion | Points |
| --- | --- |
| Correct tables and relationships | 4 |
| Endpoints with correct status codes, pagination and filtering | 6 |
| Clean structure with dependencies, routers and settings | 4 |
| Working migrations | 3 |
| Sound explanation of the double-borrow rule | 3 |
