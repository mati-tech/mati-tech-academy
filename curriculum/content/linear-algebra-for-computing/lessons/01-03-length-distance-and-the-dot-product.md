---
title: Length, distance and the dot product
module: 1
position: 3
minutes: 30
objectives:
  - Compute the length (norm) of a vector and the distance between two points
  - Make unit vectors by normalising
  - Compute and interpret the dot product
  - Measure similarity with the cosine of the angle between vectors
skills: [vectors-matrices]
sources:
  - title: "Boyd and Vandenberghe: Introduction to Applied Linear Algebra, chapter 3 (Norm and distance)"
    url: https://web.stanford.edu/~boyd/vmls/
  - title: "NumPy documentation: numpy.linalg.norm"
    url: https://numpy.org/doc/stable/reference/generated/numpy.linalg.norm.html
  - title: "scikit-learn: cosine similarity"
    url: https://scikit-learn.org/stable/modules/metrics.html#cosine-similarity
---

## Why this matters

"How far apart are these two things?" and "how similar are they?" are among the most common questions in computing: the nearest taxi, the closest matching product, the most relevant document, the customers most like this one. Three tools answer them: the **norm** (length), **distance**, and the **dot product** with its cousin, **cosine similarity**.

## Length: the norm

The length of a vector, called its **norm** and written ‖v‖, comes from Pythagoras' theorem. For `v = [3, 4]`, the arrow goes 3 along and 4 up, so its length is √(3² + 4²) = √25 = 5. In any dimension: square every component, add them, take the square root.

```python
import numpy as np

v = np.array([3, 4])
print(np.sqrt(v @ v))
print(np.linalg.norm(v))

home = np.array([1, 2])
shop = np.array([4, 6])
print(np.linalg.norm(shop - home))
```

```text
5.0
5.0
5.0
```

Notice `v @ v` (the dot product of v with itself) is exactly "square and add", so ‖v‖ = √(v · v).

## Distance

The **distance** between two points is the length of the vector between them: ‖b − a‖. From home `[1, 2]` to the shop `[4, 6]` the difference is `[3, 4]`, so the distance is 5, as the last line shows. This straight-line distance is called the **Euclidean distance**, and it works in any number of dimensions: the distance between two customers described by 10 numbers is computed the same way.

Be careful with **units and scale**. If one component is income in rubles (tens of thousands) and another is age in years, income dominates the distance completely. Machine learning usually **rescales** features first (you'll do this in the Machine Learning Foundations course).

## Unit vectors

A **unit vector** has length 1. Dividing a vector by its length gives the unit vector in the same direction; this is called **normalising**:

```python
import numpy as np

v = np.array([3, 4])
unit = v / np.linalg.norm(v)
print(unit)
print(np.linalg.norm(unit))
```

```text
[0.6 0.8]
1.0
```

Unit vectors describe pure **direction**, which is useful in graphics (which way a surface faces) and when you care about the pattern of the numbers rather than their size.

## The dot product

The **dot product** of two vectors of the same dimension multiplies matching components and adds the results:

[1, 2, 3] · [4, −5, 6] = 1×4 + 2×(−5) + 3×6 = 4 − 10 + 18 = 12

```python
import numpy as np

a = np.array([1, 2, 3])
b = np.array([4, -5, 6])
print(a @ b)            # 1*4 + 2*(-5) + 3*6
print(np.dot(a, b))

x = np.array([1, 0])
y = np.array([0, 1])
print(x @ y)            # perpendicular
```

```text
12
12
0
```

The result is a single number (a scalar). Geometrically it has a beautiful meaning:

a · b = ‖a‖ ‖b‖ cos θ

where θ is the angle between the arrows. So the sign tells you about direction:

- **Positive:** the vectors point in broadly the same direction (angle under 90°).
- **Zero:** they're **perpendicular** (at 90°), also called **orthogonal**. `[1, 0]` and `[0, 1]` give 0.
- **Negative:** they point in broadly opposite directions.

You already used the dot product as "total cost" (quantities · prices). It appears everywhere: a weighted sum is a dot product.

## Cosine similarity

Rearranging the formula gives the cosine of the angle:

cos θ = (a · b) / (‖a‖ ‖b‖)

This **cosine similarity** is between −1 and 1 and ignores length: it compares only **direction**, the pattern of the numbers. That's ideal for comparing documents of different lengths, as in this example with word counts:

```python
import numpy as np

def cosine_similarity(a, b):
    return (a @ b) / (np.linalg.norm(a) * np.linalg.norm(b))

# Word counts for the words: python, code, cake, oven
doc_a = np.array([3, 2, 0, 0])   # "python code python code python"
doc_b = np.array([1, 1, 0, 0])   # "python code"
doc_c = np.array([0, 0, 2, 3])   # a recipe

print(round(cosine_similarity(doc_a, doc_b), 3))
print(round(cosine_similarity(doc_a, doc_c), 3))

angle = np.degrees(np.arccos(cosine_similarity(np.array([1, 0]), np.array([1, 1]))))
print(round(angle, 1))
```

```text
0.981
0.0
45.0
```

Documents A and B are long and short versions of the same topic: similarity 0.981, almost 1. A and the recipe share no words: similarity 0. The last line turns a cosine back into an angle: `[1, 0]` and `[1, 1]` are 45° apart.

Real search engines and AI systems use the same idea with **embeddings**: vectors of hundreds of numbers that a model produces for each word, sentence or image (lesson 6.1).

## Common mistakes

- **Comparing raw distances between features with different scales.** Rescale first.
- **Forgetting that the dot product depends on length.** Long vectors give big dot products. To compare direction only, use cosine similarity.
- **Dividing by zero.** The zero vector has length 0, so it has no direction and no cosine similarity. Check for it in code.
- **Confusing `a * b` with `a @ b`.** Only `@` (or `np.dot`) gives the dot product.

## Try it

By hand, then with NumPy:

1. The length of `[6, 8]`.
2. The distance between `[1, 1]` and `[4, 5]`.
3. `[2, 3] · [3, −2]`. What does the result tell you?

Possible answers: 1. √(36 + 64) = 10. 2. The difference is `[3, 4]`, so the distance is 5. 3. 6 − 6 = 0: the vectors are perpendicular.

## Summary

- The norm ‖v‖ = √(v · v) is the length; the distance between points a and b is ‖b − a‖.
- Dividing by the norm gives a unit vector (pure direction).
- The dot product multiplies matching components and adds them; a · b = ‖a‖‖b‖cos θ, so zero means perpendicular.
- Cosine similarity compares directions, from −1 to 1, and is widely used for search and recommendations.

## Key terms

- **Norm:** The length of a vector.
- **Euclidean distance:** The straight-line distance between two points, ‖b − a‖.
- **Unit vector:** A vector of length 1.
- **Dot product:** The sum of the products of matching components.
- **Orthogonal:** Perpendicular; the dot product is zero.
- **Cosine similarity:** The cosine of the angle between two vectors, a measure of how similar their directions are.
