---
title: What web APIs are
module: 1
position: 1
minutes: 20
preview: true
objectives:
  - Explain what an API is and why applications use them
  - Describe the client–server model of web APIs
  - Read and write JSON
  - Compare REST, GraphQL and RPC styles
skills: [http-api-design]
sources:
  - title: "MDN: An overview of HTTP"
    url: https://developer.mozilla.org/en-US/docs/Web/HTTP/Guides/Overview
  - title: "JSON specification (RFC 8259)"
    url: https://www.rfc-editor.org/rfc/rfc8259
---

## Why this matters

When a phone app shows your bank balance, a website loads products as you scroll, or a shop asks a payment provider to charge a card, they're calling **web APIs**. Almost every modern application is a set of clients and services talking through APIs. Back-end developers spend much of their time designing, building and maintaining them.

## What an API is

An **API** (application programming interface) is a contract that lets one program use another: what you can ask for, how to ask, and what you get back. A **web API** does this over HTTP:

```text
Client (mobile app, browser, another server)
   │  HTTP request:  GET https://api.example.com/products/42
   ▼
Server (your API)  →  checks the request, reads the database
   │  HTTP response: 200 OK  {"id": 42, "name": "Desk lamp", "price": 29.90}
   ▼
Client shows the product
```

The client doesn't need to know how the server stores data or what language it's written in: only the contract.

## JSON

Most web APIs exchange **JSON** (JavaScript Object Notation): text with objects (`{}`), arrays (`[]`), strings, numbers, `true`/`false` and `null`.

```json
{
  "id": 42,
  "name": "Desk lamp",
  "price": 29.90,
  "tags": ["lighting", "office"],
  "in_stock": true,
  "discount": null
}
```

In Python, `json.loads()` turns JSON text into dictionaries and lists, and `json.dumps()` does the reverse. FastAPI does both for you.

## API styles

| Style | Idea | Example |
| --- | --- | --- |
| **REST** | Resources with URLs, manipulated with HTTP methods | `GET /orders/17`, `POST /orders` |
| **GraphQL** | One endpoint; the client sends a query describing exactly the fields it wants | `POST /graphql` with `{ order(id: 17) { total items { name } } }` |
| **RPC** (gRPC, JSON-RPC) | Call named procedures | `CreateOrder(...)`; gRPC uses binary Protocol Buffers over HTTP/2 |
| **Webhooks** | The server calls *you* when something happens | A payment provider posts "payment succeeded" to your URL |

This course focuses on **REST-style JSON APIs**, the most common kind, built with **FastAPI**, a modern Python framework that uses type hints to validate data and generate documentation automatically.

## Public, partner and private APIs

- **Private (internal):** your own front end or services use them.
- **Partner:** shared with specific companies.
- **Public:** anyone can sign up (weather, maps, payments). These need careful versioning, documentation and security.

Either way, an API is a promise. Once clients depend on it, changing it carelessly breaks them (lesson 5.3).

## Common mistakes

- **Designing the API around the database tables** instead of what clients need.
- **Inconsistent naming and formats** across endpoints.
- **Treating "internal" APIs as safe** without authentication.

## Try it

Open a public, key-free API in your browser, for example `https://api.github.com/repos/python/cpython`. Identify three fields in the JSON response and their types.

Possible answer: for example `"full_name": "python/cpython"` (string), `"stargazers_count"` (number), `"fork": false` (boolean), `"license"` (an object).

## Summary

- An API is a contract between programs; web APIs work over HTTP.
- Clients send requests; servers return responses, usually in JSON.
- REST, GraphQL, RPC and webhooks are common styles; this course builds REST APIs with FastAPI.
- APIs are promises to clients: design and change them carefully.

## Key terms

- **API:** A defined way for programs to interact.
- **Client / server:** The program making requests / the program answering them.
- **Endpoint:** A URL and method that performs one operation.
- **JSON:** A text format for structured data.
- **REST:** An API style based on resources and HTTP methods.
