---
title: "Capstone: an end-to-end deep-learning project"
kind: capstone
submit: [link, text]
points: 100
minutes: 1200
---

## The brief

Build a deep-learning system that solves a real problem, from data to a working demo, and document it so that someone else could trust, reproduce and improve it. Choose a problem that matters to a community or organisation you know: recognising crop diseases, sorting customer messages in local languages, reading meter photos, classifying medical images from a public dataset, or similar.

## Requirements

**Problem and data**

- A clear problem statement, the users, and a measurable success target.
- A dataset you collect or a public one (cite its source and licence), with at least a few hundred examples.
- A leak-free train/validation/test split (by person, place, session or time), explained.

**Modelling**

- A simple baseline (for example a linear model, small CNN or averaged embeddings).
- At least one pretrained model adapted by feature extraction or fine-tuning (vision or text).
- At least three documented experiments (for example learning rate, augmentation, model size), changing one thing at a time, with training and validation curves.
- A sanity check: overfitting a tiny batch, and the expected initial loss.

**Evaluation**

- Test results reported once, with per-class metrics and a confusion matrix.
- Results on at least two meaningful slices, and an error analysis of at least five failures.

**Deployment**

- The model saved with its preprocessing, and exported (ONNX or a mobile format) or quantised, with accuracy re-checked.
- A working demo: an HTTP API, a small web page or a notebook app (Gradio or Streamlit is fine) that loads the model once and returns predictions with confidence and model version.

**Responsibility**

- A model card: intended use, unsuitable uses, data, evaluation (including slices), limitations and risks.
- One risk you identified (bias, privacy, misuse, shortcut learning) and what you did about it.

## What to hand in

1. A link to a public repository with code, a README (how to set up, train, evaluate and run the demo), and the model card.
2. A short video (3–5 minutes) or screenshots of the demo.
3. A written report of 1,000–1,500 words: problem, data, experiments, results, error analysis, deployment, risks and what you would do next.

## How it's graded

| Criterion | Points |
| --- | --- |
| Problem framing, data and leak-free split | 15 |
| Baseline and pretrained model, correctly trained | 20 |
| Experiments: one change at a time, curves, sanity checks | 15 |
| Evaluation: test, slices, confusion matrix and error analysis | 15 |
| Deployment: saved/exported model and working demo | 15 |
| Model card and risk handling | 10 |
| Report and README clarity, reproducibility | 10 |

## Tips

- Start with the baseline and a tiny version of the whole pipeline (data to demo) in the first week, then improve.
- Keep a simple experiment log: date, change, result.
- Use a free GPU (Colab or Kaggle) and small models; you don't need large compute.
