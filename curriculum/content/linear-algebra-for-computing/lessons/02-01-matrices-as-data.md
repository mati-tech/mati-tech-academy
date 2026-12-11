---
title: Matrices as data
module: 2
position: 1
minutes: 25
objectives:
  - Describe a matrix by its shape, rows, columns and entries
  - Index rows, columns and single entries in NumPy
  - Summarise a matrix along rows or columns with axis
  - Add, scale and multiply matrices element by element
skills: [vectors-matrices]
sources:
  - title: "Boyd and Vandenberghe: Introduction to Applied Linear Algebra, chapter 6 (Matrices)"
    url: https://web.stanford.edu/~boyd/vmls/
  - title: "NumPy: the absolute basics for beginners"
    url: https://numpy.org/doc/stable/user/absolute_beginners.html
---

## Why this matters

A vector holds one list of numbers; a **matrix** holds a whole table. Spreadsheets, greyscale images, the ratings of every user for every film, the distances between every pair of cities: all matrices. Matrices are also the main way to **transform** vectors (from lesson 2.2 on), but first let's get comfortable with them as data.

## Shape, rows and columns

A matrix with *m* rows and *n* columns is an **m × n** matrix ("m by n"). Rows come first, always. The number in row *i* and column *j* is called the **entry** (i, j).

A common convention in data science: **each row is one example** (a student, a customer, a photo) and **each column is one feature** (a subject, an age, a colour channel).

```python
import numpy as np

# Rows: three students. Columns: maths, physics, English
scores = np.array([
    [85, 72, 90],
    [60, 88, 75],
    [95, 91, 68],
])
print(scores.shape)
print(scores[1, 2])        # row 1, column 2 (counting from 0)
print(scores[0])           # first row: one student
print(scores[:, 0])        # first column: maths for everyone
print(scores.mean(axis=0)) # average per subject
print(scores.mean(axis=1)) # average per student
```

```text
(3, 3)
75
[85 72 90]
[85 60 95]
[80.         83.66666667 77.66666667]
[82.33333333 74.33333333 84.66666667]
```

Points to notice:

- `scores.shape` is `(rows, columns)`.
- NumPy counts from **0**: `scores[1, 2]` is the **second** student's **third** score (English, 75). Mathematics books usually count from 1; be careful when translating.
- `scores[0]` is a row; `scores[:, 0]` is a column (`:` means "all rows").
- `axis=0` works **down the rows**, giving one result per column (the average for each subject). `axis=1` works **across the columns**, giving one result per row (the average for each student). A memory aid: the axis you name is the one that disappears.

## An image is a matrix

A greyscale image is a matrix of brightness values, often 0 (black) to 255 (white):

```python
import numpy as np

# A tiny 4x4 greyscale "image": 0 = black, 255 = white
img = np.array([
    [  0,   0, 255, 255],
    [  0,   0, 255, 255],
    [255, 255,   0,   0],
    [255, 255,   0,   0],
])
print(img.shape)
print(255 - img)           # negative image
print((img // 2).max())    # darker: halve every pixel
```

```text
(4, 4)
[[255 255   0   0]
 [255 255   0   0]
 [  0   0 255 255]
 [  0   0 255 255]]
127
```

`255 - img` subtracts every pixel from 255: a photo negative, in one line. A colour photo is three such matrices (red, green and blue), stored as an array of shape `(height, width, 3)`.

## Element-by-element operations

Matrices of the **same shape** can be added and subtracted entry by entry, and any matrix can be multiplied by a scalar:

```python
import numpy as np

A = np.array([[1, 2], [3, 4]])
B = np.array([[10, 20], [30, 40]])
print(A + B)
print(2 * A)
print(A * B)    # element by element, NOT matrix multiplication
```

```text
[[11 22]
 [33 44]]
[[2 4]
 [6 8]]
[[ 10  40]
 [ 90 160]]
```

As with vectors, `A * B` multiplies matching entries. That's useful (for example applying a mask to an image), but it is **not** the matrix multiplication you'll learn next, which is written `A @ B` and means something quite different.

## Vectors as matrices

A vector can be seen as a matrix with one column (a **column vector**, n × 1) or one row (a **row vector**, 1 × n). In maths, vectors are usually columns. NumPy's one-dimensional arrays, like `np.array([1, 2, 3])` with shape `(3,)`, are neither: NumPy treats them as rows or columns depending on what makes the operation work. That's convenient, but when shapes matter you can make them explicit with `reshape(-1, 1)` for a column or `reshape(1, -1)` for a row.

## Common mistakes

- **Rows and columns swapped.** Shape is always (rows, columns), and indexing is `[row, column]`.
- **Off-by-one indexing.** NumPy's first row is row 0.
- **The wrong axis.** `axis=0` gives one value per column; `axis=1` one per row. Check the shape of the result.
- **`*` when you meant `@`.** Element-by-element versus matrix multiplication (lesson 2.2).

## Try it

Using the `scores` matrix above:

1. Which code gives the physics scores of all students?
2. Which code gives the highest score of each student?
3. Add 5 bonus points to everyone's English score only.

Possible answers:

1. `scores[:, 1]`
2. `scores.max(axis=1)` gives `[90 88 95]`.
3. `scores[:, 2] += 5` changes the English column in place (to `[95 80 73]`).

## Summary

- An m × n matrix has m rows and n columns; shape is (rows, columns), and entries are indexed `[row, column]` from 0 in NumPy.
- In data, rows are usually examples and columns features; images are matrices of pixel values.
- `axis=0` summarises down the rows (one result per column); `axis=1` across columns (one result per row).
- `+`, `-`, scalar `*` and `*` between same-shaped matrices work element by element; matrix multiplication is `@`.

## Key terms

- **Matrix:** A rectangular table of numbers.
- **Shape:** The number of rows and columns, written m × n.
- **Entry:** One number in a matrix, identified by row and column.
- **Column vector / row vector:** A matrix with one column / one row.
- **Axis:** The direction along which NumPy applies an operation such as `mean`.
