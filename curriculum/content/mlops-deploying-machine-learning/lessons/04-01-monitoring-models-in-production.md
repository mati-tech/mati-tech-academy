---
title: Monitoring models in production
module: 4
position: 1
minutes: 40
objectives:
  - Monitor service and model health
  - Log predictions responsibly
  - Set alerts on model metrics
skills: [ml-monitoring-governance]
sources:
  - title: "Google: Monitoring ML models in production (ML test score)"
    url: https://research.google/pubs/the-ml-test-score-a-rubric-for-ml-production-readiness-and-technical-debt-reduction/
  - title: "Evidently AI documentation"
    url: https://docs.evidentlyai.com/
  - title: "Prometheus: Histograms and summaries"
    url: https://prometheus.io/docs/practices/histograms/
---

## Why this matters

ML systems fail silently (lesson 1.1), so monitoring has to look beyond "is the server up?". It must watch the **inputs** (are they what the model expects?), the **outputs** (are prediction distributions stable?), the **outcomes** (once known, is the model still right?), and the **business** (is the model still helping?). Because true labels often arrive late (did the customer churn? was the transaction fraud?), the earliest warnings come from inputs and outputs.

## Layers of monitoring

| Layer | Examples | Tools |
|---|---|---|
| Service | Request rate, errors, latency percentiles, CPU/memory | Prometheus, Grafana, cloud monitoring |
| Data quality | Missing values, out-of-range inputs, schema violations, unknown categories | Validation at serving (lesson 2.1) |
| Prediction | Distribution of scores, share of positive decisions, per segment | Evidently, WhyLabs, Arize, custom dashboards |
| Performance | Accuracy, AUC, calibration once labels arrive | Joined prediction and outcome logs |
| Business | Conversion, losses prevented, complaints | Product analytics |

## Logging predictions responsibly

Log for each prediction: timestamp, request ID, model version, input features (or a privacy-safe subset/summary), output, and later the outcome joined by ID. Respect privacy: minimise personal data, pseudonymise identifiers, set retention periods, restrict access, and follow laws such as GDPR. Sampling (for example 10% of requests) is often enough for statistics.

## Daily monitoring report

The example simulates two weeks of prediction logs where, on day 9, an upstream change starts sending missing values for one feature (the service fills them with a default), and computes daily metrics with simple alert rules:

```python
import numpy as np, pandas as pd
rng = np.random.default_rng(12)
rows = []
for day in range(1, 15):
    n = 5000
    calls = rng.poisson(1.5, n).astype(float)
    if day >= 9: calls[rng.random(n) < 0.35] = np.nan                      # upstream bug from day 9
    filled = np.where(np.isnan(calls), 0, calls)                          # serving fills missing with 0
    score = 1 / (1 + np.exp(-(-2.2 + 0.9 * filled + rng.normal(0, 0.5, n))))
    latency = rng.gamma(2, 6, n) + (day == 12) * rng.gamma(2, 20, n)       # slow day 12
    rows.append({"day": day, "requests": n, "p95_ms": np.percentile(latency, 95), "missing_calls": np.isnan(calls).mean(),
                 "mean_score": score.mean(), "share_high": (score > 0.5).mean()})
log = pd.DataFrame(rows)
base = log[log.day <= 7]
alerts = []
for _, r in log.iterrows():
    if r.missing_calls > 0.05: alerts.append((int(r.day), f"data quality: {r.missing_calls:.0%} of 'calls' missing"))
    if abs(r.share_high - base.share_high.mean()) > 3 * base.share_high.std(): alerts.append((int(r.day), f"prediction drift: high-risk share {r.share_high:.1%} vs baseline {base.share_high.mean():.1%}"))
    if r.p95_ms > 2 * base.p95_ms.mean(): alerts.append((int(r.day), f"latency: p95 {r.p95_ms:.0f} ms"))
print(log.round(3).to_string(index=False))
first = {}
for day, msg in alerts: first.setdefault(msg.split(":")[0], (day, msg))
print("\nfirst alert of each kind:")
for kind, (day, msg) in first.items(): print(f"  day {day}: {msg}")
```

```text
 day  requests  p95_ms  missing_calls  mean_score  share_high
   1      5000  28.129          0.000       0.336       0.234
   2      5000  28.778          0.000       0.334       0.226
   3      5000  28.169          0.000       0.328       0.215
   4      5000  28.382          0.000       0.333       0.231
   5      5000  29.335          0.000       0.332       0.221
   6      5000  27.842          0.000       0.332       0.227
   7      5000  27.749          0.000       0.335       0.231
   8      5000  27.932          0.000       0.337       0.237
   9      5000  29.123          0.343       0.253       0.144
  10      5000  28.332          0.347       0.255       0.151
  11      5000  28.312          0.352       0.250       0.142
  12      5000 108.534          0.348       0.252       0.143
  13      5000  28.461          0.353       0.254       0.147
  14      5000  27.848          0.348       0.254       0.143

first alert of each kind:
  day 9: data quality: 34% of 'calls' missing
  day 9: prediction drift: high-risk share 14.4% vs baseline 22.6%
  day 12: latency: p95 109 ms
```

The service never failed, but from day 9 a third of one feature went missing and the default value pushed scores down, so fewer customers were flagged as high risk. Both the data quality alert and the prediction drift alert fired on day 9, weeks before churn outcomes would have revealed the damage. The latency spike on day 12 is a separate, ordinary service issue. Alerting on the share of missing inputs, not only on errors, is what catches this kind of silent failure.

## Alerts that people act on

- Alert on a few meaningful signals with clear owners and runbooks; put the rest on dashboards.
- Compare with a baseline window (or the training data), per segment where it matters.
- Use thresholds based on normal variation (as above, three standard deviations) and tune them to avoid noise.
- When labels arrive, track performance by model version and cohort.

## Common mistakes

- **Monitoring only the server.**
- **Filling missing inputs silently** without counting them.
- **Logging everything** including unnecessary personal data.
- **Alert storms** that get ignored.
- **Waiting for labels** before looking at anything.

## Try it

Labels for your loan default model arrive 12 months after a loan is granted. What can you monitor in the meantime?

Possible answer: input data quality and distributions (income, loan amount, employment type) compared with training data; prediction distribution and approval rate overall and by segment; early proxy outcomes such as missed first payments at 30/60/90 days; business metrics (applications, approvals, complaints); and service health. When the 12-month labels arrive, evaluate performance by application month and model version.

## Summary

- Monitor service health, data quality, prediction distributions, performance once labels arrive, and business impact.
- Log predictions with model version and request ID, minimising and protecting personal data.
- Alert on a few meaningful signals against baselines; input and prediction monitoring catch silent failures long before labels do.

## Key terms

- **Prediction log:** A record of inputs, outputs and metadata for predictions.
- **Delayed labels:** True outcomes known only some time after prediction.
- **Baseline window:** A reference period for normal behaviour.
- **Proxy metric:** An early signal correlated with the true outcome.
- **Runbook:** Instructions for responding to an alert.
