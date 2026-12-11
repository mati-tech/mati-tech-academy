---
title: Linear algebra in search and machine learning
module: 6
position: 1
minutes: 25
objectives:
  - Rank documents for a query with vectors and cosine similarity
  - Explain embeddings as vectors whose geometry carries meaning
  - Read a neural network layer as a matrix–vector product
  - Connect the course's tools to the machine learning pipeline
skills: [vectors-matrices, matrix-decompositions]
sources:
  - title: "scikit-learn: cosine similarity"
    url: https://scikit-learn.org/stable/modules/metrics.html#cosine-similarity
  - title: "Boyd and Vandenberghe: Introduction to Applied Linear Algebra (free online)"
    url: https://web.stanford.edu/~boyd/vmls/
  - title: "NumPy documentation: Linear algebra (numpy.linalg)"
    url: https://numpy.org/doc/stable/reference/routines.linalg
---

## Why this matters

You now have the core tools of linear algebra. This lesson shows how they come together in two of the most important technologies of today: search and machine learning, including the language models behind modern AI assistants. You'll recognise every operation.

## A tiny search engine

Represent each document as a vector of word counts (one column per word in a small vocabulary), stack them as rows of a matrix, and represent the query the same way. One matrix–vector product scores every document at once:

```python
import numpy as np

# Rows: documents. Columns: counts of the words  python, test, cake, bake, error
docs = np.array([
    [4, 2, 0, 0, 1],   # 0: Python testing guide
    [0, 0, 3, 4, 0],   # 1: cake recipe
    [3, 0, 0, 0, 3],   # 2: fixing Python errors
])
query = np.array([1, 0, 0, 0, 1])          # "python error"

norms = np.linalg.norm(docs, axis=1) * np.linalg.norm(query)
scores = docs @ query / norms
print(np.round(scores, 3))
print(np.argsort(scores)[::-1])
```

```text
[0.772 0.    1.   ]
[2 0 1]
```

- `docs @ query` computes the dot product of every document with the query (lesson 2.2).
- Dividing by the norms turns each into a **cosine similarity** (lesson 1.3), so long documents don't win just by being long. `np.linalg.norm(docs, axis=1)` gives one length per row.
- Document 2 ("fixing Python errors") scores a perfect 1.0, the testing guide 0.772, the recipe 0. `np.argsort(...)[::-1]` lists the documents from best to worst.

Real search engines add refinements (weighting rare words more, a scheme called TF-IDF, and much more), but scoring with vectors and dot products is the core. With millions of documents, this is one enormous, very fast matrix–vector product.

## Embeddings: meaning as geometry

Word counts have a weakness: "car" and "automobile" are different columns, so a document about automobiles doesn't match a query about cars. Modern systems instead use **embeddings**: a model, trained on huge amounts of text, assigns each word, sentence or document a vector (often hundreds or thousands of numbers) so that **similar meanings get nearby vectors**. Image, audio and product embeddings work the same way.

A toy example with made-up 4-number embeddings shows a famous property: directions can carry meaning.

```python
import numpy as np

# Made-up 4-number "embeddings" for words
words = {
    "king":  np.array([0.9, 0.8, 0.1, 0.7]),
    "queen": np.array([0.9, 0.1, 0.8, 0.7]),
    "man":   np.array([0.1, 0.9, 0.1, 0.2]),
    "woman": np.array([0.1, 0.1, 0.9, 0.2]),
    "apple": np.array([0.0, 0.2, 0.2, 0.0]),
}

def cos(a, b):
    return a @ b / (np.linalg.norm(a) * np.linalg.norm(b))

target = words["king"] - words["man"] + words["woman"]
best = max((w for w in words if w != "king"), key=lambda w: cos(words[w], target))
print(best)
print(round(cos(words["king"], words["queen"]), 3), round(cos(words["king"], words["apple"]), 3))
```

```text
queen
0.749 0.456
```

"king − man + woman" lands nearest to "queen", using only vector subtraction, addition and cosine similarity. These numbers were invented to make the point clearly; real embeddings are learned, and the analogy trick works only approximately with them. But the practical use is very real: **semantic search** and the retrieval step of AI assistants embed the question, then find the stored passages whose embedding vectors have the highest cosine similarity, exactly the calculation in the search example above.

## A neural network layer is a matrix

A neural network is built from **layers**. Each layer takes an input vector x, multiplies it by a **weight matrix** W, adds a **bias** vector b, and applies a simple non-linear function to each component. A very common one is **ReLU**, which replaces negative numbers with 0:

```python
import numpy as np

x = np.array([1.0, 0.5, -0.2])          # 3 input features
W = np.array([[-0.6, 0.2, 0.1],
              [0.7,  0.3, -0.5]])       # 2 outputs x 3 inputs
b = np.array([0.1, -0.2])
z = W @ x + b
print(np.round(z, 3))
print(np.round(np.maximum(z, 0), 3))     # ReLU
```

```text
[-0.42  0.75]
[0.   0.75]
```

That's one layer: a 2 × 3 matrix turns 3 numbers into 2, and ReLU sets the negative one to 0. A large language model is, at its core, many such layers with enormous matrices (and a few other operations). "Training" means adjusting the numbers in W and b so the outputs become useful, and the **shapes** follow the rules from lesson 2.2. When people say AI needs powerful GPUs, this is why: GPUs multiply huge matrices very quickly.

## Where the other tools appear

| Course topic | In machine learning |
| --- | --- |
| Vectors, distances (1.2–1.3) | Each example is a feature vector; k-nearest neighbours uses distances |
| Matrices as data (2.1) | The dataset is a matrix: rows = examples, columns = features |
| Matrix multiplication (2.2) | Predictions for all examples at once: X @ w |
| Least squares (3.2, 5.2) | Linear regression |
| Eigenvectors, SVD (5.1, 5.3) | PCA, recommendation systems, compression |
| Numerical care (6.2) | Why libraries scale features and avoid explicit inverses |

The Machine Learning Foundations course builds directly on this.

## Common mistakes

- **Comparing embeddings from different models.** Each model has its own vector space; vectors from two models aren't comparable.
- **Using raw dot products for search.** Long vectors win unfairly; normalise or use cosine similarity.
- **Losing track of shapes in layers.** A layer turning n inputs into m outputs has an m × n weight matrix.

## Try it

1. In the search example, which document ranks first for the query "cake bake", and why does the testing guide score exactly 0?
2. A layer turns 784 inputs (a 28 × 28 image) into 128 outputs. What is the shape of W, and how many numbers are in W and b together?

Possible answers: 1. The cake recipe; the testing guide has no "cake" or "bake" counts, so its dot product with the query is 0. 2. W is 128 × 784 = 100,352 numbers; b has 128; together 100,480.

## Summary

- Documents and queries become vectors; `docs @ query` with normalisation gives cosine scores for every document at once.
- Embeddings map meaning to geometry: similar items get nearby vectors, and semantic search finds them with cosine similarity.
- A neural network layer computes W x + b followed by a simple non-linear function; training adjusts W and b.
- Least squares, PCA and the SVD reappear throughout machine learning.

## Key terms

- **Embedding:** A learned vector representation in which similar items are close together.
- **Semantic search:** Search based on embedding similarity rather than exact word matches.
- **Weight matrix:** The matrix W a neural network layer multiplies its input by.
- **Bias:** The vector b added after the multiplication in a layer.
- **ReLU:** The function max(0, z), applied component by component.
