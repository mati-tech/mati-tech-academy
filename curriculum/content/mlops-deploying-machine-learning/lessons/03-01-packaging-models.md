---
title: Packaging models
module: 3
position: 1
minutes: 35
objectives:
  - Serialise models safely
  - Bundle metadata and dependencies
  - Build container images for models
skills: [ml-model-deployment]
sources:
  - title: "scikit-learn: Model persistence"
    url: https://scikit-learn.org/stable/model_persistence.html
  - title: "Python documentation: pickle (security warning)"
    url: https://docs.python.org/3/library/pickle.html
  - title: "ONNX: Open Neural Network Exchange"
    url: https://onnx.ai/
---

## Why this matters

A trained model has to leave the training environment and run somewhere else: an API server, a batch job, a phone. Packaging decides whether it loads correctly there, with the right library versions, the right preprocessing, and enough information to know exactly what it is. Poor packaging causes confusing failures ("works in the notebook, crashes in production") and security risks, since common model formats can execute code when loaded.

## Serialisation formats

| Format | Good for | Cautions |
|---|---|---|
| **pickle / joblib** | scikit-learn pipelines, any Python object | Loading runs code: only load files you trust; needs compatible library versions |
| **skops** | Safer scikit-learn persistence (no arbitrary code) | Less general |
| **ONNX** | Portable models across languages and runtimes (ONNX Runtime, mobile, edge) | Conversion support varies by model type |
| **safetensors / framework formats** | Deep learning weights (PyTorch, TensorFlow SavedModel) | Weights only, or framework-specific |

## A model bundle with metadata

The example saves a pipeline with joblib alongside a metadata file (versions, feature schema, metrics, file hash), then loads it with checks, as a serving process should:

```python
import json, hashlib, os, tempfile, platform, warnings
import joblib, numpy as np, pandas as pd, sklearn
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
rng = np.random.default_rng(2)
X = pd.DataFrame({"tenure": rng.integers(1, 72, 1000), "fee": rng.normal(30, 8, 1000), "calls": rng.poisson(1.5, 1000)})
y = ((X.calls > 2) ^ (rng.random(1000) < 0.2)).astype(int)            # noisy labels, like real churn
pipe = make_pipeline(StandardScaler(), LogisticRegression()).fit(X, y)

bundle = tempfile.mkdtemp()
joblib.dump(pipe, f"{bundle}/model.joblib")
meta = {"name": "churn", "version": "3.1.0", "created": "2026-12-26",
        "features": {c: str(t) for c, t in X.dtypes.items()}, "classes": [int(c) for c in pipe.classes_],
        "metrics": {"holdout_auc": 0.84}, "requires": {"python": platform.python_version_tuple()[0] + "." + platform.python_version_tuple()[1],
        "scikit-learn": sklearn.__version__}, "sha256": hashlib.sha256(open(f"{bundle}/model.joblib", "rb").read()).hexdigest()}
json.dump(meta, open(f"{bundle}/model.json", "w"), indent=1)
print("bundle:", sorted(os.listdir(bundle)), f"model {os.path.getsize(f'{bundle}/model.joblib') / 1024:.1f} KiB")

def load_bundle(path, expected_sha=None):
    meta = json.load(open(f"{path}/model.json"))
    digest = hashlib.sha256(open(f"{path}/model.joblib", "rb").read()).hexdigest()
    if digest != (expected_sha or meta["sha256"]): raise RuntimeError("model file hash mismatch: refusing to load")
    if meta["requires"]["scikit-learn"] != sklearn.__version__:
        warnings.warn(f"trained with scikit-learn {meta['requires']['scikit-learn']}, running {sklearn.__version__}")
    return joblib.load(f"{path}/model.joblib"), meta
model, meta = load_bundle(bundle)
req = pd.DataFrame([{"tenure": 5, "fee": 42.0, "calls": 4}])[list(meta["features"])]   # enforce training column order
print(f"loaded {meta['name']} {meta['version']}; churn probability {model.predict_proba(req)[0, 1]:.2f}")

with open(f"{bundle}/model.joblib", "ab") as f: f.write(b"tampered")                 # simulate a modified file
try: load_bundle(bundle, expected_sha=meta["sha256"])
except RuntimeError as e: print("after tampering:", e)
```

```text
bundle: ['model.joblib', 'model.json'] model 1.7 KiB
loaded churn 3.1.0; churn probability 0.66
after tampering: model file hash mismatch: refusing to load
```

Verifying the hash before loading matters because unpickling a malicious file runs its code; take the expected hash from the registry (not from a file next to the model, which an attacker could also change). The metadata also lets the server enforce the feature schema and warn about version mismatches.

## Container images

A container image fixes the operating system, Python, libraries and model together:

```text
FROM python:3.13-slim
WORKDIR /app
COPY requirements.lock .
RUN pip install --no-cache-dir -r requirements.lock
COPY src/ src/
# bake the model in (or download it from the registry at start-up, verified by hash)
COPY model/ model/
# don't run as root
USER 10001
EXPOSE 8080
CMD ["uvicorn", "src.serve:app", "--host", "0.0.0.0", "--port", "8080"]
```

Two common patterns: **bake the model into the image** (immutable, simple rollbacks by image tag) or **load it at start-up from the registry** (one image serves many model versions). Either way, tag images with the model version and scan them for vulnerabilities in CI.

## Common mistakes

- **Loading untrusted pickle files.**
- **Saving only the estimator** without preprocessing.
- **No metadata**, so nobody knows the model's version or feature order.
- **Unpinned library versions** between training and serving.
- **Huge images** with training-only dependencies (Jupyter, compilers) in production.

## Try it

A partner sends you `fraud_model.pkl` by email and asks you to deploy it. What do you do?

Possible answer: don't load it in a trusted environment: pickle files can execute arbitrary code on load. Ask for the training code and data (or a safer format such as ONNX or skops), verify its origin and integrity (signed artefact, hash through a separate channel), inspect it only in an isolated sandbox if necessary, and evaluate it on your own holdout data before considering deployment. Ideally retrain it in your own pipeline so it has full lineage.

## Summary

- Choose serialisation formats with care: pickle/joblib are convenient but execute code on load; ONNX and skops are portable or safer options.
- Bundle the model with metadata: version, feature schema, metrics, library versions and a hash verified before loading.
- Containers fix the runtime environment; bake models in or load them from the registry, and keep images small and non-root.

## Key terms

- **Serialisation:** Saving an object to bytes to load later.
- **joblib:** A library for efficiently saving Python objects, often used for scikit-learn.
- **ONNX:** A portable format for ML models.
- **Model bundle:** A model file plus its metadata.
- **Container image:** A packaged filesystem and runtime for an application.
