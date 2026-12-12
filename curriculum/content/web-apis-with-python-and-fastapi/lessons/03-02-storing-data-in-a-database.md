---
title: Storing data in a database
module: 3
position: 2
minutes: 35
objectives:
  - Define database tables with SQLModel
  - Open a database session per request with a dependency
  - Implement create, read, update, delete and list endpoints
  - Move from SQLite to PostgreSQL and manage schema changes
skills: [fastapi-development]
sources:
  - title: "FastAPI: SQL (relational) databases"
    url: https://fastapi.tiangolo.com/tutorial/sql-databases/
  - title: "SQLModel documentation"
    url: https://sqlmodel.tiangolo.com/
  - title: "Alembic documentation"
    url: https://alembic.sqlalchemy.org/
---

## Why this matters

So far data has lived in a Python dictionary and vanished on every restart. Real APIs store data in a database. **SQLModel**, by FastAPI's author, combines Pydantic models with SQLAlchemy (Python's most widely used database toolkit), so one class can describe both a table and a validated model.

## Install

```bash
pip install sqlmodel
```

## Models and the engine

```python
# main.py
from contextlib import asynccontextmanager
from typing import Annotated

from fastapi import Depends, FastAPI, HTTPException, Query
from sqlmodel import Field, Session, SQLModel, create_engine, select


class ItemBase(SQLModel):
    name: str = Field(index=True, min_length=1, max_length=100)
    price: float = Field(gt=0)


class Item(ItemBase, table=True):               # a database table
    id: int | None = Field(default=None, primary_key=True)


class ItemCreate(ItemBase):                     # input (validated)
    pass


class ItemPublic(ItemBase):                     # output
    id: int


class ItemUpdate(SQLModel):                     # partial update
    name: str | None = Field(default=None, min_length=1, max_length=100)
    price: float | None = Field(default=None, gt=0)


engine = create_engine("sqlite:///shop.db", connect_args={"check_same_thread": False})


def get_session():
    with Session(engine) as session:
        yield session


SessionDep = Annotated[Session, Depends(get_session)]


@asynccontextmanager
async def lifespan(app: FastAPI):
    SQLModel.metadata.create_all(engine)        # create tables at start-up (fine for learning)
    yield


app = FastAPI(lifespan=lifespan)
```

- `table=True` makes `Item` a table; the other classes are plain validated models. (Validation constraints are checked on the non-table models such as `ItemCreate`, which is why input goes through them.)
- `get_session` is a **dependency** (lesson 3.3): FastAPI calls it for each request, gives the endpoint a session, and closes it afterwards.
- `check_same_thread=False` is needed only for SQLite with FastAPI.

## CRUD endpoints

```python
@app.post("/items", response_model=ItemPublic, status_code=201)
def create_item(item: ItemCreate, session: SessionDep):
    db_item = Item.model_validate(item)
    session.add(db_item)
    session.commit()
    session.refresh(db_item)                    # load the generated id
    return db_item


@app.get("/items", response_model=list[ItemPublic])
def list_items(
    session: SessionDep,
    offset: int = 0,
    limit: Annotated[int, Query(ge=1, le=100)] = 20,
):
    return session.exec(select(Item).order_by(Item.id).offset(offset).limit(limit)).all()


@app.get("/items/{item_id}", response_model=ItemPublic)
def get_item(item_id: int, session: SessionDep):
    item = session.get(Item, item_id)
    if not item:
        raise HTTPException(status_code=404, detail="Item not found")
    return item


@app.patch("/items/{item_id}", response_model=ItemPublic)
def update_item(item_id: int, changes: ItemUpdate, session: SessionDep):
    item = session.get(Item, item_id)
    if not item:
        raise HTTPException(status_code=404, detail="Item not found")
    item.sqlmodel_update(changes.model_dump(exclude_unset=True))
    session.add(item)
    session.commit()
    session.refresh(item)
    return item


@app.delete("/items/{item_id}", status_code=204)
def delete_item(item_id: int, session: SessionDep):
    item = session.get(Item, item_id)
    if not item:
        raise HTTPException(status_code=404, detail="Item not found")
    session.delete(item)
    session.commit()
```

Restart the server: the data is still there, in `shop.db`.

`select(Item).where(Item.price < 50)` filters; the query builder creates parameterised SQL, so user values can't inject SQL. If you ever write raw SQL, always use parameters (SQL course), never string formatting.

## PostgreSQL and configuration

For production, use PostgreSQL (or another server database) and read the connection string from the environment:

```python
import os
DATABASE_URL = os.environ.get("DATABASE_URL", "sqlite:///shop.db")
engine = create_engine(DATABASE_URL)
```

with, for example, `DATABASE_URL=postgresql+psycopg://shop:secret@db:5432/shop` (install `psycopg[binary]`). The code stays the same.

## Schema changes: migrations

`create_all()` creates missing tables but never changes existing ones. When you add a column in a real project, use **migrations** with **Alembic**: versioned scripts (`alembic revision --autogenerate -m "add stock"` then `alembic upgrade head`) that change the schema step by step, in development, testing and production alike, and are committed to Git.

## Common mistakes

- **Creating a new engine per request** (slow; create one at start-up).
- **Forgetting `commit()`**, so changes disappear.
- **Returning table objects without a response model.**
- **Using `create_all()` for production schema changes** instead of migrations.
- **Hard-coded database passwords** in code.

## Try it

1. Add a `stock: int = Field(default=0, ge=0)` field and an endpoint `GET /items/low-stock` that lists items with stock below 5. Where must the route be declared relative to `/items/{item_id}`?
2. Why does `update_item` use `exclude_unset=True`?

Possible answers: 1. Add `stock` to `ItemBase` (and to `ItemUpdate` as optional); `select(Item).where(Item.stock < 5)`. Declare `/items/low-stock` **before** `/items/{item_id}`, or "low-stock" is parsed as an ID (lesson 2.1). With an existing `shop.db`, delete it or add a migration, because `create_all()` won't add the column. 2. So only fields the client sent are changed; without it, missing fields would be set to `None`.

## Summary

- SQLModel classes with `table=True` define tables; separate create, update and public models handle validation and output.
- A session dependency opens and closes a database session per request.
- `session.add/commit/refresh`, `session.get`, `session.exec(select(...))` and `session.delete` implement CRUD.
- Configure the database URL from the environment; use Alembic migrations for schema changes.

## Key terms

- **ORM:** Object-relational mapper, mapping classes to tables.
- **Session:** A unit of work with the database.
- **Engine:** The object that manages database connections.
- **Migration:** A versioned script that changes the database schema.
- **Connection string:** A URL with database type, host, credentials and name.
