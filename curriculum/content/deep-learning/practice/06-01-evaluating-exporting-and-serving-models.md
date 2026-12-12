---
title: Export and serve a model
kind: homework
submit: [link, text]
points: 20
minutes: 150
---

## Task

Take the best model from an earlier practice task and make it usable.

1. Save it as a state dict together with the class names and preprocessing settings; reload it in a fresh process and check it gives the same predictions on 10 test inputs.
2. Export it to ONNX and run it with ONNX Runtime; report the maximum difference from the PyTorch outputs.
3. Apply dynamic int8 quantisation (or ONNX Runtime quantisation) and compare file size, latency per image on CPU and test accuracy with the original.
4. Serve it with a small HTTP API (for example FastAPI) with a `/predict` endpoint that returns the label, confidence and a model version, and a `/health` endpoint. Load the model once at startup.
5. Evaluate on at least two slices of your test data (for example per class or per image source) and write a half-page model card.

## What to hand in

A link to your repository and a text answer with the comparisons from steps 1–3, an example request and response from step 4, the slice results and the model card.

## How it's graded

| Criterion | Points |
| --- | --- |
| Correct save and reload with preprocessing recorded | 4 |
| ONNX export verified | 4 |
| Quantisation measured (size, speed, accuracy) | 4 |
| Working API with model loaded once and versioned responses | 4 |
| Slice evaluation and model card | 4 |
