---
title: Your first FastAPI app
module: 1
position: 3
minutes: 30
objectives:
  - Set up a project with a virtual environment and FastAPI
  - Write and run a minimal FastAPI application
  - Explore the automatic interactive documentation
  - Understand how decorators map paths to functions
skills: [fastapi-development]
sources:
  - title: "FastAPI: First steps"
    url: https://fastapi.tiangolo.com/tutorial/first-steps/
  - title: "FastAPI: FastAPI CLI"
    url: https://fastapi.tiangolo.com/fastapi-cli/
  - title: "Python documentation: venv"
    url: https://docs.python.org/3/library/venv.html
---

## Why this matters

FastAPI is one of the most popular Python web frameworks for APIs: it's fast to write, fast to run, validates input from your type hints and documents itself. Getting a first endpoint running, and seeing the documentation it generates, shows why.

## Setting up

Create a project folder with a **virtual environment**, so the project's packages don't mix with others:

```bash
mkdir shop-api && cd shop-api
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install "fastapi[standard]"
pip freeze > requirements.txt      # record exact versions
```

`fastapi[standard]` installs FastAPI plus the Uvicorn server, the `fastapi` command-line tool and other common extras.

## Hello, API

Create `main.py`:

```python
from fastapi import FastAPI

app = FastAPI(title="Shop API", version="0.1.0")


@app.get("/")
def root():
    return {"message": "Hello from FastAPI"}


@app.get("/health")
def health():
    return {"status": "ok"}
```

Run it in development mode (auto-reloads when you save):

```bash
fastapi dev main.py
```

It serves on `http://127.0.0.1:8000`. Try it:

```bash
curl -i http://127.0.0.1:8000/health
```

```text
HTTP/1.1 200 OK
content-type: application/json
...

{"status":"ok"}
```

(Headers shortened.) For production you'd run `fastapi run main.py`, or Uvicorn directly: `uvicorn main:app --host 0.0.0.0 --port 8000` (lesson 6.1).

## How it works

- `app = FastAPI()` creates the application.
- `@app.get("/health")` is a **decorator**: it registers the function below as the handler for `GET /health`. There are matching `@app.post`, `@app.put`, `@app.patch` and `@app.delete`.
- The function's return value (a dictionary, a list, a Pydantic model) is converted to JSON automatically, with status 200 by default.
- A request for an unknown path returns **404** with `{"detail": "Not Found"}`; a known path with the wrong method returns **405 Method Not Allowed**.

## The documentation for free

Open `http://127.0.0.1:8000/docs`: FastAPI generates **interactive documentation** (Swagger UI) listing every endpoint. Click an endpoint, then "Try it out" and "Execute" to call it from the browser. `http://127.0.0.1:8000/redoc` shows the same API in another layout, and `http://127.0.0.1:8000/openapi.json` is the machine-readable **OpenAPI** description that both are built from. Client code generators and API tools can read it too (lesson 5.3).

## Under the hood

FastAPI is built on **Starlette** (the web layer, handling requests, routing and responses) and **Pydantic** (data validation, module 2). It implements **ASGI**, the asynchronous Python server interface, and Uvicorn is the ASGI server that listens on the network and passes requests to your app.

## Common mistakes

- **Forgetting to activate the virtual environment**, so `fastapi` isn't found.
- **Naming your file `fastapi.py`**, which hides the real package from Python's imports.
- **Two functions with the same path and method**: only the first registered one is used.
- **Running the dev server in production**: use `fastapi run` or Uvicorn with proper settings.

## Try it

1. Add `GET /time` that returns the current UTC time as ISO text (hint: `datetime.now(timezone.utc).isoformat()`).
2. Call `POST /health` with curl. What status code do you get, and why?

Possible answers: 1. `from datetime import datetime, timezone` and `@app.get("/time")` returning `{"utc": datetime.now(timezone.utc).isoformat()}`. 2. `405 Method Not Allowed`: the path exists, but only for GET.

## Summary

- Use a virtual environment and `pip install "fastapi[standard]"`.
- Decorators like `@app.get("/path")` map methods and paths to functions; return values become JSON.
- `fastapi dev` runs a reloading development server; `/docs` and `/redoc` show live documentation from `/openapi.json`.
- FastAPI builds on Starlette and Pydantic, served by Uvicorn via ASGI.

## Key terms

- **Virtual environment:** An isolated set of Python packages for one project.
- **Decorator:** A function that wraps or registers another function (`@app.get`).
- **Path operation:** FastAPI's name for a method + path handled by a function.
- **OpenAPI:** A standard, machine-readable description of an HTTP API.
- **ASGI:** The asynchronous server gateway interface for Python web apps.
