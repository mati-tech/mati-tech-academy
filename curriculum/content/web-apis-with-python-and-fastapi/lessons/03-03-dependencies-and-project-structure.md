---
title: Dependencies and project structure
module: 3
position: 3
minutes: 30
objectives:
  - Use FastAPI's dependency injection with Depends
  - Write reusable dependencies for pagination, settings and the current user
  - Split an application into routers and modules
  - Manage configuration with pydantic-settings
skills: [fastapi-development]
sources:
  - title: "FastAPI: Dependencies"
    url: https://fastapi.tiangolo.com/tutorial/dependencies/
  - title: "FastAPI: Bigger applications – multiple files"
    url: https://fastapi.tiangolo.com/tutorial/bigger-applications/
  - title: "FastAPI: Settings and environment variables"
    url: https://fastapi.tiangolo.com/advanced/settings/
---

## Why this matters

As an API grows, the same code appears in many endpoints: get a database session, read pagination parameters, find the logged-in user, check permissions. Copying it is a recipe for bugs (one endpoint forgets the permission check). FastAPI's **dependencies** let you write such code once and declare where it's needed. A clear **project structure** keeps a growing codebase navigable.

## Dependencies

A dependency is any function (or class) that FastAPI calls **before** your endpoint, passing in its result:

```python
from typing import Annotated
from fastapi import Depends, FastAPI, Query
from pydantic import BaseModel

app = FastAPI()


class Page(BaseModel):
    offset: int
    limit: int


def pagination(
    offset: Annotated[int, Query(ge=0)] = 0,
    limit: Annotated[int, Query(ge=1, le=100)] = 20,
) -> Page:
    return Page(offset=offset, limit=limit)


PageDep = Annotated[Page, Depends(pagination)]


@app.get("/products")
def list_products(page: PageDep):
    return {"offset": page.offset, "limit": page.limit}


@app.get("/orders")
def list_orders(page: PageDep):
    return {"offset": page.offset, "limit": page.limit}
```

- Dependencies can declare their own parameters (query, path, headers, bodies) and their own dependencies; FastAPI resolves the whole tree.
- They show up correctly in `/docs`.
- A dependency with `yield` (like `get_session` in lesson 3.2) can run clean-up code after the response.
- A dependency can **raise** `HTTPException`, stopping the request: that's how authentication checks work (lesson 4.1).
- In tests, you can replace any dependency with `app.dependency_overrides` (lesson 5.1).

Dependencies can also be attached to a whole router: `APIRouter(dependencies=[Depends(require_admin)])`.

## Settings

Read configuration from environment variables (and an optional `.env` file) with **pydantic-settings**, validated like any model:

```python
# app/config.py
from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env")

    database_url: str = "sqlite:///shop.db"
    secret_key: str                       # required: start-up fails if it's missing
    access_token_minutes: int = 15
    cors_origins: list[str] = []


@lru_cache
def get_settings() -> Settings:
    return Settings()
```

`SECRET_KEY=... DATABASE_URL=...` in the environment fill the fields (names are case-insensitive). A missing required setting fails at start-up, not in the middle of a request. Install with `pip install pydantic-settings`; keep `.env` out of Git.

## Project structure

A layout that scales well:

```text
shop-api/
├── app/
│   ├── main.py            # creates the FastAPI app, includes routers, lifespan
│   ├── config.py          # Settings
│   ├── database.py        # engine, get_session, SessionDep
│   ├── models.py          # SQLModel tables and schemas (or a models/ package)
│   ├── dependencies.py    # pagination, current user, permissions
│   └── routers/
│       ├── items.py
│       ├── orders.py
│       └── auth.py
├── tests/
├── alembic/               # migrations
├── requirements.txt
└── Dockerfile
```

A router groups related endpoints:

```python
# app/routers/items.py
from fastapi import APIRouter

router = APIRouter(prefix="/items", tags=["items"])


@router.get("")
def list_items():
    return []
```

```python
# app/main.py
from fastapi import FastAPI
from app.routers import items, orders

app = FastAPI(title="Shop API")
app.include_router(items.router)
app.include_router(orders.router)
```

Run with `fastapi dev app/main.py`. `tags` group the endpoints in `/docs`. Keep endpoint functions thin: validation in models, database access in small functions or a service layer, so logic can be tested without HTTP.

## Common mistakes

- **Copy-pasting checks** into each endpoint instead of a dependency.
- **Reading `os.environ` all over the code** instead of one settings object.
- **One 2,000-line `main.py`.**
- **Circular imports** between routers and models; keep shared things in modules that don't import routers.

## Try it

1. Write a dependency `require_api_key` that reads an `X-API-Key` header and raises 401 if it doesn't match a value from the settings. Apply it to a router.
2. Where would you put a function that calculates an order's total with discounts, and why?

Possible answers: 1. `def require_api_key(x_api_key: Annotated[str | None, Header()] = None, settings: Annotated[Settings, Depends(get_settings)] = ...)`: compare with `secrets.compare_digest(x_api_key or "", settings.api_key)` and raise `HTTPException(401)` if it doesn't match; then `APIRouter(dependencies=[Depends(require_api_key)])`. (Header names with dashes become underscores in parameter names.) 2. In a separate module (for example `app/services/pricing.py`) as a plain function, not in the endpoint, so it can be unit-tested without HTTP and reused.

## Summary

- `Depends` injects reusable logic (sessions, pagination, settings, current user); dependencies can raise errors and clean up.
- pydantic-settings validates configuration from the environment; required settings fail fast.
- Split apps into routers with prefixes and tags; keep endpoints thin.

## Key terms

- **Dependency injection:** Supplying a function's requirements from outside rather than creating them inside.
- **Router:** A group of related endpoints with a common prefix.
- **Settings:** Validated configuration loaded from the environment.
- **Service layer:** Plain functions or classes holding business logic, separate from HTTP code.
