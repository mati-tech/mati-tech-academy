---
title: Entity-relationship diagrams
module: 4
position: 1
minutes: 30
objectives:
  - Identify entities, attributes and relationships in a set of requirements
  - Recognise one-to-one, one-to-many and many-to-many relationships and their cardinality
  - Read and draw an entity-relationship diagram in crow's foot notation
  - Turn a diagram into tables, using a junction table for many-to-many relationships
skills: [database-design]
sources:
  - title: "Wikipedia: Entity–relationship model"
    url: https://en.wikipedia.org/wiki/Entity%E2%80%93relationship_model
  - title: "PostgreSQL documentation: Constraints (foreign keys)"
    url: https://www.postgresql.org/docs/current/ddl-constraints.html#DDL-CONSTRAINTS-FK
  - title: "PostgreSQL documentation: Aggregate Functions (string_agg)"
    url: https://www.postgresql.org/docs/current/functions-aggregate.html
---

## Why this matters

So far you've used a database someone designed for you. Real projects start with a description ("we need to track books, customers and orders") and a blank page. Good design makes every later query simple; bad design causes duplicate data and painful workarounds for years. An **entity-relationship diagram (ERD)** is the sketch you draw before writing any `CREATE TABLE`: cheap to change, and easy to discuss with people who don't know SQL.

## Entities, attributes, relationships

Read the requirements and look for three things:

| Concept | What it is | How to spot it | Bookshop examples |
| --- | --- | --- | --- |
| **Entity** | A kind of thing you store data about. Becomes a **table** | Important nouns | Author, Book, Customer, Order |
| **Attribute** | A property of an entity. Becomes a **column** | "has a…", "with a…" | A book has a title and a price |
| **Relationship** | How entities are connected. Becomes a **foreign key** (or a table) | Verbs | An author *writes* books; a customer *places* orders |

Example requirements:

> The shop sells books. Each book has a title, a genre, a price and a stock count, and is written by one author. Customers, with a name, email and city, place orders. An order has a date and a status and contains one or more books, each with a quantity.

Nouns: shop, book, title, author, customer, order… "Shop" is the whole system, not an entity; "title" is an attribute of book. Verbs: *written by*, *place*, *contains*.

## Cardinality: how many?

For each relationship, ask "how many of B can one A have, and the other way round?"

| Type | Meaning | Example | How it becomes tables |
| --- | --- | --- | --- |
| One-to-many (1:N) | One A has many B; each B belongs to one A | An author writes many books | Foreign key in the "many" table: `books.author_id` |
| Many-to-many (M:N) | One A has many B, and one B has many A | An order contains many books; a book is in many orders | A **junction table** with two foreign keys: `order_items` |
| One-to-one (1:1) | One A has at most one B | A customer has one loyalty card | Foreign key with `UNIQUE`, or simply extra columns in the same table |

Also ask whether the relationship is **required** (every book *must* have an author: `NOT NULL`) or **optional** (a customer *may* have no orders yet).

> [!TIP]
> One-to-many is by far the most common relationship. If you find a many-to-many, it often hides an entity of its own: "an order contains books" becomes an **order item**, which has its own attributes (quantity, unit price).

## Crow's foot notation

ERDs are usually drawn as boxes (entities, with their attributes) joined by lines (relationships). In **crow's foot** notation, the ends of each line show cardinality:

| Line end | Meaning |
| --- | --- |
| A single bar (│) | Exactly one |
| A circle and a bar (○│) | Zero or one |
| A crow's foot (three prongs) with a bar | One or more |
| A crow's foot with a circle | Zero or more |

A text sketch of the bookshop, where `──<` means "one on the left, many on the right":

```text
 AUTHORS ──< BOOKS ──< ORDER_ITEMS >── ORDERS >── CUSTOMERS
 author_id   book_id   order_id        order_id   customer_id
 name        title     book_id         ordered_on name
 country     genre     quantity        status     email
             price     unit_price      customer_id city
             stock
             author_id
```

Read it as: one author has many books; one book appears in many order items; one order has many order items; one customer has many orders. The two one-to-many links around `order_items` together form the many-to-many between orders and books.

Tools for drawing ERDs include draw.io (diagrams.net), dbdiagram.io and pgAdmin's ERD tool, which can also draw a diagram from an existing database. Paper works too.

## From diagram to tables

The rules are mechanical:

1. Each **entity** becomes a table with a primary key.
2. Each **attribute** becomes a column with a suitable type and constraints.
3. Each **one-to-many** relationship becomes a foreign key column in the "many" table.
4. Each **many-to-many** relationship becomes a junction table whose primary key is the pair of foreign keys.

Let's add a new requirement: *a book can have several tags (classic, school reading…), and a tag can be on many books*. That's many-to-many, so it needs a junction table:

```sql
CREATE TABLE tags (
  tag_id integer PRIMARY KEY GENERATED ALWAYS AS IDENTITY,
  name   text NOT NULL UNIQUE
);

CREATE TABLE book_tags (
  book_id integer REFERENCES books (book_id) ON DELETE CASCADE,
  tag_id  integer REFERENCES tags (tag_id) ON DELETE CASCADE,
  PRIMARY KEY (book_id, tag_id)
);

INSERT INTO tags (name) VALUES ('classic'), ('russian'), ('school reading'), ('family');
INSERT INTO book_tags (book_id, tag_id) VALUES
  (1, 1), (1, 3), (3, 1), (3, 2), (4, 2), (4, 4),
  (5, 1), (5, 3), (9, 2), (10, 2), (10, 4);
```

Why not a `tags` column in `books` holding `'classic, russian'`? Because then you can't easily find all "russian" books, count books per tag, rename a tag, or stop typos like "russain". The junction table makes each fact one row.

Query through it with two joins. `string_agg` joins text values from a group into one:

```sql
SELECT b.title, string_agg(t.name, ', ' ORDER BY t.name) AS tags
FROM books b
JOIN book_tags bt ON bt.book_id = b.book_id
JOIN tags t       ON t.tag_id = bt.tag_id
GROUP BY b.book_id, b.title
ORDER BY b.title;
```

```text
         title          |          tags
------------------------+-------------------------
 Anna Karenina          | family, russian
 Crime and Punishment   | russian
 Pride and Prejudice    | classic, school reading
 The Brothers Karamazov | family, russian
 Things Fall Apart      | classic, school reading
 War and Peace          | classic, russian
```

## Common design mistakes

- **Storing lists in one column** (`'classic, russian'`): use a junction table.
- **Repeating columns** (`phone1`, `phone2`, `phone3`): use a separate table with one row per phone.
- **Storing what you can calculate**, like an order total next to its items: it can drift out of sync. Compute it with a query (or a view).
- **Using names as keys**: names change and repeat; use IDs.
- **Forgetting history**: if prices change, an order must remember the price paid. That's why `order_items` has its own `unit_price`.

## Try it

1. Draw an ERD (paper or draw.io) for a **school**: students, teachers, courses and classrooms. A teacher teaches several courses; a student takes many courses; each course meets in one classroom. Mark the cardinality of every relationship.
2. Which relationship in your school design needs a junction table? What attributes could it have (hint: a grade)?
3. Write the `CREATE TABLE` statements for your design.
4. In the bookshop, add a tag of your own to two books, then list all books with the tag "russian" using the junction table.

## Summary

- Entities become tables, attributes become columns, relationships become foreign keys or junction tables.
- Cardinality: one-to-many (foreign key in the "many" table), many-to-many (junction table), one-to-one (unique foreign key or same table).
- Crow's foot notation shows "one" with a bar and "many" with a crow's foot; a circle means optional.
- Avoid lists in columns, repeating columns, stored calculations and name keys.

## Key terms

- **Entity:** A kind of thing the database stores data about; becomes a table.
- **Attribute:** A property of an entity; becomes a column.
- **Relationship:** A connection between entities.
- **Cardinality:** How many instances of one entity can relate to another (one-to-one, one-to-many, many-to-many).
- **Junction table:** A table that links two tables in a many-to-many relationship.
- **ERD:** An entity-relationship diagram.
