---
title: Why databases?
module: 1
position: 1
minutes: 20
objectives:
  - Explain what a database and a database management system (DBMS) are
  - Compare a database with spreadsheets and plain files for storing data
  - Describe the relational model and where SQL fits in
  - Recognise other kinds of databases and when they're used
skills: [relational-modeling]
sources:
  - title: "PostgreSQL documentation: Tutorial, Concepts"
    url: https://www.postgresql.org/docs/current/tutorial-concepts.html
  - title: "PostgreSQL documentation: What is PostgreSQL?"
    url: https://www.postgresql.org/docs/current/intro-whatis.html
  - title: "Wikipedia: Relational model"
    url: https://en.wikipedia.org/wiki/Relational_model
---

## Why this matters

Almost every app you use is a friendly screen in front of a database. Your bank balance, your messages, the courses on this site, the stock of a shop: all of it is rows in tables, read and changed by SQL queries. Learning how databases work, and how to talk to them, is one of the most useful and long-lasting skills in IT. SQL has been around since the 1970s and is still everywhere.

## What a database is

A **database** is an organised collection of data, stored so it can be searched and changed reliably. The software that manages it is a **database management system (DBMS)**. Examples: **PostgreSQL** (which we use in this course), MySQL, SQLite, Microsoft SQL Server and Oracle.

The DBMS does the hard work for you:

- stores data safely on disk and survives crashes and power cuts;
- lets many people and programs read and write **at the same time** without corrupting anything;
- **checks rules** so invalid data can't get in (no order for a customer that doesn't exist, no negative prices);
- finds what you ask for **quickly**, even among millions of rows;
- controls **who** may see or change what.

## Why not just a spreadsheet?

Spreadsheets are great for small, personal data. Imagine a small online bookshop that keeps everything in one sheet:

| Order | Date | Customer | Email | Book | Price |
| --- | --- | --- | --- | --- | --- |
| 1 | 2026-03-01 | Aigerim Bekova | aigerim@example.com | Pride and Prejudice | 9.99 |
| 2 | 2026-03-04 | Tom Fischer | tom@example.com | War and Peace | 15.00 |
| 3 | 2026-04-10 | Aigerim Bekova | aigerim@exmaple.com | Frankenstein | 8.99 |

Problems appear quickly:

- **Repeated data:** Aigerim's name and email are typed again on every order. Did you spot the typo in order 3? Which email is right?
- **No rules:** nothing stops someone typing "free" in the price column, or leaving the customer empty.
- **Many users:** two staff editing the same file at once can overwrite each other's changes.
- **Scale and questions:** "Which customers in Almaty spent more than 50 last month?" gets painful with tens of thousands of rows and several sheets.

A database fixes this by splitting the data into **separate tables** (customers, books, orders) connected by **keys**, storing each fact **once**, and enforcing rules on every change. You'll build exactly this bookshop in the next lessons.

## The relational model

Most business databases are **relational**, an idea published by Edgar F. Codd at IBM in 1970:

- data lives in **tables** (formally "relations") made of **rows** and **columns**;
- each row is identified by a **key**;
- tables are linked by storing the key of a row in another table (a customer's ID in each of their orders).

You ask questions in **SQL** (Structured Query Language, often said "sequel" or "S-Q-L"). SQL is **declarative**: you describe *what* you want, and the DBMS works out *how* to get it.

```sql
SELECT name, city
FROM customers
WHERE city = 'Almaty';
```

This reads almost like English: "select the name and city from customers where the city is Almaty". You'll run this exact query soon.

## Other kinds of databases

Relational databases aren't the only kind. "NoSQL" databases trade some relational features for other strengths:

| Kind | Stores data as | Typical use | Examples |
| --- | --- | --- | --- |
| Document | JSON-like documents | Flexible app data, catalogues | MongoDB |
| Key-value | A key and its value | Caches, sessions | Redis, Valkey |
| Wide-column | Rows with many flexible columns | Huge write-heavy workloads | Cassandra |
| Graph | Nodes and relationships | Social networks, recommendations | Neo4j |

Relational databases remain the default choice for most applications, and PostgreSQL itself can store JSON documents too. Start with relational: the ideas carry over.

## Try it

1. List three apps you used today. For each, name two tables you think its database has (for example a music app: `songs`, `playlists`).
2. Look at the spreadsheet above. Which pieces of information are repeated? Into which separate tables would you split it?

## Summary

- A database is organised data; a DBMS (like PostgreSQL) stores it safely, enforces rules, handles many users and answers questions fast.
- Spreadsheets break down with repeated data, missing rules, many users and complex questions.
- Relational databases store data in linked tables; SQL is the declarative language to query them.
- NoSQL databases (document, key-value, wide-column, graph) suit particular needs; relational is the usual default.

## Key terms

- **Database:** An organised collection of data stored for reliable searching and changing.
- **DBMS:** Software that manages databases, such as PostgreSQL or MySQL.
- **Relational model:** Storing data in tables of rows and columns linked by keys.
- **SQL:** Structured Query Language, the declarative language for relational databases.
- **NoSQL:** Databases that store data in other forms, such as documents, key-value pairs or graphs.
