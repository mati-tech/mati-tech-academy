---
title: Evaluating, exporting and serving models
module: 6
position: 1
minutes: 35
objectives:
  - Evaluate a model on slices and new conditions, not just one number
  - Save and load models correctly and export them to ONNX
  - Make models smaller and faster with quantisation
  - Serve a model behind an API and monitor it in production
skills: [pytorch-training, computer-vision-dl]
sources:
  - title: "PyTorch tutorial: Saving and Loading Models"
    url: https://docs.pytorch.org/tutorials/beginner/saving_loading_models.html
  - title: "PyTorch documentation: Exporting to ONNX"
    url: https://docs.pytorch.org/docs/stable/onnx.html
  - title: "ONNX Runtime documentation"
    url: https://onnxruntime.ai/docs/
---

## Why this matters

A model in a notebook helps nobody. To be useful it must be evaluated honestly, saved so it can be reloaded exactly, made fast enough for its hardware (a server, a phone, a cheap laptop in a clinic), served to applications, and watched once it's live, because the real world changes.

## Evaluate like it matters

Beyond the overall test score:

- **Slices:** accuracy per class, per region, per device type, per language, per age group. A model at 92% overall may be at 70% for the group that matters most.
- **New conditions:** test on data from a later period or a different site than the training data (temporal or geographic hold-out).
- **Calibration:** do predicted probabilities match reality? If the model says 0.9, is it right about 90% of the time? Matters when people act on the confidence.
- **Speed and size:** latency per request and memory on the target hardware.
- **Baselines:** compare with a simple model and with the current human or rule-based process.

## Saving and loading

Save the **state dict** (the weights) plus what's needed to rebuild the model:

```python
torch.save({"model": model.state_dict(), "classes": classes, "config": {"num_classes": 10}}, "model.pt")

ckpt = torch.load("model.pt", map_location="cpu")
model = SmallCNN(num_classes=ckpt["config"]["num_classes"])
model.load_state_dict(ckpt["model"])
model.eval()
```

Also record the preprocessing (image size, normalisation, tokenizer name), the library versions and the data version, or the reloaded model will quietly give different results. Only load checkpoint files you trust: pickle-based files can run code when loaded. Recent PyTorch defaults to `weights_only=True`, and the **safetensors** format avoids the risk entirely.

## Exporting to ONNX

**ONNX** is an open format that many runtimes understand. Exporting lets you run the model without PyTorch, often faster, on servers, phones and browsers:

```python
dummy = torch.randn(1, 3, 32, 32)
torch.onnx.export(model, (dummy,), "model.onnx", input_names=["image"], output_names=["logits"],
                  dynamic_axes={"image": {0: "batch"}})
```

```python
import onnxruntime as ort
session = ort.InferenceSession("model.onnx")
logits = session.run(None, {"image": batch_numpy.astype("float32")})[0]
```

Always check that the exported model gives (almost) the same outputs as the original on a few real inputs. Mobile and edge options include ExecuTorch, TensorFlow Lite / LiteRT and Core ML.

## Smaller and faster: quantisation

Weights are normally 32-bit floats. **Quantisation** stores them as 8-bit integers (or 4-bit for LLMs): about 4× smaller and often faster on CPUs, usually with a small loss of accuracy. The core idea, in NumPy:

```python
import numpy as np
rng = np.random.default_rng(0)
w = rng.normal(0, 0.05, size=(256, 256)).astype(np.float32)    # one layer's weights

scale = np.abs(w).max() / 127                 # map the largest weight to 127
w_int8 = np.round(w / scale).astype(np.int8)  # store these 8-bit integers + one scale
w_back = w_int8.astype(np.float32) * scale    # what the model computes with

print(f"size float32: {w.nbytes / 1024:.0f} KiB, int8: {w_int8.nbytes / 1024:.0f} KiB")
print(f"mean absolute error: {np.abs(w - w_back).mean():.6f} (weights are about {np.abs(w).mean():.4f} on average)")
x = rng.normal(size=256).astype(np.float32)
print(f"layer output difference: {np.abs(w @ x - w_back @ x).max():.4f} out of values up to {np.abs(w @ x).max():.2f}")
```

```text
size float32: 256 KiB, int8: 64 KiB
mean absolute error: 0.000467 (weights are about 0.0399 on average)
layer output difference: 0.0222 out of values up to 2.41
```

In PyTorch, dynamic quantisation of linear layers is one call (`torch.ao.quantization.quantize_dynamic(model, {nn.Linear}, dtype=torch.qint8)`), and ONNX Runtime and LLM tools (GGUF, bitsandbytes) have their own. Other ways to shrink models: **distillation** (train a small model to copy a big one) and **pruning** (remove unimportant weights). Always re-measure accuracy after compressing.

## Serving

A simple, common setup: load the model **once** at startup, put it behind an HTTP API, validate inputs, and run in `eval()` mode under `torch.inference_mode()`:

```python
from fastapi import FastAPI, UploadFile
from PIL import Image
import io, torch

app = FastAPI()
model = load_model()          # once, at startup

@app.post("/predict")
async def predict(file: UploadFile):
    image = Image.open(io.BytesIO(await file.read())).convert("RGB")
    x = preprocess(image).unsqueeze(0)
    with torch.inference_mode():
        probs = model(x).softmax(1)[0]
    top = int(probs.argmax())
    return {"label": classes[top], "confidence": round(float(probs[top]), 3), "model_version": "cnn-2026-03"}
```

Package it in a container (the Docker course) and use a GPU only if latency or volume needs it. For heavy traffic, **batch** requests together, or use serving tools such as TorchServe, NVIDIA Triton, BentoML, or vLLM for LLMs.

## Monitoring in production

- **Operational:** latency, errors, memory, throughput.
- **Data drift:** are inputs changing (new camera, new season, new slang)? Track input statistics and the distribution of predictions.
- **Quality:** collect a sample of real cases, get them labelled, and measure accuracy regularly.
- **Feedback loop:** retrain with new data, compare with the current model on the same test set, and roll out carefully (shadow mode or a small percentage of traffic first), keeping the old version ready to roll back.

## Common mistakes

- **Saving the whole model object with pickle** and loading untrusted files.
- **Different preprocessing in serving than in training**, the most common production bug.
- **Loading the model inside the request handler**, which makes every request slow.
- **No version number in responses and logs**, so nobody knows which model made a decision.
- **Deploying without monitoring** and discovering months later that accuracy has collapsed.

## Try it

1. Your plant-disease model scores 94% on the test set but farmers report many mistakes. Name three things to check.
2. A model must run on a cheap Android phone without internet. Name two techniques to make that possible.

Possible answers: 1. Whether test images resemble farmers' photos (camera, lighting, backgrounds), i.e. data drift; whether serving preprocessing matches training (size, normalisation, colour order); performance on slices such as specific crops or diseases; and collect and label real failures. 2. Use a small architecture (MobileNet) or distillation, quantise to int8, and export to a mobile runtime (ExecuTorch, LiteRT, ONNX Runtime Mobile).

## Summary

- Evaluate on slices, new conditions and target hardware; check calibration and baselines.
- Save state dicts with config and preprocessing; prefer safe formats; export to ONNX for portable, fast inference.
- Quantisation, distillation and pruning make models smaller and faster; re-measure after.
- Serve with the model loaded once, the same preprocessing as training, versioned responses, and monitoring for drift and quality.

## Key terms

- **State dict:** A dictionary of a model's learned parameters.
- **ONNX:** An open format for exchanging trained models between frameworks and runtimes.
- **Quantisation:** Storing and computing with lower-precision numbers such as int8.
- **Distillation:** Training a small model to imitate a larger one.
- **Data drift:** A change in the input data compared with the training data.
