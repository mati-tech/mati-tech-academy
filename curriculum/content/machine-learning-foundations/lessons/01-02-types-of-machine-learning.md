---
title: Types of machine learning
module: 1
position: 2
minutes: 20
objectives:
  - Tell supervised, unsupervised and reinforcement learning apart
  - Tell regression from classification
  - Match real problems to the right type of learning
  - Place deep learning and large language models in the picture
skills: [ml-supervised-learning, ml-unsupervised-learning]
sources:
  - title: "scikit-learn User Guide (supervised and unsupervised learning)"
    url: https://scikit-learn.org/stable/user_guide.html
  - title: "Google Machine Learning Crash Course"
    url: https://developers.google.com/machine-learning/crash-course
---

## Why this matters

"Machine learning" covers very different tasks, and the first question in any project is **which kind of problem is this?** The answer decides what data you need, which models to try, and how to measure success. Getting it wrong, for example treating a ranking problem as a yes/no problem, wastes weeks.

## Supervised learning

In **supervised learning**, every training example comes with the right answer (the label). The model learns to map features to labels, like a student learning from worked examples with answers. Most practical ML is supervised, and it's the main topic of this course.

There are two main kinds, depending on what you predict:

- **Regression:** predicting a **number**. The rent of a flat, tomorrow's electricity demand, a delivery time, a house price.
- **Classification:** predicting a **category** (a class). Spam or not spam, which digit is in an image, whether a tumour is benign or malignant, which of three wine varieties a sample is.

Classification with two classes is called **binary** (spam / not spam); with more it's **multiclass** (the digits 0–9).

A quick test: if the answer is a measurement where "in between" makes sense (54.3 thousand rubles), it's regression. If the answer is one of a fixed set of labels, it's classification.

## Unsupervised learning

In **unsupervised learning**, there are **no labels**. The algorithm looks for structure in the features alone.

- **Clustering:** grouping similar examples, for instance customer segments ("occasional buyers", "regulars", "big spenders") that nobody defined in advance (lesson 5.2).
- **Dimensionality reduction:** describing data with fewer features while keeping most of the information, for visualisation or faster models (PCA, lesson 5.3).
- **Anomaly detection:** finding examples that don't fit the usual patterns, such as unusual network traffic.

Unsupervised results need careful interpretation: the algorithm will always find **some** groups, whether or not they mean anything.

## Reinforcement learning

In **reinforcement learning**, an **agent** learns by acting in an environment and receiving **rewards** or penalties, like training a pet with treats. Nobody gives it the right answer for each step; it discovers which actions lead to high rewards over time. It's used for game-playing programs, robot control and some recommendation and advertising systems. It's powerful but needs a lot of trial and error (often in simulation), and it's beyond this course.

## Where deep learning and LLMs fit

**Deep learning** isn't a separate type of task: it's a family of models (neural networks with many layers) that can be used for supervised, unsupervised and reinforcement learning. It shines with images, sound and text. **Large language models** (LLMs) are deep learning models trained on huge amounts of text, first to predict the next word (a kind of self-supervised learning, where the labels come from the data itself), then refined with human feedback, which uses reinforcement learning.

The foundations in this course (features, training, honest evaluation, overfitting, bias) apply to all of them.

## Matching problems to types

| Problem | Type |
| --- | --- |
| Predict a used car's price from its features and past sales | Supervised, regression |
| Decide whether a payment is fraudulent, from labelled past payments | Supervised, binary classification |
| Recognise which digit (0–9) is handwritten | Supervised, multiclass classification |
| Group news articles by topic without predefined topics | Unsupervised, clustering |
| Reduce 64 pixel values to a few numbers to plot images | Unsupervised, dimensionality reduction |
| Teach a program to play a game by winning and losing | Reinforcement learning |

## Common mistakes

- **Calling every prediction "classification".** Predicting a number is regression.
- **Turning numbers into categories without a reason.** Predicting "cheap / medium / expensive" throws away information if you actually need the price.
- **Expecting clusters to have obvious meaning.** You must interpret and check them.
- **Assuming labels exist.** Supervised learning needs labelled data, which is often the most expensive part.

## Try it

Name the type of learning (and for supervised, regression or classification):

1. Predicting how many minutes a taxi ride will take.
2. Sorting support tickets into "billing", "technical" and "account", using 10,000 tickets already sorted by staff.
3. Finding groups of similar songs in a music library with no genre tags.

Possible answers: 1. Supervised regression (a number). 2. Supervised multiclass classification. 3. Unsupervised clustering.

## Summary

- Supervised learning uses labelled examples: regression predicts numbers, classification predicts categories (binary or multiclass).
- Unsupervised learning finds structure without labels: clustering, dimensionality reduction, anomaly detection.
- Reinforcement learning learns actions from rewards.
- Deep learning is a family of models usable for all of these; LLMs are deep learning models trained on text.

## Key terms

- **Supervised learning:** Learning from examples with known answers.
- **Regression:** Predicting a numerical value.
- **Classification:** Predicting a category.
- **Unsupervised learning:** Finding structure in data without labels.
- **Clustering:** Grouping similar examples.
- **Reinforcement learning:** Learning which actions maximise rewards through trial and error.
- **Deep learning:** Machine learning with many-layered neural networks.
