---
title: Designing a REST resource
module: 3
position: 1
minutes: 30
objectives:
  - Model an API around resources and collections
  - Map create, read, update and delete to methods and URLs
  - Add pagination, filtering and sorting
  - Design nested resources and actions
skills: [http-api-design]
sources:
  - title: "Microsoft: RESTful web API design"
    url: https://learn.microsoft.com/en-us/azure/architecture/best-practices/api-design
  - title: "Google Cloud: API design guide"
    url: https://cloud.google.com/apis/design
  - title: "Zalando RESTful API guidelines"
    url: https://opensource.zalando.com/restful-api-guidelines/
---

## Why this matters

Code is easy to change; a published API is not. Clients build on your URLs, field names and behaviours, and every inconsistency costs them time. Ten minutes of design before coding, following widely used conventions, saves months of confusion and breaking changes later.

## Resources and collections

REST APIs are organised around **resources** (nouns), not actions:

| Method and path | Meaning | Success |
| --- | --- | --- |
| `GET /products` | List products (a collection) | 200 with a list |
| `POST /products` | Create a product | 201 + `Location` |
| `GET /products/42` | Get one product | 200 |
| `PUT /products/42` | Replace it | 200 |
| `PATCH /products/42` | Change some fields | 200 |
| `DELETE /products/42` | Delete it | 204 |

Conventions:

- **Plural nouns** for collections (`/products`, `/orders`), lowercase, hyphens for multiple words (`/order-items`).
- **No verbs in paths** (`/getProducts`, `/products/42/delete`): the method is the verb.
- **Consistent field names** (pick `snake_case` or `camelCase` and keep it), ISO 8601 dates in UTC (`"2026-12-12T10:30:00Z"`), and IDs as strings or integers consistently.
- Return the **created or updated resource** in the response, so clients don't need another request.

## Nested resources and actions

Use nesting for clear ownership, one level deep:

- `GET /orders/1017/items` — items of order 1017.
- `POST /products/42/reviews` — add a review to product 42.

For operations that aren't simple CRUD, model them as a sub-resource or a state change:

- `POST /orders/1017/cancellation` (or `PATCH /orders/1017` with `{"status": "cancelled"}`),
- `POST /payments/88/refunds`.

## Pagination

Never return an unbounded list. Two common styles:

**Offset/limit** (simple, fine for small data):

```text
GET /products?offset=40&limit=20
```

```json
{"items": [ ... ], "total": 532, "offset": 40, "limit": 20}
```

**Cursor-based** (stable and fast for large or changing data):

```text
GET /products?limit=20&cursor=eyJpZCI6MTIwfQ
```

```json
{"items": [ ... ], "next_cursor": "eyJpZCI6MTQwfQ"}
```

The cursor encodes where the last page ended (for example the last ID), so new rows don't shift pages and the database can seek directly instead of skipping thousands of rows. Always enforce a **maximum limit**.

## Filtering and sorting

Use query parameters with clear names:

```text
GET /products?category=lighting&min_price=10&max_price=50&sort=-price,name
```

Here `-price` means descending price, then ascending name. **Whitelist** which fields can be filtered and sorted: passing user input straight into `ORDER BY` invites errors and SQL injection.

## Designing before coding

Write the design first, as a table or an OpenAPI sketch: endpoints, request and response bodies, status codes and errors. Review it with the people building the client (front-end or mobile developers). FastAPI then turns the design into code and keeps `/docs` in sync.

## Common mistakes

- **Verbs in URLs** and inconsistent pluralisation.
- **Unbounded lists** that slow down as data grows.
- **Exposing database structure** (join tables, internal IDs) in the API.
- **Sorting by any client-supplied column name.**

## Try it

Design the endpoints for a library API with books, members and loans: borrow a book, return it, list a member's current loans, and search books by author with pagination.

Possible answer: `GET/POST /books`, `GET/PATCH/DELETE /books/{id}`, `GET /books?author=…&limit=20&cursor=…`; `GET/POST /members`, `GET /members/{id}`; `POST /loans` with `{"book_id", "member_id"}` → 201 (borrow; 409 if the book is already on loan); `PATCH /loans/{id}` with `{"returned_at": "…"}` or `POST /loans/{id}/return` (return); `GET /members/{id}/loans?status=active` (current loans).

## Summary

- Model resources as plural nouns; let HTTP methods be the verbs.
- Nest one level for ownership; model special operations as sub-resources or state changes.
- Always paginate (offset or cursor) with a maximum limit; whitelist filters and sorts.
- Design and review the API before coding.

## Key terms

- **Resource:** A thing the API exposes, identified by a URL.
- **Collection:** A list of resources of one type.
- **CRUD:** Create, read, update, delete.
- **Pagination:** Splitting large result sets into pages.
- **Cursor:** An opaque marker of where the next page starts.
