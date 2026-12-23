---
title: Edge AI and TinyML
module: 3
position: 3
minutes: 35
objectives:
  - Explain on-device machine learning
  - Optimise models for small devices
  - Know the toolchains
skills: [edge-data-processing]
sources:
  - title: "LiteRT (formerly TensorFlow Lite) for Microcontrollers"
    url: https://ai.google.dev/edge/litert/microcontrollers/overview
  - title: "Edge Impulse documentation"
    url: https://docs.edgeimpulse.com/
  - title: "ONNX Runtime"
    url: https://onnxruntime.ai/
---

## Why this matters

Machine learning at the edge recognises patterns where data is produced: a keyword spotted on a microphone, an abnormal vibration in a motor, a person in a camera frame, a gesture from an accelerometer. Running models locally cuts latency and bandwidth, works offline and keeps raw data private. **TinyML** pushes this onto microcontrollers with kilobytes of memory and milliwatts of power.

## Where models run

| Hardware | Memory | Typical models | Frameworks |
|---|---|---|---|
| Microcontrollers (Cortex-M, ESP32-S3, RISC-V) | 100 KB–2 MB RAM | Keyword spotting, anomaly detection, gesture, small vision | LiteRT for Microcontrollers, Edge Impulse, CMSIS-NN, ESP-DL |
| MCUs with NPUs (for example Arm Ethos-U) | Similar, plus accelerator | Faster small CNNs | Vendor SDKs |
| SBCs and edge accelerators (Raspberry Pi + Hailo/Coral, NVIDIA Jetson) | GBs | Object detection, segmentation, small LLMs | ONNX Runtime, TensorRT, LiteRT |
| Industrial edge servers | Many GBs, GPUs | Video analytics on many cameras | TensorRT, OpenVINO |

## The workflow

1. **Collect** representative data on the real device (sensor placement and noise matter).
2. **Extract features** (spectrograms for audio, FFT bands for vibration) or use raw input for small CNNs.
3. **Train** in the cloud or on a workstation; keep the model small.
4. **Optimise**: quantisation, pruning, knowledge distillation, smaller architectures.
5. **Convert and deploy** (LiteRT flatbuffer, ONNX, C arrays for MCUs); test accuracy, latency, memory and power on the device.
6. **Monitor and update**: collect hard examples, retrain, deliver new models through OTA (lesson 5.3).

## Quantisation in practice

Storing weights as 8-bit integers instead of 32-bit floats cuts model size by about 4× and speeds up inference on MCUs, usually with little accuracy loss. A small example: a motor-fault classifier from vibration features, trained, then quantised by hand to see the effect:

```python
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split

rng = np.random.default_rng(21)
n = 4000
healthy = rng.normal([1.0, 0.20, 0.10, 3.0], [0.15, 0.05, 0.03, 0.4], (n // 2, 4))     # rms, band_1x, band_bearing, crest factor
faulty = rng.normal([1.3, 0.25, 0.22, 4.2], [0.20, 0.06, 0.05, 0.6], (n // 2, 4))
X = np.vstack([healthy, faulty]).astype(np.float32); y = np.r_[np.zeros(n // 2), np.ones(n // 2)]
X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.25, random_state=0)
mu, sd = X_tr.mean(0), X_tr.std(0)
model = LogisticRegression().fit((X_tr - mu) / sd, y_tr)
w, b = model.coef_[0].astype(np.float32), np.float32(model.intercept_[0])

def predict_float(X): return ((X - mu) / sd) @ w + b > 0

# Symmetric int8 quantisation of inputs and weights, int32 accumulation (as on an MCU)
w_scale = np.abs(w).max() / 127; wq = np.round(w / w_scale).astype(np.int8)
x_scale = 4.0 / 127                                                     # standardised inputs clipped to ±4
def predict_int8(X):
    xq = np.clip(np.round(((X - mu) / sd) / x_scale), -127, 127).astype(np.int8)
    acc = xq.astype(np.int32) @ wq.astype(np.int32)                     # integer multiply-accumulate
    return acc * (x_scale * w_scale) + b > 0

acc_f = (predict_float(X_te) == y_te).mean(); acc_q = (predict_int8(X_te) == y_te).mean()
print(f"float32 accuracy {acc_f:.3f} | int8 accuracy {acc_q:.3f} | predictions identical: {(predict_float(X_te) == predict_int8(X_te)).mean():.1%}")
print(f"weights: {w.nbytes} bytes as float32 -> {wq.nbytes} bytes as int8")
```

```text
float32 accuracy 0.981 | int8 accuracy 0.981 | predictions identical: 100.0%
weights: 16 bytes as float32 -> 4 bytes as int8
```

For neural networks the same idea applies layer by layer: frameworks perform **post-training quantisation** with a small calibration dataset, or **quantisation-aware training** when accuracy drops too much. Model sizes for MCUs are typically tens to a few hundred kilobytes.

## Design considerations

- **Accuracy in the field**: lab accuracy drops with new environments, sensor mounting and ageing; plan for monitoring and retraining.
- **False alarms** cost trust: tune thresholds with operators and combine ML with rules.
- **Explainability**: for maintenance, show which features triggered an alert.
- **Power**: inference energy adds to the budget; run models only when simple triggers (motion, threshold) suggest it's needed.
- **Privacy**: on-device processing of audio and video avoids sending raw personal data, an advantage under GDPR and 152-FZ.

## Common mistakes

- **Training on lab data only.**
- **Models that don't fit** RAM or flash after conversion.
- **Ignoring latency and energy** measurements on the actual device.
- **No update path** for improved models.
- **Pure ML** without sanity rules for safety-critical decisions.

## Try it

A company wants to detect chainsaw sounds in a forest to alert rangers, with solar-powered devices and LoRaWAN. Outline the design.

Possible answer: an MCU with a MEMS microphone running a small audio classifier (spectrogram + tiny CNN, int8-quantised, built with Edge Impulse or LiteRT Micro), listening in short windows with a low-power trigger (sound level) to save energy; only events ("chainsaw, confidence 0.92, 10:42, device ID, location") are sent over LoRaWAN; occasional audio snippets are not sent (bandwidth) but stored locally for model improvement during maintenance visits; models updated OTA via LoRaWAN FUOTA or during visits; field-test for false alarms (motorbikes, wind).

## Summary

- Edge AI runs inference near data for latency, bandwidth, offline operation and privacy; TinyML targets microcontrollers.
- The workflow: collect real data, extract features, train small models, optimise (quantise, prune), deploy, monitor and update.
- int8 quantisation cuts size about 4× with little accuracy loss; plan for field accuracy, false alarms, energy and updates.

## Key terms

- **TinyML:** Machine learning on microcontrollers.
- **Inference:** Running a trained model on new data.
- **Quantisation:** Representing weights and activations with fewer bits.
- **Post-training quantisation:** Quantising an already trained model.
- **NPU:** Neural processing unit, an ML accelerator.
