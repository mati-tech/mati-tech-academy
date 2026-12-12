---
title: Documentation and versioning
module: 5
position: 3
minutes: 30
objectives:
  - Improve the generated OpenAPI documentation with metadata, examples and tags
  - Use the OpenAPI document to generate clients and tests
  - Tell breaking from non-breaking changes
  - Version an API and deprecate old behaviour
skills: [http-api-design, api-testing-deployment]
sources:
  - title: "FastAPI: Metadata and docs URLs"
    url: https://fastapi.tiangolo.com/tutorial/metadata/
  - title: "FastAPI: Declare request example data"
    url: https://fastapi.tiangolo.com/tutorial/schema-extra-example/
  - title: "OpenAPI Specification"
    url: https://spec.openapis.org/oas/latest.html
---

## Why this matters

An API is only as useful as its documentation: developers decide in minutes whether they can work with it. FastAPI generates a correct OpenAPI description for free; a little extra effort makes it genuinely helpful. And once people rely on your API, you need a way to improve it without breaking them: versioning and deprecation.

## Better documentation

```python
from fastapi import FastAPI
from pydantic import BaseModel, Field

app = FastAPI(
    title="Shop API",
    version="1.2.0",
    description="Products, orders and customers for the demo shop. All prices are in euros.",
    contact={"name": "API team", "email": "api@example.com"},
)


class ItemCreate(BaseModel):
    name: str = Field(min_length=1, max_length=100, examples=["Desk lamp"])
    price: float = Field(gt=0, description="Price in euros, including VAT", examples=[29.9])


@app.post(
    "/items",
    status_code=201,
    tags=["items"],
    summary="Create an item",
    responses={409: {"description": "An item with this name already exists"}},
)
def create_item(item: ItemCreate):
    """Create a new item in the catalogue. Names must be unique (case-insensitive)."""
    ...
```

- `title`, `version`, `description` and `contact` appear at the top of `/docs`.
- `Field(description=..., examples=[...])` explains fields and pre-fills "Try it out".
- `tags` group endpoints; `summary` and the docstring describe them; `responses` documents extra status codes.
- In production you may disable or protect the docs (`FastAPI(docs_url=None, redoc_url=None)`) for private APIs, but keep the OpenAPI file available to your own developers.

Also write a short **guide** (README or a docs site): how to authenticate, an example request, pagination and error format, rate limits, and a changelog.

## The OpenAPI document as a tool

`/openapi.json` is a machine-readable contract. You can:

- **generate clients** in TypeScript, Kotlin, Swift and other languages (OpenAPI Generator, openapi-typescript);
- **import** it into API tools (Bruno, Insomnia, Postman);
- **check for breaking changes** in CI by comparing the new document with the previous release (tools such as oasdiff);
- **run contract tests** that call every documented endpoint (for example with Schemathesis against a test environment).

## Breaking and non-breaking changes

| Usually safe (non-breaking) | Breaking |
| --- | --- |
| Adding a new endpoint | Removing or renaming an endpoint or field |
| Adding an optional request field | Making an optional field required |
| Adding a field to a response | Changing a field's type or meaning |
| Adding a new enum value in a response (if clients tolerate unknown values) | Changing status codes or error formats |
| Relaxing a validation limit | Tightening validation (shorter max length) |

Clients should **ignore unknown fields** in responses; servers should avoid surprises.

## Versioning

When a breaking change is unavoidable, publish a new version and keep the old one running for a while:

- **URL versioning:** `/v1/items`, `/v2/items`. Simple and visible; the most common choice. In FastAPI: `app.include_router(items_v1.router, prefix="/v1")` and `prefix="/v2"`.
- **Header versioning:** `Accept: application/vnd.example.v2+json` or a custom `API-Version` header. Cleaner URLs, harder to test in a browser.
- **Date-based versions** (used by some large APIs): clients pin a version date.

Whatever you choose:

1. Announce the change with a timeline.
2. Mark old endpoints **deprecated** (`@router.get(..., deprecated=True)` shows them struck through in `/docs`) and send a `Deprecation` header and a `Sunset` header with the retirement date.
3. Monitor who still calls the old version, contact them, and retire it on schedule. Forgotten old versions are a security risk (OWASP API9).

## Common mistakes

- **No examples or descriptions** in the docs.
- **Silent breaking changes** in an existing version.
- **Versioning every small change**, multiplying maintenance.
- **Never retiring** old versions.

## Try it

Classify each change as breaking or not: (1) adding `stock` to item responses; (2) renaming `price` to `price_eur`; (3) adding optional query parameter `category` to `GET /items`; (4) changing `GET /items` from returning a list to returning `{"items": [...], "total": n}`.

Possible answers: (1) Not breaking. (2) Breaking. (3) Not breaking. (4) Breaking: clients expecting a list will fail. Do it in a new version (or design it this way from the start, lesson 3.1).

## Summary

- Add metadata, field descriptions, examples, tags and documented error responses; write a short guide.
- `/openapi.json` powers client generation, tooling, breaking-change checks and contract tests.
- Adding is usually safe; removing, renaming, retyping or tightening is breaking.
- Version with URLs (or headers), deprecate with notice and headers, and retire old versions.

## Key terms

- **OpenAPI document:** A machine-readable description of an API.
- **Breaking change:** A change that can make existing clients fail.
- **Deprecation:** Marking something as scheduled for removal.
- **Sunset date:** When a deprecated version will stop working.
- **Contract test:** A test checking that an API matches its documented contract.
