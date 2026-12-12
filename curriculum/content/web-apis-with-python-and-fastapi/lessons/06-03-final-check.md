---
title: Final check
module: 6
position: 3
minutes: 30
objectives:
  - Review the main ideas of the whole course
  - Walk through a request from client to database and back
  - Show the course outcomes in a final quiz
skills: [http-api-design, fastapi-development, api-security, api-testing-deployment]
sources:
  - title: "FastAPI documentation"
    url: https://fastapi.tiangolo.com/
  - title: "OWASP API Security Top 10 (2023)"
    url: https://owasp.org/API-Security/editions/2023/en/0x11-t10/
---

## You've reached the end

You started with "what is an API?". Now you can design resources and status codes, build endpoints with validated input and filtered output, store data with SQLModel, structure a project with dependencies and routers, authenticate with hashed passwords and tokens, enforce authorisation, defend against the OWASP API risks, test everything, document and version it, deploy it, and integrate with other APIs safely.

## Review: what you can now do

| Module | You can… |
| --- | --- |
| 1. APIs and HTTP | Explain APIs and JSON; use methods, status codes and headers; run a FastAPI app with live docs |
| 2. Endpoints | Validate path, query and body data; use Pydantic models; return the right codes and errors |
| 3. Data and structure | Design REST resources with pagination; use SQLModel sessions and migrations; use dependencies, settings and routers |
| 4. Security | Hash passwords; issue and verify JWTs; check ownership and roles; configure CORS and rate limits; apply the OWASP API Top 10 |
| 5. Quality | Test with TestClient and overrides; use async correctly; document and version APIs |
| 6. Shipping | Containerise and deploy; consume APIs with timeouts, retries and idempotency; verify webhooks |

## One request, end to end

`PATCH /v1/orders/1017` with a JSON body and a bearer token:

1. **TLS and proxy:** the platform terminates HTTPS and forwards the request; CORS allows the front end's origin.
2. **Rate limit:** the gateway or middleware checks the client's request rate.
3. **Routing:** FastAPI matches the router `/v1/orders` and the path operation.
4. **Dependencies:** a session is opened; `get_current_user` verifies the token's signature and expiry and loads the user.
5. **Validation:** the body is parsed into `OrderUpdate` (only allowed fields, limits checked) — 422 if invalid.
6. **Authorisation:** the order is loaded; if it's not the user's, 404; if it has shipped, 409.
7. **Change:** `model_dump(exclude_unset=True)` is applied; the session commits.
8. **Response:** the result is filtered through `OrderPublic` and returned with 200.
9. **After:** a background job notifies the warehouse; logs record the request with an ID; tests in CI prove all of the above.

## Where to go next

- **Databases in depth** (indexes, transactions, migrations) and **caching** with Redis.
- **Containers, CI/CD and cloud** courses for running APIs at scale.
- **Front-end development** to build clients for your API.
- **GraphQL or gRPC** for other API styles.

## Common mistakes to avoid from now on

- Missing ownership checks.
- One model for input, storage and output.
- Unbounded lists and requests.
- Secrets in code, tokens that never expire.
- No tests for the unhappy paths.

## Try it

Pick an app you use every day and sketch its API: five resources, their main endpoints and status codes, the authentication method, and three authorisation rules. Then compare your sketch with the course checklist in lesson 4.3.

## Summary

- Good APIs are designed for clients, validated at the edges, secure by default, tested, documented and versioned.
- FastAPI, Pydantic and SQLModel make these practices fast to apply; the principles carry over to any framework.

## Key terms

- **Middleware:** Code that runs for every request before and after the endpoint.
- **API gateway:** A service in front of APIs handling routing, authentication and rate limits.
