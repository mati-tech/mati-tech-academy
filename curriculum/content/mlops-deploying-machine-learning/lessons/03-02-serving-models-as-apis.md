---
title: Serving models as APIs
module: 3
position: 2
minutes: 40
objectives:
  - Build a prediction API
  - Validate inputs and outputs
  - Measure latency and throughput
skills: [ml-model-deployment]
sources:
  - title: "Starlette documentation"
    url: https://www.starlette.io/
  - title: "FastAPI documentation"
    url: https://fastapi.tiangolo.com/
  - title: "Pydantic documentation"
    url: https://docs.pydantic.dev/latest/
---

## Why this matters

Most models deliver value through an API: a checkout calls a fraud model, a CRM calls a churn model, an app calls a recommender. The API is a contract with other teams, so it must be predictable (validated inputs, clear errors, versioned responses), fast enough for its callers, observable, and safe under load. A model with great accuracy that times out, crashes on a missing field or silently accepts nonsense is a production problem.

## Designing the API

- `POST /v1/predict` taking a JSON object (or a batch) with **validated fields** (types, ranges, required).
- The response includes the prediction, probability if useful, **model version** and a request ID for tracing.
- `GET /health` (process alive) and `GET /ready` (model loaded) for orchestrators like Kubernetes.
- Errors: 422 for invalid input with a useful message, 503 when not ready; never a 500 with a stack trace.
- Load the model **once at start-up**, not per request.

## A tested prediction service

The example builds a small service with Starlette and Pydantic (FastAPI combines both in one framework), tests it with Starlette's test client, and measures latency:

```python
import time, statistics, uuid
import numpy as np, pandas as pd
from pydantic import BaseModel, Field, ValidationError
from starlette.applications import Starlette
from starlette.responses import JSONResponse
from starlette.routing import Route
from starlette.testclient import TestClient
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
rng = np.random.default_rng(4)
X = pd.DataFrame({"tenure": rng.integers(1, 72, 2000), "fee": rng.normal(30, 8, 2000), "calls": rng.poisson(1.5, 2000)})
y = ((X.calls > 2) ^ (rng.random(2000) < 0.2)).astype(int)
MODEL = make_pipeline(StandardScaler(), LogisticRegression()).fit(X, y)          # loaded once at start-up
MODEL_VERSION = "churn-3.1.0"

class Customer(BaseModel):
    tenure: int = Field(ge=0, le=600)
    fee: float = Field(ge=0, le=1000)
    calls: int = Field(ge=0, le=100)
async def predict(request):
    try:
        c = Customer.model_validate(await request.json())
    except ValidationError as e:
        return JSONResponse({"error": "invalid input", "details": [f"{'.'.join(map(str, d['loc']))}: {d['msg']}" for d in e.errors()]}, 422)
    p = float(MODEL.predict_proba(pd.DataFrame([c.model_dump()]))[0, 1])
    return JSONResponse({"churn_probability": round(p, 3), "model_version": MODEL_VERSION, "request_id": uuid.uuid4().hex[:12]})
async def health(request): return JSONResponse({"status": "ok"})
app = Starlette(routes=[Route("/v1/predict", predict, methods=["POST"]), Route("/health", health)])

client = TestClient(app)
print(client.post("/v1/predict", json={"tenure": 4, "fee": 45.0, "calls": 5}).json())
bad = client.post("/v1/predict", json={"tenure": -3, "fee": "cheap"})
print(bad.status_code, bad.json())
times = []
for _ in range(300):
    t = time.perf_counter(); client.post("/v1/predict", json={"tenure": 20, "fee": 30.0, "calls": 1}); times.append((time.perf_counter() - t) * 1000)
q = statistics.quantiles(times, n=100)
print(f"latency over 300 requests (in-process): p50 {q[49]:.1f} ms, p95 {q[94]:.1f} ms, p99 {q[98]:.1f} ms")
```

```text
{'churn_probability': 0.856, 'model_version': 'churn-3.1.0', 'request_id': '42e31acc5eec'}
422 {'error': 'invalid input', 'details': ['tenure: Input should be greater than or equal to 0', 'fee: Input should be a valid number, unable to parse string as a number', 'calls: Field required']}
latency over 300 requests (in-process): p50 2.4 ms, p95 3.0 ms, p99 3.9 ms
```

Valid requests get a probability, the model version and a request ID; invalid ones get a 422 listing every problem (a negative tenure, a non-numeric fee, a missing field) instead of a crash or a nonsense prediction. Latency is measured as percentiles because callers care about the slow requests too. Most of these milliseconds are the framework and pandas overhead for a single row, not the model itself: building a NumPy array directly, batching requests, or using ONNX Runtime can cut it substantially (lesson 6.2).

## Running in production

Run with an ASGI server (uvicorn, gunicorn with uvicorn workers) behind a load balancer; use several replicas and autoscaling; set timeouts; log request IDs, model version, latency and (carefully) inputs and outputs for monitoring (lesson 4.1); protect the API with authentication and rate limits. Managed options include SageMaker endpoints, Vertex AI endpoints, Azure ML online endpoints, and model servers such as BentoML, KServe, Seldon, Triton or Ray Serve.

## Common mistakes

- **Loading the model per request.**
- **No input validation**, so garbage produces confident predictions.
- **Leaking stack traces** in error responses.
- **Measuring only average latency.**
- **No model version in responses**, making debugging impossible.

## Try it

A caller says some predictions "look wrong" since Tuesday. What in your API design helps you investigate, and what would you add?

Possible answer: the model version in each response shows whether Tuesday's deployment changed the model; request IDs let you find the exact logged inputs and outputs for the cases they report; validation errors and logs show whether the caller started sending different values (units, missing fields). Add: logging of input feature summaries for drift checks, a dashboard of prediction distributions by model version, and a contract test shared with the caller.

## Summary

- A prediction API is a contract: validated inputs, clear errors, model version and request IDs in responses, health and readiness endpoints.
- Load models once, test the service automatically, and measure latency percentiles.
- Run behind load balancers with replicas, timeouts, authentication and observability, or use a managed model server.

## Key terms

- **Prediction API:** An HTTP endpoint returning model predictions.
- **Input validation:** Checking request data against a schema.
- **Readiness probe:** An endpoint telling the orchestrator the service can take traffic.
- **Latency percentile:** The response time below which a given share of requests fall.
- **ASGI server:** A server running asynchronous Python web apps (uvicorn).
