---
title: "Capstone: a vision system from camera to decision"
kind: capstone
submit: [link, text]
points: 100
minutes: 2400
---

## The brief

Build a complete computer vision system for a real problem: inspection of a product you can photograph, counting or measuring objects, reading gauges or labels, monitoring plants, sorting recyclables, or a similar task you choose. It must go from image capture to a decision someone could act on.

## Requirements

**Problem and imaging (15 points)**

- The decision the system supports, the cost of each error type, and imaging design (camera, position, lighting, resolution in real units per pixel) with justification.

**Data (15 points)**

- A dataset you collected or curated (at least a few hundred images or several minutes of video), annotation rules, label quality check, and splits that avoid leakage.

**Methods (25 points)**

- A classical baseline and a learned approach (fine-tuned classifier, detector, segmenter or anomaly detector), with at least one technique from each of modules 1–2 and 3–4 used meaningfully; calibration if you measure real sizes.

**Evaluation (20 points)**

- Task-appropriate metrics, a threshold chosen from error costs, slice analysis with uncertainty, and error analysis with examples.

**Deployment and responsibility (15 points)**

- A working demo (script, app or service) with measured latency on its target hardware, a monitoring plan, and a privacy and fairness review (or a justified statement of why the system doesn't involve people).

**Reflection (10 points)**

- What worked, what didn't, what you'd change with more time and data.

## What to hand in

A repository link with code, a data card, a model card, evaluation results, a demo video or instructions, and a report (6–10 pages).

## How it's graded

| Criterion | Points |
| --- | --- |
| Problem and imaging | 15 |
| Data | 15 |
| Methods | 25 |
| Evaluation | 20 |
| Deployment and responsibility | 15 |
| Reflection | 10 |
