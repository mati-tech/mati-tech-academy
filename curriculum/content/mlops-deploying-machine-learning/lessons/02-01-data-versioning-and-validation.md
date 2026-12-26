---
title: Data versioning and validation
module: 2
position: 1
minutes: 40
objectives:
  - Version datasets
  - Validate schemas and distributions
  - Stop bad data before training
skills: [ml-reproducibility-pipelines]
sources:
  - title: "Google: Data validation for machine learning (MLSys 2019)"
    url: https://mlsys.org/Conferences/2019/doc/2019/167.pdf
  - title: "TensorFlow Data Validation guide"
    url: https://www.tensorflow.org/tfx/guide/tfdv
  - title: "Great Expectations documentation"
    url: https://docs.greatexpectations.io/docs/
---

## Why this matters

Bad data is the most common cause of bad models, and it rarely announces itself. An upstream team renames a column, a currency switches from euros to cents, a sensor starts sending zeros, a join silently duplicates rows. The pipeline still runs and a new model is trained on garbage, then deployed. **Data validation** checks every batch against expectations before it's used, and **data versioning** makes sure you always know which data a model saw.

## Versioning data

- Store each training dataset as an **immutable snapshot** (date-partitioned paths in object storage, table versions in Delta Lake or Iceberg, or DVC tracking files alongside Git).
- Reference snapshots by version or content hash in pipeline configs and model manifests.
- Keep raw data, cleaned data and features as separate, versioned stages, so you can rebuild any of them.

## What to validate

| Check | Example |
|---|---|
| Schema | Expected columns present, types correct, no unexpected columns |
| Completeness | Null rate per column below a threshold |
| Ranges and categories | Age 18–110; country in a known list |
| Uniqueness | Customer ID unique per snapshot |
| Volume | Row count within ±30% of the usual |
| Distribution | Mean and quantiles close to the reference data |
| Freshness | Latest timestamp is recent |

## A validation gate

The example defines expectations from a trusted reference batch, then checks a new batch that contains several realistic problems:

```python
import numpy as np, pandas as pd
rng = np.random.default_rng(1)
reference = pd.DataFrame({"customer_id": np.arange(5000), "age": rng.integers(18, 80, 5000),
                          "monthly_fee": rng.normal(30, 8, 5000).round(2), "country": rng.choice(["DE", "FR", "RU", "TR"], 5000)})
new = pd.DataFrame({"customer_id": np.r_[np.arange(5000, 8800), np.arange(5000, 5200)],             # 200 duplicated IDs
                    "age": np.r_[rng.integers(18, 80, 3990), [0] * 10],                            # some ages of 0
                    "monthly_fee": rng.normal(3000, 800, 4000).round(2),                           # fees now in cents
                    "country": rng.choice(["DE", "FR", "RU", "TR", "de"], 4000)})
new.loc[new.sample(frac=0.06, random_state=1).index, "country"] = None

def expectations(ref):
    return {"columns": list(ref.columns), "rows": len(ref),
            "ranges": {"age": (18, 110), "monthly_fee": (0, ref.monthly_fee.quantile(0.999) * 3)},
            "categories": {"country": set(ref.country)}, "max_null_rate": 0.02, "unique": ["customer_id"],
            "means": {"monthly_fee": ref.monthly_fee.mean()}}
def validate(df, e):
    problems = []
    if list(df.columns) != e["columns"]: problems.append(f"schema: columns {list(df.columns)}")
    if not 0.7 * e["rows"] <= len(df) <= 1.3 * e["rows"]: problems.append(f"volume: {len(df)} rows vs ~{e['rows']}")
    for col, (lo, hi) in e["ranges"].items():
        bad = (~df[col].between(lo, hi)).sum()
        if bad: problems.append(f"range: {bad} rows with {col} outside [{lo}, {hi:.0f}]")
    for col, allowed in e["categories"].items():
        unknown = set(df[col].dropna()) - allowed
        if unknown: problems.append(f"category: unknown {col} values {sorted(unknown)}")
    for col in df.columns:
        if df[col].isna().mean() > e["max_null_rate"]: problems.append(f"nulls: {col} {df[col].isna().mean():.0%} missing")
    for col in e["unique"]:
        if df[col].duplicated().any(): problems.append(f"unique: {df[col].duplicated().sum()} duplicate {col}")
    for col, m in e["means"].items():
        if abs(df[col].mean() - m) > 0.2 * abs(m): problems.append(f"distribution: {col} mean {df[col].mean():.1f} vs reference {m:.1f}")
    return problems
issues = validate(new, expectations(reference))
for p in issues: print(" -", p)
print("decision:", "BLOCK training and alert the data owner" if issues else "accept batch")
print("reference batch passes its own checks:", validate(reference, expectations(reference)) == [])
```

```text
 - range: 10 rows with age outside [18, 110]
 - range: 4000 rows with monthly_fee outside [0, 168]
 - category: unknown country values ['de']
 - nulls: country 6% missing
 - unique: 200 duplicate customer_id
 - distribution: monthly_fee mean 2989.9 vs reference 30.0
decision: BLOCK training and alert the data owner
reference batch passes its own checks: True
```

Six problems caught before any model saw them: impossible ages, fees 100 times larger (cents instead of euros) caught by both range and distribution checks, a lowercase country code, missing countries and duplicated customer IDs. Each would otherwise have produced a subtly broken model. Libraries such as Great Expectations, Pandera, TensorFlow Data Validation and Soda provide these checks declaratively, with reports and data docs.

## Where to validate

At ingestion (reject or quarantine bad batches), before training (gate the pipeline), and at serving time (validate request features against the same schema, lesson 3.2). Agree thresholds with data owners and treat validation failures as incidents with an owner, not just log lines.

## Common mistakes

- **No validation**, or only schema checks.
- **Thresholds so strict** that every batch fails and alerts are ignored.
- **Silently dropping bad rows**, changing the data distribution.
- **Overwriting datasets in place.**
- **Validating training data but not serving data.**

## Try it

Your nightly batch of transactions has 40% fewer rows than usual, but all schema and range checks pass. Train or not?

Possible answer: don't train automatically. A sudden 40% volume drop usually means an upstream failure (a missing region, a broken export, a late partition) rather than a real change; training on it would bias the model towards the regions that remain. Block, alert the data owner, check which segments are missing (group counts by region, channel or source), and train once the batch is complete or the change is confirmed as genuine.

## Summary

- Version datasets as immutable snapshots referenced by version or hash.
- Validate schema, completeness, ranges, categories, uniqueness, volume, distributions and freshness.
- Gate ingestion, training and serving on validation, with agreed thresholds and owners for failures.

## Key terms

- **Data validation:** Checking data against expectations before use.
- **Expectation:** A rule data must satisfy.
- **Quarantine:** Holding bad data aside for investigation.
- **Data contract:** An agreement on the schema and quality of data between producer and consumer.
- **Freshness:** How recent the data is.
