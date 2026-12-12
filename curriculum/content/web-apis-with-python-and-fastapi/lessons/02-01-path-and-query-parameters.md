---
title: Path and query parameters
module: 2
position: 1
minutes: 30
objectives:
  - Read path parameters with type conversion and validation
  - Read optional and required query parameters
  - Add constraints with Path and Query using Annotated
  - Use enums for fixed sets of values
skills: [fastapi-development]
sources:
  - title: "FastAPI: Path parameters"
    url: https://fastapi.tiangolo.com/tutorial/path-params/
  - title: "FastAPI: Query parameters and string validations"
    url: https://fastapi.tiangolo.com/tutorial/query-params-str-validations/
---

## Why this matters

Almost every endpoint needs input: which product, which page, which filter. FastAPI reads it from the URL and converts and validates it from your type hints, so you don't write parsing code, and invalid input is rejected with a clear error before your function runs.

## Path parameters

Parts of the path in braces become function arguments:

```python
from fastapi import FastAPI

app = FastAPI()

PRODUCTS = {1: {"id": 1, "name": "Desk lamp"}, 2: {"id": 2, "name": "Chair"}}


@app.get("/products/{product_id}")
def get_product(product_id: int):
    return PRODUCTS.get(product_id, {"error": "not found"})   # proper 404s in lesson 2.3
```

- `GET /products/2` → `product_id` is the integer `2`.
- `GET /products/abc` → FastAPI responds **422** with details, without calling your function:

```json
{"detail": [{"type": "int_parsing", "loc": ["path", "product_id"],
  "msg": "Input should be a valid integer, unable to parse string as an integer", "input": "abc"}]}
```

**Order matters:** define fixed paths like `/products/featured` **before** `/products/{product_id}`, or "featured" will be treated as an ID (and fail validation).

## Query parameters

Function arguments that aren't in the path are **query parameters**: `?key=value` after the path.

```python
@app.get("/products")
def list_products(skip: int = 0, limit: int = 20, q: str | None = None):
    items = list(PRODUCTS.values())
    if q:
        items = [p for p in items if q.lower() in p["name"].lower()]
    return items[skip : skip + limit]
```

- `GET /products?q=lamp&limit=5` → `q="lamp"`, `limit=5`, `skip=0`.
- A parameter with a default is **optional**; one without a default is **required** (missing → 422).
- `bool` parameters accept `true`, `1`, `yes`, `on` (and their opposites).

## Constraints with Annotated

Add limits and documentation with `Query` and `Path`, written with `typing.Annotated`:

```python
from typing import Annotated
from fastapi import FastAPI, Path, Query

app = FastAPI()


@app.get("/products/{product_id}/reviews")
def list_reviews(
    product_id: Annotated[int, Path(ge=1, description="The product's ID")],
    limit: Annotated[int, Query(ge=1, le=100)] = 20,
    sort: Annotated[str, Query(pattern="^(newest|rating)$")] = "newest",
):
    return {"product_id": product_id, "limit": limit, "sort": sort}
```

`limit=500` or `product_id=0` now produce 422 errors. Constraints like these protect your database from huge requests and appear in `/docs`.

## Enums

For a fixed set of values, an `Enum` is clearer than a pattern:

```python
from enum import Enum


class Category(str, Enum):
    lighting = "lighting"
    furniture = "furniture"
    office = "office"


@app.get("/categories/{category}")
def by_category(category: Category):
    return {"category": category.value}
```

`/categories/garden` gives a 422 listing the allowed values, and `/docs` shows a drop-down.

## Common mistakes

- **Fixed paths after parameter paths**, so `/products/featured` never matches.
- **No upper limit** on `limit`, letting clients request millions of rows.
- **Mutable defaults** like `tags: list = []` in plain Python functions: FastAPI handles query lists with `Annotated[list[str], Query()] = []` safely, but don't reuse the pattern elsewhere.
- **Putting secrets in query strings**: URLs end up in logs and browser history. Use headers.

## Try it

1. Add `min_price` and `max_price` (both optional floats, at least 0) to `GET /products`.
2. Which status code do you get for `GET /products/{product_id}/reviews` with `limit=0`, and which field does the error point to?

Possible answers: 1. `min_price: Annotated[float | None, Query(ge=0)] = None` and the same for `max_price`, then filter with `if min_price is not None`. 2. 422, with `"loc": ["query", "limit"]` and a message like "Input should be greater than or equal to 1".

## Summary

- `{name}` in the path becomes a typed argument; conversion failures return 422.
- Other arguments are query parameters; defaults make them optional.
- `Annotated[..., Path(...)]` and `Query(...)` add limits, patterns and documentation.
- Enums restrict values; order fixed paths before parameter paths.

## Key terms

- **Path parameter:** A variable part of the URL path.
- **Query parameter:** A `key=value` pair after `?` in the URL.
- **Annotated:** A typing feature for attaching extra information to a type.
- **Enum:** A type with a fixed set of named values.
