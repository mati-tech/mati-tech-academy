---
title: Eigenvectors and eigenvalues
module: 5
position: 1
minutes: 30
objectives:
  - Explain what eigenvectors and eigenvalues are, geometrically
  - Check an eigenvector by multiplying
  - Compute eigenvalues and eigenvectors with NumPy, and know when to use eigh
  - Use the largest eigenvalue's eigenvector to find a long-run steady state
skills: [matrix-decompositions]
sources:
  - title: "NumPy documentation: numpy.linalg.eig"
    url: https://numpy.org/doc/stable/reference/generated/numpy.linalg.eig.html
  - title: "NumPy documentation: numpy.linalg.eigh"
    url: https://numpy.org/doc/stable/reference/generated/numpy.linalg.eigh.html
  - title: "MIT OpenCourseWare 18.06 Linear Algebra (Gilbert Strang)"
    url: https://ocw.mit.edu/courses/mathematics/18-06-linear-algebra-spring-2010/pages/syllabus/
---

## Why this matters

Most vectors change direction when a matrix acts on them. A few special ones don't: the matrix only stretches or shrinks them. These **eigenvectors** reveal the "natural directions" of a transformation, and they turn up everywhere: the steady state of a system that changes year after year, Google's original PageRank, the vibration modes of a bridge, the main directions in data (PCA, lesson 5.3), and the stability of simulations and control systems.

## The definition

A non-zero vector v is an **eigenvector** of a square matrix A if

A v = λ v

for some number λ (the Greek letter lambda), called its **eigenvalue**. In words: multiplying by A just scales v by λ. If λ = 3, the vector triples; if λ = 0.5, it halves; if λ is negative, it flips around.

## See it by multiplying

Take A = [[2, 1], [1, 2]] and try three vectors:

```python
import numpy as np

A = np.array([[2, 1],
              [1, 2]])
print(A @ np.array([1, 1]))
print(A @ np.array([1, -1]))
print(A @ np.array([1, 0]))
```

```text
[3 3]
[ 1 -1]
[2 1]
```

- `[1, 1]` became `[3, 3]` = 3 × `[1, 1]`: an eigenvector with eigenvalue **3**.
- `[1, −1]` stayed `[1, −1]` = 1 × `[1, −1]`: an eigenvector with eigenvalue **1**.
- `[1, 0]` became `[2, 1]`: a different direction, so it's not an eigenvector.

Geometrically, this matrix stretches the plane by 3 along the diagonal direction `[1, 1]` and leaves the direction `[1, −1]` alone. Any other vector is a mix of those two directions, which is why it gets turned.

Any multiple of an eigenvector is also an eigenvector (`[2, 2]` works just as well as `[1, 1]`), so what matters is the **direction**. Software usually returns eigenvectors with length 1.

## Computing them with NumPy

```python
import numpy as np

A = np.array([[2, 1],
              [1, 2]])
values, vectors = np.linalg.eigh(A)    # eigh: for symmetric matrices
print(values)
print(np.round(vectors, 4))
v = vectors[:, 1]                       # the eigenvector for eigenvalue 3
print(np.round(A @ v, 4), np.round(values[1] * v, 4))
```

```text
[1. 3.]
[[-0.7071  0.7071]
 [ 0.7071  0.7071]]
[2.1213 2.1213] [2.1213 2.1213]
```

- The eigenvalues are 1 and 3, as we found by hand.
- The eigenvectors are the **columns** of `vectors`: `[−0.7071, 0.7071]` (that's `[−1, 1]` scaled to length 1) for eigenvalue 1, and `[0.7071, 0.7071]` for eigenvalue 3.
- The last line confirms A v = λ v.

Two NumPy functions:

- **`np.linalg.eigh`** for **symmetric** matrices (A = Aᵀ), which are very common: covariance matrices, distance-based matrices, AᵀA. It's faster, always returns real numbers, and sorts eigenvalues from smallest to largest.
- **`np.linalg.eig`** for general square matrices. Eigenvalues can then be complex numbers (a pure rotation, for example, turns every direction, so it has no real eigenvectors), and the order isn't sorted.

Eigenvectors are only determined up to their sign: on another computer or NumPy version you may see `[0.7071, −0.7071]` instead of `[−0.7071, 0.7071]`. Both are correct.

## Application: where does it settle?

Each year in a region, 10% of city residents move to the countryside and 20% of country residents move to the city. Write the population shares as a vector `[city, country]`. One year later, the new shares are M times the old ones:

M = [[0.9, 0.2], [0.1, 0.8]]

(Column 1: of the city people, 90% stay and 10% leave. Column 2: of the country people, 20% move to the city and 80% stay.)

What happens after many years? You can simply apply M repeatedly, or use eigenvectors:

```python
import numpy as np

# Each year: 90% of city people stay, 10% move out;
# 20% of country people move to the city, 80% stay.
M = np.array([[0.9, 0.2],
              [0.1, 0.8]])
pop = np.array([0.5, 0.5])        # 50% city, 50% country
for year in range(50):
    pop = M @ pop
print(np.round(pop, 4))

values, vectors = np.linalg.eig(M)
values, vectors = values.real, vectors.real
print(np.round(values, 4))
steady = vectors[:, np.argmax(values)]
print(np.round(steady / steady.sum(), 4))
```

```text
[0.6667 0.3333]
[1.  0.7]
[0.6667 0.3333]
```

After 50 years, two-thirds of people live in the city. The eigenvector for eigenvalue **1** gives the same answer directly: a state that M doesn't change (M v = 1 · v) is a **steady state**. The other eigenvalue, 0.7, tells you how fast the system settles: the difference from the steady state shrinks by a factor of 0.7 each year. (Matrices like M, whose columns add up to 1, always have an eigenvalue of 1.) We take `.real` because `eig` can return complex numbers in general; here the imaginary parts are zero. Dividing by the sum turns the eigenvector into shares that add to 1.

This is the same idea behind Google's original PageRank: a web surfer clicking links forever, and the long-run share of time spent on each page, which is the eigenvector of a huge "link" matrix.

## Common mistakes

- **Reading eigenvectors as rows.** They're the **columns** of the returned matrix.
- **Matching values and vectors wrongly.** `values[i]` belongs to `vectors[:, i]`.
- **Using `eig` on symmetric matrices.** `eigh` is faster, real, and sorted.
- **Worrying about signs.** v and −v are both eigenvectors.
- **Expecting every matrix to have real eigenvectors.** Rotations don't, and `eig` returns complex numbers for them.

## Try it

1. Is `[1, 2]` an eigenvector of [[3, 1], [0, 2]]? Multiply and see.
2. Find the eigenvalues of the diagonal matrix [[4, 0], [0, −1]] without NumPy. What are the eigenvectors?
3. A matrix has eigenvalues 1.2 and 0.5. Applied many times to a typical vector, what happens to its length?

Possible answers: 1. [[3, 1], [0, 2]] @ [1, 2] = [5, 4], not a multiple of [1, 2], so no. 2. The eigenvalues of a diagonal matrix are its diagonal entries, 4 and −1, with eigenvectors `[1, 0]` and `[0, 1]`. 3. It grows without limit, because the 1.2 direction keeps growing by 20% each time, while the 0.5 part dies out.

## Summary

- An eigenvector v of A satisfies A v = λ v: A only scales it, by the eigenvalue λ.
- Check an eigenvector by multiplying; any non-zero multiple is also an eigenvector.
- Use `np.linalg.eigh` for symmetric matrices and `np.linalg.eig` otherwise; eigenvectors are the columns.
- The eigenvector for eigenvalue 1 of a transition matrix is its steady state; eigenvalues tell you what grows, shrinks or settles.

## Key terms

- **Eigenvector:** A non-zero vector whose direction a matrix doesn't change.
- **Eigenvalue:** The factor λ by which an eigenvector is scaled.
- **Steady state:** A state a system stays in once reached; an eigenvector with eigenvalue 1.
- **Transition matrix:** A matrix that moves shares or probabilities from one step to the next; its columns add up to 1.
