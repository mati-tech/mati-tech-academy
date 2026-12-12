---
title: Testing APIs
module: 5
position: 1
minutes: 35
objectives:
  - Write API tests with FastAPI's TestClient and pytest
  - Use a separate test database with dependency overrides
  - Test validation, authentication and authorisation rules
  - Run tests automatically in CI
skills: [api-testing-deployment]
sources:
  - title: "FastAPI: Testing"
    url: https://fastapi.tiangolo.com/tutorial/testing/
  - title: "FastAPI: Testing dependencies with overrides"
    url: https://fastapi.tiangolo.com/advanced/testing-dependencies/
  - title: "pytest documentation: fixtures"
    url: https://docs.pytest.org/en/stable/explanation/fixtures.html
---

## Why this matters

An API is a contract; tests are how you prove you keep it. Every change (a new field, a refactor, a library upgrade) can silently break a client or open a security hole. Automated API tests run in seconds, catch those regressions, and document how the API is supposed to behave, including the "unhappy paths" that manual clicking in `/docs` never covers.

## TestClient

FastAPI's `TestClient` (built on the `httpx` library) calls your app in memory, without starting a server:

```python
# tests/test_health.py
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}
```

```bash
pip install pytest httpx
pytest -q
```

## A test database with fixtures

Tests must not touch your real data, and each test should start from a known state. Override the session dependency (lesson 3.3) with an in-memory SQLite database:

```python
# tests/conftest.py
import pytest
from fastapi.testclient import TestClient
from sqlmodel import Session, SQLModel, create_engine
from sqlmodel.pool import StaticPool

from app.database import get_session
from app.main import app


@pytest.fixture
def session():
    engine = create_engine("sqlite://", connect_args={"check_same_thread": False},
                           poolclass=StaticPool)        # one shared in-memory database
    SQLModel.metadata.create_all(engine)
    with Session(engine) as session:
        yield session


@pytest.fixture
def client(session):
    app.dependency_overrides[get_session] = lambda: session
    yield TestClient(app)
    app.dependency_overrides.clear()
```

Every test that asks for `client` gets a fresh, empty database.

## Testing behaviour, including errors

```python
# tests/test_items.py
def test_create_and_get_item(client):
    r = client.post("/items", json={"name": "Desk lamp", "price": 29.9})
    assert r.status_code == 201
    item = r.json()
    assert item["name"] == "Desk lamp" and "id" in item

    r = client.get(f"/items/{item['id']}")
    assert r.status_code == 200
    assert r.json() == item


def test_invalid_price_is_rejected(client):
    r = client.post("/items", json={"name": "Lamp", "price": -1})
    assert r.status_code == 422
    assert r.json()["detail"][0]["loc"] == ["body", "price"]


def test_missing_item_returns_404(client):
    assert client.get("/items/999").status_code == 404


def test_limit_is_capped(client):
    assert client.get("/items?limit=1000").status_code == 422
```

## Testing security rules

The most valuable tests prove that users **can't** do what they shouldn't:

```python
def register_and_login(client, email):
    client.post("/auth/register", json={"email": email, "password": "a-long-password-123"})
    r = client.post("/auth/token", data={"username": email, "password": "a-long-password-123"})
    return {"Authorization": f"Bearer {r.json()['access_token']}"}


def test_users_cannot_read_each_others_orders(client):
    alice = register_and_login(client, "alice@example.com")
    bob = register_and_login(client, "bob@example.com")
    order = client.post("/orders", json={"product_id": 1, "quantity": 1}, headers=alice).json()

    assert client.get(f"/orders/{order['id']}", headers=alice).status_code == 200
    assert client.get(f"/orders/{order['id']}", headers=bob).status_code == 404


def test_requests_without_token_are_rejected(client):
    assert client.get("/me").status_code == 401
```

(The login request uses `data=` because the OAuth2 password flow sends a form, not JSON.)

## What to test

- Each endpoint's **happy path** and its main **status codes** (201, 204, 404, 409, 422).
- **Validation boundaries:** minimum and maximum lengths and values.
- **Authentication** (401 without or with an expired token) and **authorisation** (403/404 for other users and non-admins).
- **Response shape**: required fields present, internal fields (password hashes) absent.
- Business rules (stock can't go negative, an order can't be cancelled after shipping).

Keep tests independent: each creates its own data. Run them in CI on every push (Docker and Testing courses) so broken changes never reach `main`.

## Common mistakes

- **Testing against the real or production database.**
- **Only happy-path tests.**
- **Tests that depend on each other's data** or order.
- **Forgetting to clear dependency overrides.**

## Try it

1. Write a test that `DELETE /items/{id}` returns 204, and that a following `GET` returns 404.
2. Write a test showing that the response of `GET /me` doesn't contain `password_hash`.

Possible answers: 1. Create an item with `client.post`, then `assert client.delete(f"/items/{id}").status_code == 204` and `assert client.get(f"/items/{id}").status_code == 404`. 2. Log in with the helper, call `client.get("/me", headers=headers)`, and `assert "password_hash" not in r.json()`.

## Summary

- `TestClient` calls the app in memory; pytest runs the tests.
- Fixtures and `dependency_overrides` give each test a fresh in-memory database.
- Test happy paths, errors, validation limits, authentication, authorisation and response shapes.
- Keep tests independent and run them in CI.

## Key terms

- **TestClient:** A client that calls a FastAPI app directly for testing.
- **Fixture:** Reusable setup for tests in pytest.
- **Dependency override:** Replacing a dependency during tests.
- **Regression test:** A test that guards against a bug coming back.
