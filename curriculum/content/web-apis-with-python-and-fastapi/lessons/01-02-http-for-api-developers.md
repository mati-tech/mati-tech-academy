---
title: HTTP for API developers
module: 1
position: 2
minutes: 30
objectives:
  - Use HTTP methods with their meaning, safety and idempotency
  - Choose the right status codes
  - Use the headers APIs depend on
  - Send requests with curl and read the responses
skills: [http-api-design]
sources:
  - title: "MDN: HTTP request methods"
    url: https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Methods
  - title: "MDN: HTTP response status codes"
    url: https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Status
  - title: "RFC 9110: HTTP Semantics"
    url: https://www.rfc-editor.org/rfc/rfc9110
---

## Why this matters

HTTP is the language your API speaks. Clients, proxies, caches, monitoring tools and other developers all interpret your methods and status codes by HTTP's rules. Using them correctly makes an API predictable; using them wrongly ("200 OK" with an error inside) makes clients fragile and debugging slow.

## A request and a response

```text
POST /orders HTTP/1.1
Host: api.example.com
Content-Type: application/json
Authorization: Bearer eyJhbGciOi...

{"product_id": 42, "quantity": 2}
```

```text
HTTP/1.1 201 Created
Content-Type: application/json
Location: /orders/1017

{"id": 1017, "product_id": 42, "quantity": 2, "status": "pending"}
```

A request has a **method**, a **path** (plus an optional query string), **headers** and an optional **body**. A response has a **status code**, headers and an optional body.

## Methods

| Method | Meaning | Safe? | Idempotent? |
| --- | --- | --- | --- |
| `GET` | Read a resource | Yes | Yes |
| `POST` | Create a resource or trigger an action | No | No |
| `PUT` | Replace a resource completely | No | Yes |
| `PATCH` | Change part of a resource | No | Not necessarily |
| `DELETE` | Delete a resource | No | Yes |

- **Safe:** doesn't change anything on the server. Never change data in a `GET`: crawlers, previews and caches call GETs freely.
- **Idempotent:** doing it twice has the same effect as once. If a `PUT` times out, the client can safely retry it; retrying a `POST` might create two orders (lesson 6.2 shows idempotency keys).

## Status codes

| Code | Meaning | Typical use |
| --- | --- | --- |
| **200 OK** | Success with a body | GET, or PUT/PATCH returning the resource |
| **201 Created** | A resource was created | POST, with a `Location` header |
| **204 No Content** | Success, no body | DELETE |
| **400 Bad Request** | Malformed request | Invalid JSON |
| **401 Unauthorized** | Not authenticated (missing or bad credentials) | No or expired token |
| **403 Forbidden** | Authenticated but not allowed | User accessing someone else's data |
| **404 Not Found** | No such resource | Unknown ID |
| **409 Conflict** | Conflicts with current state | Email already registered |
| **422 Unprocessable Content** | Well-formed but invalid data | Validation errors (FastAPI's default) |
| **429 Too Many Requests** | Rate limit exceeded | With `Retry-After` |
| **500 Internal Server Error** | A bug on the server | Never on purpose |
| **503 Service Unavailable** | Temporarily down or overloaded | Maintenance |

Rule of thumb: **4xx means the client should change something; 5xx means the server has a problem.**

## Headers APIs rely on

- `Content-Type: application/json` — the format of the body.
- `Accept` — formats the client wants.
- `Authorization: Bearer <token>` — credentials (lesson 4.1).
- `Location` — where a new resource lives.
- `Cache-Control`, `ETag` — caching and conditional requests.
- `Retry-After` — when to try again.

## curl

`curl` sends HTTP requests from the terminal:

```bash
curl -i https://api.github.com/repos/python/cpython          # -i shows status and headers
curl -s https://api.github.com/repos/python/cpython | python -m json.tool | head
curl -X POST http://localhost:8000/items \
     -H "Content-Type: application/json" \
     -d '{"name": "Desk lamp", "price": 29.9}'
```

`-X` sets the method, `-H` adds a header, `-d` sends a body (and implies POST), `-i` includes response headers, `-s` hides progress. GUI clients such as Bruno, Insomnia or Postman do the same with a form.

## Common mistakes

- **Changing data with GET.**
- **200 for everything**, with `"error": ...` in the body.
- **401 vs 403** confusion: 401 = who are you?; 403 = I know who you are, and no.
- **Missing `Content-Type`** on JSON requests, so the server can't parse the body.

## Try it

Choose the method and status code for each:

1. A client registers a new user successfully.
2. A client asks for order 999, which doesn't exist.
3. A logged-in user tries to delete another user's order.
4. A client deletes its own order successfully.

Possible answers: 1. `POST /users` → 201 Created (with `Location: /users/{id}`). 2. `GET /orders/999` → 404 Not Found. 3. `DELETE /orders/{id}` → 403 Forbidden (or 404 if you don't want to reveal that it exists). 4. `DELETE /orders/{id}` → 204 No Content.

## Summary

- Requests have a method, path, headers and body; responses a status code, headers and body.
- GET is safe; GET, PUT and DELETE are idempotent; POST is neither.
- Use status codes honestly: 2xx success, 4xx client errors, 5xx server errors.
- curl and API clients let you test any API.

## Key terms

- **HTTP method:** The action requested (GET, POST, PUT, PATCH, DELETE).
- **Status code:** A three-digit result code.
- **Safe method:** A method that doesn't change server state.
- **Idempotent:** Repeating the request has the same effect as doing it once.
- **Header:** A name–value pair carrying metadata.
