---
title: Combining transformations
module: 4
position: 2
minutes: 25
objectives:
  - Combine transformations by multiplying their matrices
  - "Get the order right: the matrix applied first goes on the right"
  - Represent translations with homogeneous coordinates
  - Build a single matrix that rotates and then moves a shape
skills: [linear-transformations]
sources:
  - title: "Boyd and Vandenberghe: Introduction to Applied Linear Algebra, chapter 10 (Matrix multiplication: composition)"
    url: https://web.stanford.edu/~boyd/vmls/
  - title: "MIT OpenCourseWare 18.06 Linear Algebra (Gilbert Strang)"
    url: https://ocw.mit.edu/courses/mathematics/18-06-linear-algebra-spring-2010/pages/syllabus/
---

## Why this matters

A game character walks forward, turns, and her arm swings relative to her body, which moves relative to the world. A robot arm has several joints, each rotating relative to the one before. Graphics and robotics handle this by **chaining** transformations. Matrices make chaining easy: combining transformations is just matrix multiplication. And this is where the order of multiplication from lesson 2.2 starts to matter in a very visible way.

## Composition is multiplication

Apply S (scale x by 2), then R (rotate by 90°), to the point p = (1, 1):

```python
import numpy as np

theta = np.radians(90)
R = np.array([[np.cos(theta), -np.sin(theta)],
              [np.sin(theta),  np.cos(theta)]])
S = np.array([[2, 0],
              [0, 1]])
p = np.array([1, 1])
print(np.round(R @ (S @ p), 6))   # scale first, then rotate
print(np.round((R @ S) @ p, 6))   # same, as one matrix
print(np.round(S @ (R @ p), 6))   # rotate first, then scale
```

```text
[-1.  2.]
[-1.  2.]
[-2.  1.]
```

- `R @ (S @ p)`: S first makes (2, 1), then R rotates it to (−1, 2).
- `(R @ S) @ p` gives the same point: the product **R @ S** is a single matrix that does "S then R". Combine them once, then apply that one matrix to a million points: much faster than applying two.
- `S @ (R @ p)`: rotating first and then scaling gives (−2, 1), a different answer.

**The rule:** the transformation applied **first** is the one written on the **right**, nearest the vector. R @ S means "first S, then R". Read matrix products right to left.

## Translations: homogeneous coordinates

A 2 × 2 matrix can't move the origin, so it can't translate (shift) shapes. Graphics systems solve this with a neat trick: add a third coordinate that is always 1. The point (x, y) becomes (x, y, 1), called **homogeneous coordinates**, and transformations become 3 × 3 matrices:

- **Translation** by (tx, ty): [[1, 0, tx], [0, 1, ty], [0, 0, 1]]
- **Rotation**, **scaling** and the rest: put the 2 × 2 matrix in the top-left corner, 0s in the rest of the last row and column, and 1 in the bottom-right.

Multiply out the translation and you'll see why it works: the 1 in the third coordinate picks up tx and ty and adds them.

```python
import numpy as np

def translate(tx, ty):
    return np.array([[1, 0, tx],
                     [0, 1, ty],
                     [0, 0, 1]])

def rotate(degrees):
    t = np.radians(degrees)
    return np.array([[np.cos(t), -np.sin(t), 0],
                     [np.sin(t),  np.cos(t), 0],
                     [0, 0, 1]])

p = np.array([1, 0, 1])          # the point (1, 0) in homogeneous coordinates
print(translate(3, 2) @ p)
M = translate(3, 2) @ rotate(90)  # rotate first, then move
print(np.round(M @ p, 6))
```

```text
[4 2 1]
[3. 3. 1.]
```

- Translating (1, 0) by (3, 2) gives (4, 2); the last 1 just stays.
- M rotates (1, 0) by 90° to (0, 1), then moves it by (3, 2) to (3, 3). One matrix does both.

This is exactly how graphics libraries and game engines work. In 3D they use 4 × 4 matrices with a fourth coordinate of 1, and every object, camera and light has a transformation matrix.

### Rotating around a point other than the origin

To rotate a shape around its own centre c: translate c to the origin, rotate, translate back. As one matrix: translate(c) @ rotate(θ) @ translate(−c). Remember to read it right to left: first move to the origin, then rotate, then move back.

## Undoing a chain

To undo "A then B" (the matrix BA), you undo B first, then A: (BA)⁻¹ = A⁻¹B⁻¹. It's like getting dressed and undressed: last thing on is the first thing off.

## Common mistakes

- **Multiplying in the wrong order.** Write the first transformation on the right.
- **Forgetting the 1 in homogeneous coordinates**, or using 0: with 0, translations have no effect (which is actually how directions, rather than points, are stored).
- **Rotating around the wrong point.** A rotation matrix turns around the origin; move the shape first if you need another centre.
- **Combining matrices from different conventions.** Some libraries use row vectors and multiply on the right (`p @ M`), which reverses every order. Check the library's documentation.

## Try it

1. In homogeneous coordinates, which matrix moves points 5 left and 1 up?
2. You want to scale a shape by 2 and then move it by (10, 0). Which product of `scale` and `translate` matrices do you need?
3. A point (2, 3) is moved by (1, 1) and then moved by (−1, −1). Which single matrix does both?

Possible answers: 1. [[1, 0, −5], [0, 1, 1], [0, 0, 1]]. 2. `translate(10, 0) @ scale(2)`, with the scale on the right because it happens first. 3. The identity matrix: the two moves cancel out.

## Summary

- Combining transformations is matrix multiplication; the product is one matrix doing both.
- The first transformation goes on the right: R @ S means "S, then R". Order matters.
- Homogeneous coordinates (x, y, 1) and 3 × 3 matrices make translations work like other transformations; 3D graphics uses 4 × 4.
- To rotate around a point c: translate(c) @ rotate(θ) @ translate(−c).

## Key terms

- **Composition:** Applying one transformation after another.
- **Homogeneous coordinates:** Coordinates with an extra 1 at the end, so translations can be written as matrices.
- **Translation:** Moving every point by the same vector.
- **Affine transformation:** A linear transformation followed by a translation.
