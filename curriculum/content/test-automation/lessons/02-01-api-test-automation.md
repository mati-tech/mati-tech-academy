---
title: API test automation
module: 2
position: 1
minutes: 40
objectives:
  - Test HTTP APIs systematically
  - Check status codes, schemas and errors
  - Test authentication and edge cases
skills: [ui-api-test-automation]
sources:
  - title: "Starlette: Test client"
    url: https://www.starlette.io/testclient/
  - title: "OWASP API Security Top 10 (2023)"
    url: https://owasp.org/API-Security/editions/2023/en/0x11-t10/
  - title: "RFC 9110: HTTP semantics (status codes)"
    url: https://www.rfc-editor.org/rfc/rfc9110
---

## Why this matters

Most business logic in modern applications sits behind APIs, used by web front ends, mobile apps and partners. API tests check that logic directly: they're much faster and more stable than UI tests (no browser, no rendering, no locators), yet exercise real request handling, validation, authentication and data access. For most products, the API layer is where the bulk of automated checks beyond unit tests should live.

## What to check

- **Status codes**: 200/201 for success, 400/422 for invalid input, 401 unauthenticated, 403 forbidden, 404 not found, 409 conflicts.
- **Response body**: values and **schema** (required fields, types, no unexpected sensitive fields).
- **Headers**: content type, caching, security headers, pagination links.
- **Business rules**: totals, state transitions (an order can't be paid twice).
- **Authorisation**: each role, and other users' resources (lesson 3.3 of Ethical Hacking covers why).
- **Edge cases**: empty lists, maximum sizes, Unicode, missing fields, wrong types, duplicates.

Tools: pytest with an HTTP client (requests, httpx) against a running service, or an in-process test client (Starlette/FastAPI `TestClient`, Django's test client) for speed; Postman/Newman, REST Assured (Java), Karate, or Schemathesis to generate tests from OpenAPI.

## Testing an orders API

The example builds a small orders API and a pytest suite that checks status codes, response schemas (with Pydantic), authentication, authorisation and a business rule, then runs it:

```python
import subprocess, sys, tempfile, textwrap
proj = tempfile.mkdtemp()
open(f"{proj}/app.py", "w").write(textwrap.dedent('''
    from starlette.applications import Starlette
    from starlette.responses import JSONResponse
    from starlette.routing import Route
    TOKENS = {"t-ana": "ana", "t-ben": "ben"}
    ORDERS = {}
    def user(request): return TOKENS.get(request.headers.get("authorization", "").removeprefix("Bearer "))
    async def create(request):
        u = user(request)
        if not u: return JSONResponse({"error": "unauthenticated"}, 401)
        body = await request.json()
        if not isinstance(body.get("items"), list) or not body["items"]: return JSONResponse({"error": "items required"}, 422)
        oid = len(ORDERS) + 1
        ORDERS[oid] = {"id": oid, "owner": u, "items": body["items"], "status": "new",
                       "total": round(sum(i["qty"] * i["price"] for i in body["items"]), 2)}
        return JSONResponse(ORDERS[oid], 201)
    async def get(request):
        u = user(request); o = ORDERS.get(int(request.path_params["oid"]))
        if not u: return JSONResponse({"error": "unauthenticated"}, 401)
        if not o or o["owner"] != u: return JSONResponse({"error": "not found"}, 404)
        return JSONResponse(o)
    async def pay(request):
        u = user(request); o = ORDERS.get(int(request.path_params["oid"]))
        if not o or o["owner"] != u: return JSONResponse({"error": "not found"}, 404)
        if o["status"] != "new": return JSONResponse({"error": "already paid"}, 409)
        o["status"] = "paid"; return JSONResponse(o)
    app = Starlette(routes=[Route("/orders", create, methods=["POST"]), Route("/orders/{oid}", get),
                            Route("/orders/{oid}/pay", pay, methods=["POST"])])
'''))
open(f"{proj}/test_api.py", "w").write(textwrap.dedent('''
    import pytest
    from pydantic import BaseModel
    from starlette.testclient import TestClient
    from app import app, ORDERS
    class Order(BaseModel):
        id: int; owner: str; status: str; total: float; items: list
    @pytest.fixture
    def client():
        ORDERS.clear(); return TestClient(app)
    ANA = {"Authorization": "Bearer t-ana"}; BEN = {"Authorization": "Bearer t-ben"}
    def create(client, headers=ANA, items=[{"sku": "bag-1", "qty": 2, "price": 19.99}]):
        return client.post("/orders", json={"items": items}, headers=headers)
    def test_create_returns_201_and_valid_schema(client):
        r = create(client)
        assert r.status_code == 201
        order = Order.model_validate(r.json())
        assert order.total == 39.98 and order.status == "new"
    @pytest.mark.parametrize("payload", [{}, {"items": []}, {"items": "bag"}])
    def test_invalid_items_rejected(client, payload):
        assert client.post("/orders", json=payload, headers=ANA).status_code == 422
    def test_requires_authentication(client):
        assert client.post("/orders", json={"items": [{"sku": "x", "qty": 1, "price": 1}]}).status_code == 401
    def test_other_users_order_is_not_visible(client):
        oid = create(client).json()["id"]
        assert client.get(f"/orders/{oid}", headers=BEN).status_code == 404
    def test_cannot_pay_twice(client):
        oid = create(client).json()["id"]
        assert client.post(f"/orders/{oid}/pay", headers=ANA).status_code == 200
        assert client.post(f"/orders/{oid}/pay", headers=ANA).status_code == 409
    def test_response_has_no_internal_fields(client):
        assert set(create(client).json()) == {"id", "owner", "items", "status", "total"}
'''))
r = subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider"], cwd=proj, capture_output=True, text=True)
print(r.stdout.strip().splitlines()[-1])
```

```text
8 passed in 0.14s
```

Eight checks (one parametrised three ways) cover the main contract of the API in well under a second: happy path with schema, validation errors, authentication, authorisation between users, a state rule and an exact field list (which catches accidental leaks of new internal fields). The same tests can run against a deployed environment by swapping the in-process client for an HTTP client and a base URL.

## Common mistakes

- **Only testing the happy path.**
- **Checking status codes but not bodies or schemas.**
- **Ignoring authorisation between users.**
- **Tests depending on data left by other tests** (lesson 2.2).
- **Hard-coded environment URLs and secrets** in tests.

## Try it

Write the list of tests you'd add for `DELETE /orders/{id}` (cancel an order).

Possible answer: 204 or 200 for the owner cancelling a new order, then GET shows status "cancelled"; 409 when cancelling a paid or shipped order (per business rules); 404 for another user's order and for non-existent IDs; 401 without a token; idempotency (cancelling twice gives a consistent response); side effects (stock released, payment refunded if applicable); and the audit log entry if the system records one.

## Summary

- API tests check business logic directly: fast, stable and close to real behaviour.
- Check status codes, schemas, headers, business rules, authentication, authorisation and edge cases.
- Use in-process test clients for speed and HTTP clients for deployed environments.

## Key terms

- **API test:** A test calling an application programming interface directly.
- **Status code:** The HTTP result code of a response.
- **Schema validation:** Checking a response's structure and types.
- **Test client:** A client that calls an application in-process, without a network.
- **Idempotency:** Repeating a request has the same effect as doing it once.
