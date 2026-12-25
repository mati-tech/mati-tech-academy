---
title: Deploying vision models
module: 5
position: 3
minutes: 40
objectives:
  - Export models to ONNX
  - Speed up inference with resizing, batching and quantisation
  - Monitor models in production
skills: [vision-systems-deployment]
sources:
  - title: "ONNX Runtime documentation"
    url: https://onnxruntime.ai/docs/
  - title: "PyTorch: Exporting a model to ONNX"
    url: https://pytorch.org/tutorials/beginner/onnx/export_simple_model_to_onnx_tutorial.html
  - title: "OpenVINO documentation"
    url: https://docs.openvino.ai/
---

## Why this matters

A model in a notebook helps nobody. Deployed vision models run in factories on small industrial PCs, on phones, in cameras, in cloud services processing millions of images. Each place has limits: a production line moving at 2 m/s gives you 30 ms per part; a battery-powered camera has a few watts; a cloud budget has a monthly ceiling. Deployment is about meeting latency, throughput, cost and reliability targets, and knowing when the model stops working.

## Export and runtimes

Train in PyTorch (or another framework), then **export** to a portable format and run with an optimised runtime:

```python
# reference (needs PyTorch; not run here)
import torch
model.eval()
dummy = torch.randn(1, 3, 640, 640)
torch.onnx.export(model, dummy, "detector.onnx", input_names=["images"], output_names=["outputs"],
                  dynamic_axes={"images": {0: "batch"}}, opset_version=17)
# then: onnxruntime.InferenceSession("detector.onnx", providers=["CUDAExecutionProvider", "CPUExecutionProvider"])
```

| Target | Typical runtime |
|---|---|
| CPU servers and PCs | ONNX Runtime, OpenVINO (Intel) |
| NVIDIA GPUs and Jetson | TensorRT, ONNX Runtime with the TensorRT provider |
| Phones | Core ML (iOS), LiteRT/TensorFlow Lite, ONNX Runtime Mobile |
| Microcontrollers | LiteRT for Microcontrollers, vendor SDKs |
| Inside OpenCV apps | `cv2.dnn` can load ONNX models |

After export, **verify** outputs match the original model on real images (within a small tolerance), including pre- and post-processing.

## Making it fast

The biggest wins usually aren't in the model:

- **Input size**: compute grows roughly with pixel count; 1280 → 640 is about 4× less work (check small objects still work).
- **Batching**: process several images per call on GPUs for throughput (at some latency cost).
- **Quantisation**: store weights (and activations) as int8 instead of float32: 4× smaller, often 2–4× faster on supporting hardware, with small accuracy loss; calibrate on representative images, or use quantisation-aware training.
- **Smaller architectures**: a smaller model variant, pruning, knowledge distillation.
- **Pipeline engineering**: decode video on hardware, avoid unnecessary copies and colour conversions, run stages in parallel, skip frames with no motion.

Measure, don't guess. A quick experiment with a convolution-heavy workload and int8 weight quantisation:

```python
import time, numpy as np, cv2

rng = np.random.default_rng(0)
kernels = [rng.normal(0, 1, (5, 5)).astype(np.float32) for _ in range(16)]

def fake_model(img):                         # stand-in for a CNN's first stage: 16 filters on a greyscale image
    return [cv2.filter2D(img, -1, k) for k in kernels]

for side in (1280, 960, 640, 320):
    img = rng.random((side, side)).astype(np.float32)
    fake_model(img)                                        # warm-up
    t0 = time.perf_counter()
    for _ in range(5): fake_model(img)
    ms = (time.perf_counter() - t0) / 5 * 1000
    print(f"input {side:4}x{side:<4} {ms:7.1f} ms per image")

# int8 quantisation of a weight matrix: size and error
W = rng.normal(0, 0.05, (512, 2048)).astype(np.float32)
scale = np.abs(W).max(axis=1, keepdims=True) / 127          # per-output-channel symmetric scale
Wq = np.round(W / scale).astype(np.int8)
x = rng.normal(0, 1, (2048,)).astype(np.float32)
y, yq = W @ x, (Wq.astype(np.float32) * scale) @ x
print(f"\nweights: {W.nbytes / 1e6:.1f} MB float32 -> {Wq.nbytes / 1e6:.1f} MB int8")
print(f"relative output error after int8 quantisation: {np.linalg.norm(y - yq) / np.linalg.norm(y):.2%}")
```

```text
input 1280x1280    20.1 ms per image
input  960x960     14.8 ms per image
input  640x640      6.6 ms per image
input  320x320      1.6 ms per image

weights: 4.2 MB float32 -> 1.0 MB int8
relative output error after int8 quantisation: 0.81%
```

Time scales roughly with the number of pixels: going from 1280 to 640 cut it about threefold here, and 640 to 320 about fourfold (exact numbers depend on the machine and caches), and int8 weights are a quarter of the size with under 1% output error here (0.81%). Real accuracy impact must be measured on the task metric (mAP, recall) with the quantised model, because errors accumulate through layers.

## Monitoring in production

Models degrade when the world changes: new products, a moved camera, a dirty lens, seasonal lighting, a firmware update that changes colour processing. Monitor:

- **System health**: latency, throughput, errors, dropped frames.
- **Input drift**: image brightness, blur and colour statistics compared with training data; camera position (template matching on fixed background).
- **Output drift**: detection counts, class mix and confidence distributions.
- **Ground truth samples**: periodically label a random sample and recompute precision and recall; route low-confidence cases to humans and use them for retraining.
- **Versioning**: model, preprocessing code and thresholds versioned together, with the ability to roll back.

## Common mistakes

- **Preprocessing mismatch** between training and deployment (resize method, normalisation, RGB/BGR).
- **Benchmarking on a developer laptop** instead of target hardware.
- **Quantising without re-evaluating** task accuracy.
- **No monitoring** until users complain.
- **Updating models without versioned rollback.**

## Try it

A detector runs at 120 ms per frame on an industrial PC with no GPU; the line needs 30 ms. List what you'd try, in order.

Possible answer: profile the whole pipeline first (decoding, preprocessing and post-processing can take a large share); reduce input resolution if objects stay large enough (640 → 416 roughly halves compute); export to ONNX Runtime or OpenVINO with CPU optimisations; int8 quantisation with calibration; a smaller model variant or distillation; crop to the region of interest (only the belt); skip frames without motion; if still too slow, add an accelerator (a small GPU or NPU). Re-measure task accuracy after each change.

## Summary

- Export trained models to portable formats (ONNX) and run them with optimised runtimes for the target hardware; verify outputs match.
- Speed comes from input size, batching, quantisation, smaller models and pipeline engineering; measure on target hardware and re-check accuracy.
- Monitor system health, input and output drift, and sampled ground truth; version models with preprocessing and thresholds.

## Key terms

- **ONNX:** Open Neural Network Exchange, a portable model format.
- **Inference runtime:** Software that executes trained models efficiently.
- **Quantisation:** Representing weights and activations with fewer bits.
- **Knowledge distillation:** Training a small model to imitate a large one.
- **Data drift:** Changes in input data compared with training.
- **Latency / throughput:** Time per input / inputs per second.
