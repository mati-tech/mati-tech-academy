---
title: Request bodies and validation with Pydantic
module: 2
position: 2
minutes: 35
objectives:
  - Define request body models with Pydantic
  - Add field constraints and custom validators
  - Read validation errors
  - Use separate models for input and output
skills: [fastapi-development]
sources:
  - title: "FastAPI: Request body"
    url: https://fastapi.tiangolo.com/tutorial/body/
  - title: "Pydantic: Models"
    url: https://docs.pydantic.dev/latest/concepts/models/
  - title: "Pydantic: Validators"
    url: https://docs.pydantic.dev/latest/concepts/validators/
---

## Why this matters

"Never trust input" is the first rule of back-end development. Every field a client sends could be missing, the wrong type, too long, negative or malicious. Pydantic lets you describe valid data once, as a class, and FastAPI uses it to reject bad requests, convert good ones, and document the format.

## A model

```python
from pydantic import BaseModel, Field, ValidationError, field_validator


class ItemCreate(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    price: float = Field(gt=0, description="Price in euros")
    quantity: int = Field(default=0, ge=0)
    tags: list[str] = []

    @field_validator("name")
    @classmethod
    def strip_name(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("name must not be blank")
        return value


item = ItemCreate(name="  Desk lamp ", price="29.90", tags=["office"])
print(item)
print(item.model_dump())

try:
    ItemCreate(name="", price=-5, quantity="many")
except ValidationError as e:
    for err in e.errors():
        print(err["loc"], "-", err["msg"])
```

Output (Pydantic 2):

```text
name='Desk lamp' price=29.9 quantity=0 tags=['office']
{'name': 'Desk lamp', 'price': 29.9, 'quantity': 0, 'tags': ['office']}
('name',) - String should have at least 1 character
('price',) - Input should be greater than 0
('quantity',) - Input should be a valid integer, unable to parse string as an integer
```

Notice:

- Pydantic **converts** compatible input (`"29.90"` → `29.9`) and **rejects** incompatible input with a clear message per field. All errors are reported at once.
- `Field(...)` adds constraints: `min_length`, `max_length`, `gt`, `ge`, `lt`, `le`, `pattern`.
- A `field_validator` runs custom checks or clean-up.
- Defaults (`quantity=0`, `tags=[]`) make fields optional; Pydantic safely copies mutable defaults for each instance.
- For prices in real shops, `Decimal` is better than `float` (Computer Architecture course, lesson 5.3).

Other useful types: `EmailStr` (needs the `email-validator` package), `HttpUrl`, `datetime`, `date`, `UUID`, nested models and `Literal["a", "b"]`.

## Using it in FastAPI

A parameter typed with a model is read from the **JSON body**:

```python
from fastapi import FastAPI

app = FastAPI()
items: dict[int, dict] = {}
next_id = 1


@app.post("/items", status_code=201)
def create_item(item: ItemCreate):
    global next_id
    record = {"id": next_id, **item.model_dump()}
    items[next_id] = record
    next_id += 1
    return record
```

```bash
curl -s -X POST http://127.0.0.1:8000/items -H "Content-Type: application/json" \
     -d '{"name": "Desk lamp", "price": 29.9}'
# {"id":1,"name":"Desk lamp","price":29.9,"quantity":0,"tags":[]}

curl -s -X POST http://127.0.0.1:8000/items -H "Content-Type: application/json" \
     -d '{"name": "Lamp", "price": -1}'
# 422: {"detail":[{"type":"greater_than","loc":["body","price"],"msg":"Input should be greater than 0",...}]}
```

In FastAPI's errors, `loc` starts with where the value came from: `body`, `query`, `path` or `header`. Clients can show the message next to the right form field.

## Separate input and output models

Use **different models** for what clients send and what you return:

```python
class ItemBase(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    price: float = Field(gt=0)


class ItemCreate(ItemBase):
    pass                                   # what clients may send


class ItemUpdate(BaseModel):               # PATCH: everything optional
    name: str | None = Field(default=None, min_length=1, max_length=100)
    price: float | None = Field(default=None, gt=0)


class ItemPublic(ItemBase):                # what clients receive
    id: int
```

Why: clients must not set the `id`, an `is_admin` flag or a `created_at`. For updates, `item.model_dump(exclude_unset=True)` returns only the fields the client actually sent. Lesson 2.3 uses `ItemPublic` as a **response model** so internal fields (like password hashes) can never leak.

By default Pydantic **ignores unknown fields**. Add `model_config = ConfigDict(extra="forbid")` to a model to reject them instead, which catches client typos.

## Common mistakes

- **Accepting `dict`** instead of a model: no validation, no documentation.
- **One model for everything**, letting clients set server-controlled fields (mass assignment, lesson 4.3).
- **Floats for money.**
- **Forgetting `exclude_unset=True`** in PATCH, overwriting fields with defaults.

## Try it

1. Write a `UserCreate` model with `email` (string containing `@`), `password` (at least 12 characters) and an optional `display_name` (at most 50).
2. What does `ItemUpdate(price=10).model_dump(exclude_unset=True)` return?

Possible answers: 1. `email: str = Field(pattern=r"^[^@\s]+@[^@\s]+$")` (or `EmailStr`), `password: str = Field(min_length=12)`, `display_name: str | None = Field(default=None, max_length=50)`. 2. `{'price': 10.0}`: only the field that was set.

## Summary

- Pydantic models describe valid data; FastAPI reads them from the JSON body.
- Field constraints and validators reject bad input with per-field errors (422 in FastAPI).
- Use separate models for create, update and public output.
- Decide whether to ignore or forbid unknown fields.

## Key terms

- **Request body:** Data sent in the body of a request, usually JSON.
- **Pydantic model:** A class describing and validating structured data.
- **Validator:** A function that checks or transforms a field.
- **Serialisation:** Converting objects to JSON-compatible data (`model_dump`).
- **Mass assignment:** A vulnerability where clients set fields they shouldn't.
