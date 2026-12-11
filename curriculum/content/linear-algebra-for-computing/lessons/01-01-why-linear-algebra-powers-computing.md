---
title: Why linear algebra powers computing
module: 1
position: 1
minutes: 20
preview: true
objectives:
  - Name everyday systems built on linear algebra
  - Explain what "linear" means in linear algebra
  - Install NumPy and run a first calculation
  - Describe how this course mixes hand calculation with code
skills: [vectors-matrices]
sources:
  - title: "Stephen Boyd and Lieven Vandenberghe: Introduction to Applied Linear Algebra (free online)"
    url: https://web.stanford.edu/~boyd/vmls/
  - title: "NumPy documentation: Linear algebra (numpy.linalg)"
    url: https://numpy.org/doc/stable/reference/routines.linalg
---

## Why this matters

When a streaming service suggests a film, a search engine ranks pages, a phone camera straightens a photo, a game turns a 3D world into pixels, or a language model predicts the next word, the computer is doing **linear algebra**: arithmetic on lists and tables of numbers. It's probably the single most useful branch of mathematics for programmers, and it's the foundation of data science, machine learning, computer graphics, robotics and scientific computing.

The good news: you don't need to be "good at maths" to learn it. Most of linear algebra is a small set of ideas, and a computer does the heavy arithmetic. Your job is to understand what the operations **mean**, so you know which one to use and can tell when a result is wrong.

## Where you'll meet it

| Field | What the numbers are | Linear algebra used |
| --- | --- | --- |
| Recommendations | Each user's ratings of films | Similarity between rating lists |
| Search | Word counts or "embeddings" of documents | Similarity between a query and each document |
| Graphics and games | Coordinates of the corners of shapes | Matrices that rotate, scale and move them |
| Images | Brightness of each pixel | Filters, compression |
| Machine learning | Features of each example (size, price…) | Fitting a model is solving a big matrix problem |
| Robotics | Positions, angles, sensor readings | Transformations between coordinate frames |

## A first taste

Two friends rate three films from 1 to 5. Each person's ratings can be written as a list of three numbers: a **vector**.

```python
import numpy as np

# Ratings (1-5) of three films by two people
dina = np.array([5, 1, 4])
amir = np.array([4, 2, 5])
print(dina - amir)
print(np.dot(dina, amir))
```

```text
[ 1 -1 -1]
42
```

The first line subtracts the lists **element by element**: Dina rated film 1 one point higher and films 2 and 3 one point lower. The second line is the **dot product**: multiply matching numbers and add them up, 5×4 + 1×2 + 4×5 = 42. In lesson 1.3 you'll see how the dot product measures how similar two people's tastes are, which is the heart of many recommendation systems.

## What "linear" means

An operation is **linear** when it plays nicely with addition and scaling: doubling the input doubles the output, and the output for a sum of inputs is the sum of the outputs. Prices are linear: two baskets cost the sum of their prices, and three identical baskets cost three times one. Squaring is not linear: 3² + 4² isn't (3 + 4)².

Linear problems are the ones computers solve fastest and most reliably, which is why so many real problems (even non-linear ones, like training neural networks) are broken down into linear steps.

## Setting up NumPy

**NumPy** is the standard Python library for working with arrays of numbers. It's fast because the arithmetic runs in compiled code, not Python loops.

Install it in a virtual environment (create one with `python -m venv .venv` and activate it, as in the Python course):

```bash
python -m pip install numpy
```

Check it works:

```bash
python -c "import numpy as np; print(np.__version__)"
```

Any recent version (2.0 or newer) works with this course. Everyone writes `import numpy as np`, so you'll see `np.` everywhere.

You can run the examples as `.py` files or in a **Jupyter notebook**, which shows results under each code cell; both are fine.

## How this course works

Each idea is introduced three ways:

1. **The picture**: what the operation means, usually with 2D arrows or a small table.
2. **By hand**: a tiny example you can check with pencil and paper. This is how you build intuition and catch mistakes.
3. **In NumPy**: the same calculation in code, ready for real data with thousands of numbers.

All code examples in this course were run with Python 3.13 and NumPy 2.5; the outputs shown are real. Very small differences in the last decimal places, or in the sign of some results, can appear with other versions or computers. When that can happen, the lesson says so.

## Common mistakes

- **Thinking you must memorise formulas.** Focus on what each operation means; NumPy remembers the formulas.
- **Skipping the small examples by hand.** Two-number examples are how you check that code does what you think.
- **Using Python lists for maths.** Lists don't do arithmetic element by element (lesson 1.2). Use NumPy arrays.

## Try it

1. Install NumPy and print its version.
2. Make arrays for your own ratings of three films and a friend's, and print their difference and dot product.
3. Is "converting rubles to euros at a fixed rate" linear? Is "adding a fixed 100-ruble fee to every price"?

Possible answers for 3: converting at a fixed rate is linear (double the rubles, double the euros, and sums convert to sums). Adding a fixed fee is not: two items with a fee each cost more than the fee applied once to their total. Shifts like this are called **affine**; lesson 4.2 shows a neat trick for handling them with matrices anyway.

## Summary

- Linear algebra is arithmetic on vectors (lists of numbers) and matrices (tables), and it underlies recommendations, search, graphics, images, machine learning and robotics.
- An operation is linear if scaling and adding inputs scales and adds outputs.
- NumPy (`import numpy as np`) does the arithmetic fast; your job is to understand what it means.

## Key terms

- **Linear algebra:** The mathematics of vectors, matrices and linear operations on them.
- **Vector:** An ordered list of numbers, such as `[5, 1, 4]`.
- **Matrix:** A rectangular table of numbers with rows and columns.
- **Linear operation:** One where scaling and adding inputs scales and adds the outputs.
- **NumPy:** The standard Python library for fast numerical arrays.
