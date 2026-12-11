---
title: Span, basis and linear independence
module: 4
position: 3
minutes: 25
objectives:
  - Describe the span of a set of vectors
  - Test vectors for linear independence using rank
  - Explain what a basis is and why its size is the dimension
  - Find a vector's coordinates in a different basis
skills: [linear-transformations, vectors-matrices]
sources:
  - title: "MIT OpenCourseWare 18.06 Linear Algebra (Gilbert Strang)"
    url: https://ocw.mit.edu/courses/mathematics/18-06-linear-algebra-spring-2010/pages/syllabus/
  - title: "Boyd and Vandenberghe: Introduction to Applied Linear Algebra, chapter 5 (Linear independence)"
    url: https://web.stanford.edu/~boyd/vmls/
---

## Why this matters

These three words, span, basis and independence, describe how much information a set of vectors really carries. They explain why some systems have no unique solution (lesson 3.2), why some data columns are redundant (a "total" column that's the sum of others adds nothing), and why data can often be compressed into fewer numbers (lesson 5.3). They also appear in every machine learning and graphics text.

## Span: what you can build

The **span** of a set of vectors is everything you can make from them as linear combinations (scale each one and add).

- The span of `[1, 0]` alone is the x-axis: all vectors `[t, 0]`.
- The span of `[1, 0]` and `[0, 1]` is the whole plane: every 2D vector.
- The span of `[1, 2]` and `[2, 4]` is just a line through the origin, because the second vector points the same way as the first and adds nothing new.

## Linear independence

Vectors are **linearly independent** if none of them can be built from the others. If one can, they're **dependent**: at least one is redundant.

`a = [1, 2, 3]` and `b = [2, 4, 6]` are dependent (b = 2a). Add `c = [0, 1, 1]`, which isn't a multiple of a: now a and c are independent, but the three together are still dependent because b is redundant.

The practical test: put the vectors as columns of a matrix and compute its **rank**. They're independent exactly when the rank equals the number of vectors.

```python
import numpy as np

a = np.array([1, 2, 3])
b = np.array([2, 4, 6])
c = np.array([0, 1, 1])
print(np.linalg.matrix_rank(np.column_stack([a, b])))
print(np.linalg.matrix_rank(np.column_stack([a, c])))
print(np.linalg.matrix_rank(np.column_stack([a, b, c])))
```

```text
1
2
2
```

- a, b: rank 1 with 2 vectors, so dependent.
- a, c: rank 2 with 2 vectors, so independent.
- a, b, c: rank 2 with 3 vectors, so dependent. The span of all three is only a plane.

`np.column_stack` puts 1D arrays side by side as columns.

The rank of a matrix (lesson 3.2) is therefore the number of independent columns, which is also the dimension of the span of its columns. In data terms: if a spreadsheet's columns have rank 4 but there are 5 columns, one column can be computed from the others.

## Basis and dimension

A **basis** of a space is a set of vectors that is independent **and** spans the whole space: just enough vectors, with no redundancy. Every vector in the space can then be written as a combination of the basis vectors in exactly **one** way.

- `[1, 0]` and `[0, 1]` (the **standard basis**) are a basis of the plane.
- `[1, 1]` and `[1, −1]` are also a basis of the plane: independent, and they span it.
- Any basis of the plane has exactly 2 vectors; any basis of 3D space has exactly 3. That number is the **dimension**.

### Coordinates in another basis

Choosing a different basis is like describing locations with different directions: "3 blocks north-east and 2 blocks north-west" instead of "5 east and 1 north". To find the coordinates of v in a basis b1, b2, solve c1·b1 + c2·b2 = v. With b1 and b2 as the columns of a matrix B, that's the system B c = v:

```python
import numpy as np

# Express v in the basis b1, b2: find c1, c2 with c1*b1 + c2*b2 = v
b1 = np.array([1, 1])
b2 = np.array([1, -1])
v = np.array([5, 1])
B = np.column_stack([b1, b2])
coords = np.linalg.solve(B, v)
print(coords)
print(coords[0] * b1 + coords[1] * b2)
```

```text
[3. 2.]
[5. 1.]
```

So v = 3·b1 + 2·b2: the same vector, described with different coordinates. Changing basis is at the heart of many techniques: graphics switches between object, world and camera coordinates; signal processing (like JPEG and MP3) uses bases of waves; PCA (lesson 5.3) finds the basis that describes data best.

## Common mistakes

- **Checking independence by looking for multiples only.** Three vectors can be dependent without any two being multiples (like the rows of [[1, 2, 3], [4, 5, 6], [7, 8, 9]]). Use the rank.
- **Thinking a basis must be the standard one.** Any independent set that spans the space is a basis.
- **Too many vectors.** More than n vectors in n-dimensional space are always dependent.
- **Rows versus columns.** Put the vectors as columns (`np.column_stack`) when testing them.

## Try it

1. Are `[1, 2]` and `[3, 6]` independent? What is their span?
2. Are `[1, 0, 0]`, `[0, 1, 0]` and `[1, 1, 0]` a basis of 3D space? Why or why not?
3. Find the coordinates of `[4, 2]` in the basis `[1, 1]`, `[1, −1]`.

Possible answers: 1. No, `[3, 6]` = 3 × `[1, 2]`; their span is the line through the origin in the direction `[1, 2]`. 2. No: the third is the sum of the first two (rank 2), and none of them has a z component, so they can't build `[0, 0, 1]`. 3. Solve c1 + c2 = 4 and c1 − c2 = 2: c1 = 3, c2 = 1.

## Summary

- The span of vectors is everything you can build from them with linear combinations.
- Vectors are independent if none can be built from the others; test with rank (rank = number of vectors).
- A basis is an independent set that spans the space; every basis of a space has the same size, the dimension.
- Coordinates in another basis come from solving B c = v with the basis vectors as the columns of B.

## Key terms

- **Span:** The set of all linear combinations of some vectors.
- **Linearly independent:** No vector in the set is a linear combination of the others.
- **Basis:** An independent set of vectors that spans the space.
- **Dimension:** The number of vectors in any basis of a space.
- **Coordinates:** The coefficients that express a vector in terms of a basis.
