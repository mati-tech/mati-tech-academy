---
title: Matrices as transformations
module: 4
position: 1
minutes: 25
objectives:
  - Apply a 2 × 2 matrix to points and shapes
  - Build matrices that scale, rotate, shear and reflect
  - Read a matrix's effect from where it sends the basis vectors
skills: [linear-transformations]
sources:
  - title: "MIT OpenCourseWare 18.06 Linear Algebra (Gilbert Strang)"
    url: https://ocw.mit.edu/courses/mathematics/18-06-linear-algebra-spring-2010/pages/syllabus/
  - title: "Boyd and Vandenberghe: Introduction to Applied Linear Algebra, chapter 7 (Matrix examples: geometric transformations)"
    url: https://web.stanford.edu/~boyd/vmls/
---

## Why this matters

So far a matrix has been a table of data. The other way to see a matrix, and the one that makes linear algebra click, is as a **function that moves points**: multiply a point by the matrix and you get the new point. Every 2D and 3D game, CAD program, map app and robot arm uses matrices this way, applying the same matrix to thousands of points at once.

## Moving every point at once

Store the corners of a shape as the **columns** of a matrix. The unit square has corners (0, 0), (1, 0), (1, 1) and (0, 1). One matrix multiplication moves all four:

```python
import numpy as np

square = np.array([[0, 1, 1, 0],
                   [0, 0, 1, 1]])   # corners as columns
scale = np.array([[2, 0],
                  [0, 3]])
print(scale @ square)

theta = np.radians(90)
rotate = np.array([[np.cos(theta), -np.sin(theta)],
                   [np.sin(theta),  np.cos(theta)]])
print(np.round(rotate @ np.array([1, 0]), 6))

shear = np.array([[1, 1],
                  [0, 1]])
print(shear @ square)

reflect_x = np.array([[1, 0], [0, -1]])
print(reflect_x @ np.array([2, 5]))
```

```text
[[0 2 2 0]
 [0 0 3 3]]
[0. 1.]
[[0 1 2 1]
 [0 0 1 1]]
[ 2 -5]
```

What each one did:

| Transformation | Matrix | Effect |
| --- | --- | --- |
| Scale | [[sx, 0], [0, sy]] | Stretches by sx horizontally and sy vertically. The square became a 2 × 3 rectangle. |
| Rotation by angle θ (anticlockwise) | [[cos θ, −sin θ], [sin θ, cos θ]] | Turns around the origin. (1, 0) rotated by 90° landed on (0, 1). |
| Shear | [[1, k], [0, 1]] | Slides each point sideways in proportion to its height: the square became a slanted parallelogram. |
| Reflection in the x-axis | [[1, 0], [0, −1]] | Flips up and down: (2, 5) became (2, −5). |

`np.round` is there because cos 90° computed in floating point is 6.1 × 10⁻¹⁷, not exactly 0.

Two facts to remember: all of these keep the **origin** fixed (the matrix times the zero vector is always zero), and straight lines stay straight. That's what "linear" means geometrically. Moving the whole shape somewhere else (a **translation**) is not a linear transformation; lesson 4.2 shows the standard trick for it.

## The key insight: look at the columns

Here's the most useful fact about any matrix: **its columns are where the basis vectors go.**

```python
import numpy as np

M = np.array([[2, -1],
              [1,  3]])
print(M @ np.array([1, 0]))
print(M @ np.array([0, 1]))
```

```text
[2 1]
[-1  3]
```

M sends `[1, 0]` to its first column `[2, 1]`, and `[0, 1]` to its second column `[−1, 3]`. Since every vector is a combination x·[1, 0] + y·[0, 1] (lesson 1.2), and the transformation keeps combinations, **every** vector goes to x·(first column) + y·(second column). So you can read a matrix by looking at its columns, and you can **build** a matrix by deciding where the basis vectors should go.

Example: you want a transformation that sends `[1, 0]` to `[0, 1]` and `[0, 1]` to `[−1, 0]`. Put those as columns: [[0, −1], [1, 0]]. That's the 90° rotation, the same matrix as the formula gives.

## Determinants again

Lesson 3.3's determinant tells you the area factor of a transformation. The scale matrix above has det = 2 × 3 = 6 (the square's area went from 1 to 6). Rotations have det = 1 (area unchanged), the shear has det = 1 (the parallelogram has the same area as the square), and the reflection has det = −1 (same area, flipped).

## Common mistakes

- **Storing points as rows, then multiplying `M @ points`.** With points as rows, use `points @ M.T` instead, or store them as columns. Check the shapes.
- **Degrees in trigonometric functions.** `np.cos` expects radians; convert with `np.radians`.
- **Rotating clockwise by accident.** The standard formula rotates anticlockwise for positive angles.
- **Expecting a matrix to move the origin.** Linear transformations can't; translations need lesson 4.2.

## Try it

1. Which matrix doubles every x coordinate and leaves y alone?
2. Which matrix reflects points in the line y = x (swapping x and y)? Build it from where `[1, 0]` and `[0, 1]` go.
3. Rotate the point (2, 0) by 30° anticlockwise, by hand with cos 30° ≈ 0.866 and sin 30° = 0.5, then with NumPy.

Possible answers: 1. [[2, 0], [0, 1]]. 2. `[1, 0]` goes to `[0, 1]` and `[0, 1]` to `[1, 0]`, so the matrix is [[0, 1], [1, 0]]. 3. (2 × 0.866, 2 × 0.5) ≈ (1.732, 1.0).

## Summary

- A matrix moves points: multiply a point (or a matrix of points stored as columns) by it.
- Standard 2D matrices: scale [[sx, 0], [0, sy]], rotation [[cos θ, −sin θ], [sin θ, cos θ]], shear [[1, k], [0, 1]], reflections like [[1, 0], [0, −1]].
- The columns of a matrix are the images of the basis vectors; use this to read and build matrices.
- Linear transformations keep the origin fixed and lines straight; |det| is their area factor.

## Key terms

- **Linear transformation:** A function on vectors that keeps sums and scalar multiples; represented by a matrix.
- **Rotation matrix:** A matrix that turns vectors around the origin by a fixed angle.
- **Shear:** A transformation that slides points sideways in proportion to their distance from an axis.
- **Reflection:** A transformation that mirrors points across a line.
- **Radian:** The unit of angle used by NumPy; 180° = π radians.
