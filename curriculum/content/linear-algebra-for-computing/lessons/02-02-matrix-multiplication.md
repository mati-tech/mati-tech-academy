---
title: Matrix multiplication
module: 2
position: 2
minutes: 30
objectives:
  - Multiply a matrix by a vector, as dot products of rows
  - Multiply two matrices by hand and with @
  - Check that shapes are compatible before multiplying
  - Explain why AB and BA are usually different
skills: [vectors-matrices]
sources:
  - title: "Boyd and Vandenberghe: Introduction to Applied Linear Algebra, chapter 10 (Matrix multiplication)"
    url: https://web.stanford.edu/~boyd/vmls/
  - title: "NumPy documentation: numpy.matmul (the @ operator)"
    url: https://numpy.org/doc/stable/reference/generated/numpy.matmul.html
---

## Why this matters

Matrix multiplication is the most important operation in this course. It computes all the totals of a price list for several shops at once, rotates every corner of a 3D model, applies one layer of a neural network, and much more. Modern graphics cards and AI chips are, at heart, machines for multiplying matrices very fast.

The rule looks strange at first, but it's built from something you already know: the dot product.

## Matrix times vector

Two shops sell bread, milk and eggs at different prices. Each **row** is a shop; each **column** a product. Dina's basket is a vector of quantities:

```python
import numpy as np

# Prices per item in two shops (rows) for bread, milk, eggs (columns)
prices = np.array([
    [60, 95, 130],   # shop A
    [55, 99, 125],   # shop B
])
basket = np.array([2, 3, 1])
print(prices @ basket)
```

```text
[535 532]
```

Each result is the dot product of **one row** with the vector:

- Shop A: 60×2 + 95×3 + 130×1 = 535
- Shop B: 55×2 + 99×3 + 125×1 = 532

So a matrix times a vector gives a new vector with **one number per row**. A 2 × 3 matrix times a 3-vector gives a 2-vector.

## Matrix times matrix

To multiply two matrices, do the same thing for **every column** of the second matrix. Entry (i, j) of the product is the dot product of **row i of A** with **column j of B**.

By hand:

A = [[1, 2], [3, 4]] and B = [[5, 6], [7, 8]]

- Row 1 · column 1: 1×5 + 2×7 = 19
- Row 1 · column 2: 1×6 + 2×8 = 22
- Row 2 · column 1: 3×5 + 4×7 = 43
- Row 2 · column 2: 3×6 + 4×8 = 50

So AB = [[19, 22], [43, 50]]. Check with NumPy, and also try the other order:

```python
import numpy as np

A = np.array([[1, 2],
              [3, 4]])
B = np.array([[5, 6],
              [7, 8]])
print(A @ B)
print(B @ A)
```

```text
[[19 22]
 [43 50]]
[[23 34]
 [31 46]]
```

**AB and BA are different.** Unlike ordinary numbers, matrix multiplication is generally **not commutative**: the order matters. (Other familiar rules do hold: A(BC) = (AB)C, and A(B + C) = AB + AC.)

Here's the rule written as plain Python, to make the "row times column" idea concrete:

```python
def matmul(A, B):
    rows, inner, cols = len(A), len(B), len(B[0])
    assert len(A[0]) == inner, "inner sizes must match"
    return [[sum(A[i][k] * B[k][j] for k in range(inner)) for j in range(cols)]
            for i in range(rows)]

print(matmul([[1, 2], [3, 4]], [[5, 6], [7, 8]]))
```

```text
[[19, 22], [43, 50]]
```

In real code always use `@`: NumPy's version is many times faster and handles large matrices well.

## The shape rule

You can multiply A (m × **n**) by B (**n** × p) only when the **inner** numbers match. The result has the **outer** shape, m × p:

(m × **n**) @ (**n** × p) → (m × p)

```python
import numpy as np

A = np.ones((2, 3))
B = np.ones((3, 4))
print((A @ B).shape)
try:
    B @ A
except ValueError as e:
    print("ValueError:", e)
```

```text
(2, 4)
ValueError: matmul: Input operand 1 has a mismatch in its core dimension 0, with gufunc signature (n?,k),(k,m?)->(n?,m?) (size 2 is different from 4)
```

(2 × 3) @ (3 × 4) works and gives 2 × 4. (3 × 4) @ (2 × 3) doesn't: the inner sizes 4 and 2 differ. The error message is long, but the last part says exactly that. **Writing the shapes down before multiplying** is the best habit you can build.

## Many baskets at once

Put three weekly baskets in the **columns** of a matrix, and one multiplication gives every shop's price for every basket:

```python
import numpy as np

prices = np.array([[60, 95, 130],    # shop A
                   [55, 99, 125]])   # shop B
# Columns: three different weekly baskets
baskets = np.array([[2, 1, 0],
                    [3, 4, 2],
                    [1, 2, 1]])
print(prices @ baskets)
```

```text
[[535 700 320]
 [532 701 323]]
```

Row = shop, column = basket. Shop B is cheaper for basket 1 but more expensive for baskets 2 and 3. Shapes: (2 × 3) @ (3 × 3) → (2 × 3).

## Common mistakes

- **Using `*` instead of `@`.** `*` multiplies element by element, a completely different result.
- **Assuming AB = BA.** Order matters; write the matrices in the order the problem needs.
- **Not checking shapes.** Write (m × n)(n × p) before you code; the inner numbers must match.
- **Mixing up rows and columns in your data.** If products are columns in the price matrix, the basket must list products in the same order.

## Try it

By hand, then check with `@`:

1. [[2, 0], [1, 3]] @ [4, 5]
2. [[1, 2, 3]] (shape 1 × 3) @ [[1], [0], [2]] (shape 3 × 1). What shape is the result?
3. Can you multiply a 3 × 2 matrix by a 3 × 2 matrix?

Possible answers: 1. [2×4 + 0×5, 1×4 + 3×5] = [8, 19]. 2. 1×1 + 2×0 + 3×2 = 7, as a 1 × 1 matrix `[[7]]`. 3. No: the inner sizes are 2 and 3.

## Summary

- Matrix × vector: the dot product of each row with the vector, one result per row.
- Matrix × matrix: entry (i, j) is row i of A dotted with column j of B.
- (m × n) @ (n × p) → (m × p): the inner sizes must match.
- Matrix multiplication is not commutative: AB is usually not BA.
- Use `@` in NumPy; `*` is element-by-element.

## Key terms

- **Matrix multiplication:** Combining two matrices by taking dot products of rows of the first with columns of the second.
- **Inner dimensions:** The two middle numbers in (m × n)(n × p), which must be equal.
- **Commutative:** An operation where order doesn't matter; matrix multiplication isn't.
- **@ operator:** Python's operator for matrix multiplication, implemented by NumPy.
