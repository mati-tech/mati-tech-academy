---
title: Vectors and vector arithmetic
module: 1
position: 2
minutes: 25
objectives:
  - Picture a vector as a point and as an arrow
  - Add, subtract and scale vectors by hand and in NumPy
  - Avoid the Python list trap with + and *
  - Write a vector as a linear combination of other vectors
skills: [vectors-matrices]
sources:
  - title: "Boyd and Vandenberghe: Introduction to Applied Linear Algebra, chapter 1 (Vectors)"
    url: https://web.stanford.edu/~boyd/vmls/
  - title: "NumPy: the absolute basics for beginners"
    url: https://numpy.org/doc/stable/user/absolute_beginners.html
---

## Why this matters

Almost every piece of data a program handles can be written as a vector: a point on a map (2 numbers), a colour (red, green, blue), a shopping basket (how many of each product), a customer (age, income, number of orders), a word in a language model (hundreds of numbers). Once data is in vector form, a handful of operations let you combine, compare and transform it.

## What a vector is

A **vector** is an ordered list of numbers. The numbers are its **components** (or entries), and how many there are is its **dimension**. `[2, 3]` is a 2-dimensional vector; `[60, 95, 130]` is 3-dimensional.

For 2D and 3D vectors there are two useful pictures:

- **A point:** `[2, 3]` is the point 2 along and 3 up.
- **An arrow** from the origin `[0, 0]` to that point. The arrow picture is helpful because it shows **direction** and **length**, and you can slide an arrow anywhere without changing it.

In higher dimensions you can't draw the picture, but every rule you learn in 2D still works.

## Adding, subtracting and scaling

All three work **component by component**:

- **Addition:** `[2, 3] + [4, -1] = [2 + 4, 3 + (-1)] = [6, 2]`. As arrows: put the second arrow at the tip of the first; the sum goes from the start to the end.
- **Subtraction:** `[2, 3] − [4, −1] = [−2, 4]`. `b − a` is the arrow from the tip of `a` to the tip of `b`: the "difference" or displacement.
- **Scalar multiplication:** `3 × [2, 3] = [6, 9]`. A single number is called a **scalar**; multiplying stretches the arrow (by 3 here). A negative scalar flips it around.

You can only add or subtract vectors of the **same dimension**.

In NumPy:

```python
import numpy as np

a = np.array([2, 3])
b = np.array([4, -1])

print(a + b)
print(a - b)
print(3 * a)
print(a * b)
print(a.shape, a.ndim)
```

```text
[6 2]
[-2  4]
[6 9]
[ 8 -3]
(2,) 1
```

`a * b` multiplies component by component (2×4, 3×(−1)). That's sometimes useful, but it is **not** the dot product (lesson 1.3). `a.shape` is `(2,)`: a one-dimensional array with 2 components.

## The Python list trap

Python lists look like vectors, but they don't do vector arithmetic:

```python
a = [2, 3]
b = [4, -1]
print(a + b)
print(3 * a)
```

```text
[2, 3, 4, -1]
[2, 3, 2, 3, 2, 3]
```

`+` joins lists and `*` repeats them. No error, just wrong maths. Always convert to arrays with `np.array(...)` before calculating.

## A practical example: shopping

```python
import numpy as np

# Prices in rubles: bread, milk, eggs (10 pcs)
prices = np.array([60, 95, 130])
week1 = np.array([2, 3, 1])     # how many of each Dina bought
week2 = np.array([1, 4, 2])

total_items = week1 + week2
print(total_items)
print(prices * 1.1)             # all prices up by 10%
print(week1 @ prices)          # what week 1 cost
```

```text
[3 7 3]
[ 66.  104.5 143. ]
535
```

The last line uses `@`, which for two vectors is the dot product: 2×60 + 3×95 + 1×130 = 535 rubles. Notice how much work one line does; with a thousand products it would still be one line.

## Linear combinations

Scaling vectors and adding them gives a **linear combination**. With the two **standard basis vectors** `u = [1, 0]` (one step right) and `v = [0, 1]` (one step up):

```python
import numpy as np

u = np.array([1, 0])
v = np.array([0, 1])
w = 3 * u + 2 * v
print(w)
```

```text
[3 2]
```

Every 2D vector is a combination of `u` and `v`: `[x, y] = x·u + y·v`. This simple idea grows into one of the central topics of the course (lesson 4.3): which vectors can you build from a given set?

## Common mistakes

- **Using lists instead of arrays.** `+` concatenates, `*` repeats.
- **Mixing dimensions.** `[1, 2] + [1, 2, 3]` makes no sense; NumPy raises an error.
- **Confusing `*` with the dot product.** `a * b` gives a vector; `a @ b` gives one number.
- **Mixing units.** Adding rubles to kilograms gives a meaningless vector, even if the code runs.

## Try it

By hand, then check with NumPy:

1. `[1, 4] + [3, −2]`
2. `2 × [1, 4] − [3, −2]`
3. A robot is at `[2, 5]` and must go to `[7, 1]`. Which vector describes the move?

Possible answers: 1. `[4, 2]`. 2. `[2, 8] − [3, −2] = [−1, 10]`. 3. `[7, 1] − [2, 5] = [5, −4]`: five right, four down.

## Summary

- A vector is an ordered list of numbers: a point or an arrow in 2D and 3D.
- Add, subtract and scale component by component; vectors must have the same dimension.
- Use NumPy arrays: Python lists concatenate with `+` and repeat with `*`.
- A linear combination is a sum of scaled vectors; every 2D vector combines `[1, 0]` and `[0, 1]`.

## Key terms

- **Component:** One number in a vector.
- **Dimension:** How many components a vector has.
- **Scalar:** A single number, used to scale vectors.
- **Linear combination:** A sum of vectors each multiplied by a scalar.
- **Standard basis vectors:** `[1, 0]` and `[0, 1]` in 2D (and `[1, 0, 0]`, `[0, 1, 0]`, `[0, 0, 1]` in 3D).
