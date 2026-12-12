---
title: "Responses, status codes and errors"
module: 2
position: 3
minutes: 30
objectives:
  - Set status codes on endpoints
  - Raise HTTPException for 404, 403 and other errors
  - Use response models to control and document output
  - Design a consistent error format
skills: [fastapi-development, http-api-design]
sources:
  - title: "FastAPI: Response model"
    url: https://fastapi.tiangolo.com/tutorial/response-model/
  - title: "FastAPI: Handling errors"
    url: https://fastapi.tiangolo.com/tutorial/handling-errors/
  - title: "RFC 9457: Problem Details for HTTP APIs"
    url: https://www.rfc-editor.org/rfc/rfc9457
---

## Why this matters

Clients make decisions from your responses: show the product, ask the user to log in, retry later, or report a bug. Correct status codes, predictable bodies and clear errors make your API easy to use, and **response models** guarantee you never accidentally send data you shouldn't.

## Status codes on endpoints

```python
from fastapi import FastAPI, HTTPException, Response, status
from pydantic import BaseModel, Field

app = FastAPI()


class ItemCreate(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    price: float = Field(gt=0)


class ItemPublic(BaseModel):
    id: int
    name: str
    price: float


items: dict[int, dict] = {}


@app.post("/items", response_model=ItemPublic, status_code=status.HTTP_201_CREATED)
def create_item(item: ItemCreate, response: Response):
    new_id = max(items, default=0) + 1
    items[new_id] = {"id": new_id, "internal_note": "created via API", **item.model_dump()}
    response.headers["Location"] = f"/items/{new_id}"
    return items[new_id]


@app.get("/items/{item_id}", response_model=ItemPublic)
def get_item(item_id: int):
    if item_id not in items:
        raise HTTPException(status_code=404, detail="Item not found")
    return items[item_id]


@app.delete("/items/{item_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_item(item_id: int):
    if items.pop(item_id, None) is None:
        raise HTTPException(status_code=404, detail="Item not found")
```

- `status_code=...` sets the success code; `fastapi.status` has readable names.
- `raise HTTPException(...)` stops the function and returns that status with `{"detail": "..."}`.
- A 204 response has no body, so the function returns nothing.

## Response models filter output

The stored item has an `internal_note`, but `response_model=ItemPublic` means only `id`, `name` and `price` are sent. FastAPI validates and **filters** the return value through the model. This is your safety net: even if a database row contains a password hash or internal flags, they can't leak, as long as the public model doesn't declare them. The response model also documents the output format in `/docs`.

You can also write the return type as an annotation (`def get_item(item_id: int) -> ItemPublic:`), which FastAPI uses the same way.

Lists work too: `response_model=list[ItemPublic]`.

## A consistent error format

FastAPI's defaults are `{"detail": "Item not found"}` for `HTTPException` and `{"detail": [ ... ]}` for validation errors. Many teams standardise on one documented format, such as RFC 9457 "problem details":

```json
{
  "type": "https://api.example.com/errors/out-of-stock",
  "title": "Out of stock",
  "status": 409,
  "detail": "Only 2 items of product 42 are available.",
  "instance": "/orders"
}
```

You can return this shape with a custom exception and handler:

```python
from fastapi import Request
from fastapi.responses import JSONResponse


class OutOfStock(Exception):
    def __init__(self, product_id: int, available: int):
        self.product_id, self.available = product_id, available


@app.exception_handler(OutOfStock)
def out_of_stock_handler(request: Request, exc: OutOfStock):
    return JSONResponse(
        status_code=409,
        media_type="application/problem+json",
        content={
            "type": "https://api.example.com/errors/out-of-stock",
            "title": "Out of stock",
            "status": 409,
            "detail": f"Only {exc.available} items of product {exc.product_id} are available.",
            "instance": str(request.url.path),
        },
    )
```

Whatever format you choose: be consistent, include a machine-readable code or type, and **never** include stack traces, SQL or secrets in error responses. Log details on the server instead.

## Unexpected errors

If your code raises an unhandled exception, the client gets **500 Internal Server Error** with a generic body, and the traceback goes to the server log. That's the right behaviour; your job is to make sure expected situations (not found, conflict, forbidden) have explicit 4xx responses rather than ending up as 500s.

## Common mistakes

- **Returning database objects directly** without a response model, leaking internal fields.
- **Returning `None` with 200** for missing items instead of 404.
- **Exposing exception messages** from libraries to clients.
- **Different error formats** in different endpoints.

## Try it

1. Add `PUT /items/{item_id}` that replaces an item (404 if missing) and returns it with the public model.
2. Creating an item with a name that already exists should return 409 with a clear message. Write the check.

Possible answers: 1. `@app.put("/items/{item_id}", response_model=ItemPublic)` taking `item: ItemCreate`; if `item_id not in items`, raise 404; otherwise `items[item_id] = {"id": item_id, **item.model_dump()}` and return it. 2. At the start of `create_item`: `if any(i["name"].lower() == item.name.lower() for i in items.values()): raise HTTPException(status_code=409, detail="An item with this name already exists")`.

## Summary

- Set success codes with `status_code`; raise `HTTPException` for 4xx errors.
- Response models validate, filter and document output: a safety net against leaks.
- Choose one error format (such as RFC 9457 problem details) and use it everywhere.
- Unhandled exceptions become 500s: handle expected cases explicitly and never expose internals.

## Key terms

- **Response model:** A model that defines and filters what an endpoint returns.
- **HTTPException:** FastAPI's way to return an error status from a handler.
- **Exception handler:** A function that turns a specific exception into a response.
- **Problem details:** A standard JSON format for API errors (RFC 9457).
