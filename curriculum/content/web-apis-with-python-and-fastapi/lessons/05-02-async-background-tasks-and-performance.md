---
title: "Async, background tasks and performance"
module: 5
position: 2
minutes: 30
objectives:
  - Choose between def and async def endpoints
  - Avoid blocking the event loop
  - Run work after the response with background tasks and job queues
  - Find and fix common API performance problems
skills: [fastapi-development]
sources:
  - title: "FastAPI: Concurrency and async / await"
    url: https://fastapi.tiangolo.com/async/
  - title: "FastAPI: Background tasks"
    url: https://fastapi.tiangolo.com/tutorial/background-tasks/
  - title: "Python documentation: asyncio"
    url: https://docs.python.org/3/library/asyncio.html
---

## Why this matters

An API spends most of its time **waiting**: for the database, for another API, for the disk. FastAPI can handle many requests during those waits, but only if you use `async` correctly. Mistakes here are invisible in development and painful under load: one blocking call in an `async` endpoint can freeze every request on that server process.

## def or async def

FastAPI accepts both:

```python
import asyncio
import time
import httpx
from fastapi import FastAPI

app = FastAPI()


@app.get("/sync")
def sync_endpoint():
    time.sleep(1)                     # blocking, but FastAPI runs def endpoints in a thread pool
    return {"ok": True}


@app.get("/async")
async def async_endpoint():
    await asyncio.sleep(1)            # non-blocking: the event loop serves others meanwhile
    return {"ok": True}


@app.get("/weather")
async def weather():
    async with httpx.AsyncClient(timeout=5) as client:
        r = await client.get("https://api.example.com/weather?city=Moscow")
    return r.json()
```

The rules:

- **`async def`** runs on the **event loop**. Use it when everything slow inside is awaited with async libraries (`httpx.AsyncClient`, async database drivers).
- **Plain `def`** is run in a **thread pool**, so blocking libraries (most database drivers, `requests`, file I/O) are fine there.
- **Never call blocking code inside `async def`** (`time.sleep`, `requests.get`, a synchronous database query, heavy CPU work): it blocks the loop and every other request waits.

If unsure, use `def`: it's always safe. The SQLModel code in this course uses synchronous sessions with `def` endpoints, which is perfectly fine for most APIs.

## CPU-heavy work

Async helps with **waiting**, not with **computing**. Resizing images, generating PDFs or running models in the request blocks a worker either way. Move it to a background job or a separate worker process, and run several server processes (lesson 6.1).

## Background tasks

Some work can happen **after** the response, so the client doesn't wait:

```python
from fastapi import BackgroundTasks


def send_welcome_email(email: str):
    ...                                # call the email provider's API


@app.post("/users", status_code=201)
def register(user: UserCreate, background_tasks: BackgroundTasks):
    new_user = create_user(user)       # save to the database
    background_tasks.add_task(send_welcome_email, new_user.email)
    return new_user
```

`BackgroundTasks` runs in the same process after the response is sent. It's good for small, quick, non-critical tasks. For important or long work (payments, reports, many emails), use a **job queue** with separate workers (Celery, RQ, Dramatiq, arq) backed by Redis or a message broker: jobs survive restarts, can be retried and scaled independently.

## Performance basics

Most slow APIs are slow for a few reasons:

- **N+1 queries:** loading 50 orders, then running a separate query for each order's items (51 queries). Load related data with joins or `selectinload`.
- **Missing indexes** on columns used in `WHERE`, `JOIN` and `ORDER BY` (SQL course).
- **No pagination** or huge responses.
- **Slow external calls without timeouts** (lesson 6.2).
- **Repeated work:** cache results that rarely change (in memory for one process, Redis for several), or use HTTP caching headers.

Measure before optimising: log request durations, use a profiler, and run a load test (Locust, k6) against a test environment.

## Common mistakes

- **`requests.get()` or `time.sleep()` inside `async def`.**
- **CPU-heavy work in request handlers.**
- **Critical work in `BackgroundTasks`**, lost if the process restarts.
- **Optimising without measuring.**

## Try it

1. An `async def` endpoint calls `requests.get(url)` to a slow service (2 s). What happens to other requests on that worker, and what are two fixes?
2. Which would you use: `BackgroundTasks` or a job queue? (a) Log an analytics event. (b) Generate and email a 200-page monthly report.

Possible answers: 1. The event loop is blocked for 2 s, so all other requests on that worker wait. Fix: use `httpx.AsyncClient` with `await`, or make the endpoint a plain `def` so FastAPI runs it in the thread pool. 2. (a) `BackgroundTasks` (small, non-critical). (b) A job queue with a worker: long, important, needs retries and shouldn't tie up the API.

## Summary

- `async def` for awaited, non-blocking I/O; `def` for blocking libraries (run in a thread pool).
- Never block the event loop; move CPU-heavy work out of requests.
- `BackgroundTasks` for small after-response work; job queues for important or long jobs.
- Fix N+1 queries, add indexes, paginate, set timeouts, cache, and measure.

## Key terms

- **Event loop:** The scheduler that runs async code, switching tasks while they wait.
- **Blocking call:** A call that stops the thread until it finishes.
- **Background task:** Work run after the response is sent.
- **Job queue:** A system that stores jobs for separate workers to process.
- **N+1 query problem:** Running one query per item instead of one query for all.
