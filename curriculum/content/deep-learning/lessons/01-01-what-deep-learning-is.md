---
title: What deep learning is
module: 1
position: 1
minutes: 20
preview: true
objectives:
  - Explain what neural networks and deep learning are
  - Compare deep learning with classical machine learning
  - Name the tasks where deep learning works best
  - Set up the tools for the course
skills: [neural-network-fundamentals]
sources:
  - title: "Goodfellow, Bengio and Courville: Deep Learning, Chapter 1"
    url: https://www.deeplearningbook.org/contents/intro.html
  - title: "PyTorch: Get started"
    url: https://pytorch.org/get-started/locally/
---

## Why this matters

Speech recognition on your phone, photo search, machine translation, chatbots, medical image analysis, recommendation feeds: these all run on deep learning. It's the technology behind most AI progress of the last fifteen years. This course takes you from a single artificial neuron to transformers, building understanding first and then using the tools professionals use.

## Neural networks in one paragraph

A **neural network** is a function built from many simple units ("neurons") arranged in **layers**. Each neuron computes a weighted sum of its inputs plus a bias, then applies a non-linear **activation function**. The **weights** and biases are parameters learned from data by gradient descent, exactly as in the Mathematics for ML course, with gradients computed by **backpropagation**. "Deep" simply means many layers: each layer transforms the previous layer's output, so the network can build up complex features step by step (in images: edges → textures → parts → objects).

## Classical ML versus deep learning

| | Classical ML (linear models, trees, gradient boosting) | Deep learning |
| --- | --- | --- |
| Input | Mostly hand-designed features in tables | Raw data: pixels, audio, text, plus tables |
| Data needed | Works with hundreds to thousands of rows | Usually much more data, or a pretrained model |
| Compute | A laptop CPU is enough | GPUs or other accelerators for serious work |
| Interpretability | Often easier | Harder |
| Strength | Tabular business data | Images, audio, language, complex patterns |

For **tabular data** (customers, transactions, sensor tables), gradient-boosted trees are often as good or better and much simpler. Deep learning shines for **unstructured data** and when **pretrained models** can be reused. Choosing the simpler tool when it works is a mark of a good practitioner.

## What it can do

- **Vision:** classify, detect and segment objects; read documents; analyse medical scans.
- **Audio:** speech recognition, speaker identification, music analysis.
- **Language:** translation, summarisation, question answering, chat (large language models).
- **Generation:** images, text, code and audio from prompts.
- **Science and industry:** protein structure, weather forecasting, anomaly detection, robotics.

It also has limits: it needs lots of data (or pretrained models), can be confidently wrong, can learn biases in its data, and is costly to train at large scale (module 6).

## The tools

This course uses **PyTorch**, the most widely used deep learning framework in research and very common in industry (TensorFlow/Keras and JAX are the main alternatives; the ideas carry over).

- Install PyTorch with the command from pytorch.org for your system (CPU-only is fine for modules 1–3).
- For GPU work, free cloud notebooks such as **Google Colab** or **Kaggle Notebooks** provide GPUs in the browser, where available in your region.
- Module 1 uses only **NumPy**, so you understand what PyTorch does for you.

## Common mistakes

- **Using deep learning for small tabular datasets** where gradient boosting is simpler and better.
- **Treating networks as magic**: they're functions fitted by gradient descent.
- **Skipping the baseline**: always compare with a simple model.

## Try it

For each problem, would you start with deep learning or classical ML? (1) Predict loan default from 30 columns of customer data, 20,000 rows. (2) Recognise handwritten digits in scanned forms. (3) Classify customer emails into 8 departments, with 2,000 labelled emails.

Possible answers: 1. Classical ML (gradient boosting, logistic regression) first. 2. Deep learning (a CNN; digit recognition is a classic deep learning task). 3. Try both: a TF-IDF + logistic regression baseline is quick; a fine-tuned pretrained language model (module 5) will likely be more accurate with only 2,000 examples, because it already knows the language.

## Summary

- Neural networks are layered functions of weighted sums and non-linear activations, trained by gradient descent with backpropagation.
- Deep learning excels on images, audio and text, and when pretrained models help; classical ML is often better for small tabular data.
- The course uses NumPy first, then PyTorch.

## Key terms

- **Neural network:** A model made of layers of connected units.
- **Deep learning:** Machine learning with many-layered neural networks.
- **Weight / bias:** Learned parameters of a neuron.
- **Activation function:** A non-linear function applied to a neuron's output.
- **Pretrained model:** A network already trained on large data, reused for new tasks.
