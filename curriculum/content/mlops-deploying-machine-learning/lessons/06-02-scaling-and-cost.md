---
title: Scaling and cost
module: 6
position: 2
minutes: 40
objectives:
  - Optimise inference cost and latency
  - Scale training and serving
  - Estimate ML infrastructure costs
skills: [ml-model-deployment]
sources:
  - title: "ONNX Runtime: Performance tuning"
    url: https://onnxruntime.ai/docs/performance/
  - title: "NVIDIA Triton Inference Server: Dynamic batching"
    url: https://docs.nvidia.com/deeplearning/triton-inference-server/user-guide/docs/user_guide/batcher.html
  - title: "FinOps Foundation: FinOps for AI"
    url: https://www.finops.org/wg/finops-for-ai-overview/
---

## Why this matters

ML can get expensive quickly: GPU training runs, always-on endpoints sized for peak traffic, large models serving every request. At the same time, users expect fast responses. Knowing where time and money go, and the standard techniques to reduce both, lets you serve more predictions for less, and choose models whose accuracy gain is worth their cost.

## Where the time goes in serving

For small models, most latency is overhead, not maths: parsing JSON, building data frames, framework dispatch, network. For large models (deep learning, LLMs), compute dominates. Techniques:

- **Avoid per-request overhead**: convert inputs straight to arrays; keep models loaded; reuse connections.
- **Batching**: score many rows per call; **dynamic batching** groups concurrent requests for a few milliseconds (Triton, Ray Serve, TorchServe).
- **Faster runtimes**: ONNX Runtime, TensorRT, OpenVINO; compiled tree models (Treelite).
- **Smaller models**: quantisation (8-bit or 4-bit weights), distillation into a smaller model, pruning, fewer trees or features.
- **Caching**: repeated inputs (recommendations per user per day) can be precomputed.
- **Right hardware**: CPUs for most classical models; GPUs when throughput on large models justifies them.

## Measuring overhead and batching

The example measures the cost per prediction of the same model called through a pandas DataFrame row by row, through a NumPy array row by row, and in batches:

```python
import time, numpy as np, pandas as pd
from sklearn.ensemble import RandomForestClassifier
rng = np.random.default_rng(70)
X = rng.normal(size=(20000, 10)); y = (X[:, 0] + X[:, 1] > 0).astype(int)
model = RandomForestClassifier(n_estimators=100, max_depth=8, n_jobs=1, random_state=0).fit(X, y)
cols = [f"f{i}" for i in range(10)]
rows = X[:300]
def per_pred_us(fn, n):
    best = float("inf")
    for _ in range(3):
        t = time.perf_counter(); fn(); best = min(best, time.perf_counter() - t)
    return best / n * 1e6
results = {
    "pandas, one row per call": per_pred_us(lambda: [model.predict_proba(pd.DataFrame([r], columns=cols).values) for r in rows], len(rows)),
    "numpy, one row per call": per_pred_us(lambda: [model.predict_proba(r.reshape(1, -1)) for r in rows], len(rows)),
}
for b in (32, 256, 2048):
    batch = X[:b]
    results[f"numpy batch of {b}"] = per_pred_us(lambda: model.predict_proba(batch), b)
base = results["pandas, one row per call"]
for k, v in results.items(): print(f"{k:28} {v:9.1f} µs per prediction  ({base / v:5.1f}x faster than row-by-row pandas)")
```

```text
pandas, one row per call        4350.9 µs per prediction  (  1.0x faster than row-by-row pandas)
numpy, one row per call         3716.9 µs per prediction  (  1.2x faster than row-by-row pandas)
numpy batch of 32                118.4 µs per prediction  ( 36.8x faster than row-by-row pandas)
numpy batch of 256                18.9 µs per prediction  (230.6x faster than row-by-row pandas)
numpy batch of 2048                5.4 µs per prediction  (803.9x faster than row-by-row pandas)
```

Per prediction, batching is dramatically cheaper because the fixed cost of each call (input conversion, framework dispatch, tree traversal setup) is shared across many rows. That's why batch jobs (lesson 3.3) are so cheap and why serving systems add dynamic batching. Numbers vary by machine (this one is a small, shared cloud VM) but the shape is typical.

## Estimating cost

```python
import math
requests_per_day = 50_000_000
per_replica_rps = 150                                    # measured in a load test at acceptable p99
cost_per_replica_hour = 0.10                             # example price for a small CPU instance
shape = [0.3, 0.2, 0.15, 0.15, 0.2, 0.4, 0.8, 1.3, 1.6, 1.5, 1.4, 1.4,   # traffic by hour relative to average
         1.5, 1.4, 1.3, 1.3, 1.4, 1.6, 1.9, 2.0, 1.7, 1.2, 0.8, 0.5]
avg_rps = requests_per_day / 86400
hourly_rps = [avg_rps * f / (sum(shape) / 24) for f in shape]
peak_replicas = math.ceil(max(hourly_rps) * 1.2 / per_replica_rps)             # 20% headroom
fixed = peak_replicas * 24 * 30 * cost_per_replica_hour
auto = sum(max(2, math.ceil(r * 1.2 / per_replica_rps)) for r in hourly_rps) * 30 * cost_per_replica_hour
print(f"average {avg_rps:.0f} req/s, peak {max(hourly_rps):.0f} req/s -> {peak_replicas} replicas at peak")
print(f"sized for peak all month: {fixed:,.0f} per month; autoscaled by hour: {auto:,.0f} per month ({1 - auto / fixed:.0%} less)")
```

```text
average 579 req/s, peak 1068 req/s -> 9 replicas at peak
sized for peak all month: 648 per month; autoscaled by hour: 375 per month (42% less)
```

The inputs (prices, measured throughput, traffic shape) must come from your own load tests and provider price lists; the method is what matters: measure per-replica throughput at the required latency, size for peak, and use autoscaling (with a minimum for availability) so you don't pay for peak capacity all night. For training, track GPU-hours per experiment and stop runs early when they're clearly worse; spot or pre-emptible instances cut training costs if jobs checkpoint.

## Is the accuracy worth it?

Compare models on **value per cost**: a gradient-boosted model 0.5% more accurate than logistic regression may be worth it for fraud (large losses per miss) and not for an internal ranking. For LLM-based features, cost per request (tokens) is often the dominant factor; smaller models, caching and routing easy requests to cheaper models help.

## Common mistakes

- **Optimising the model** when overhead dominates.
- **Sizing for peak 24/7.**
- **GPUs for small classical models.**
- **No load test**, so capacity is guessed.
- **Choosing the most accurate model** regardless of cost.

## Try it

Your fraud API's p99 latency is 180 ms against a 50 ms target; profiling shows 70% of time in building a DataFrame and JSON parsing. What do you try first?

Possible answer: remove the overhead before touching the model: parse JSON into a fixed-order NumPy array directly (no DataFrame), use a faster JSON library, keep the model loaded and warm, and check the server's worker configuration. Then measure again; if still slow, consider ONNX Runtime for the model, fewer or shallower trees, and caching of customer-level features. Validate that predictions stay identical after each change.

## Summary

- For small models, overhead dominates latency; for large models, compute does. Measure before optimising.
- Batching, faster runtimes, smaller models, caching and the right hardware cut cost and latency.
- Estimate costs from measured throughput and traffic shape, autoscale, and compare models on value per cost.

## Key terms

- **Dynamic batching:** Grouping concurrent requests into one model call.
- **Quantisation:** Using lower-precision numbers for model weights.
- **Distillation:** Training a smaller model to imitate a larger one.
- **Autoscaling:** Automatically adjusting the number of replicas to load.
- **Throughput:** Predictions served per second.
