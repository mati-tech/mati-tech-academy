---
title: Systems of linear equations
module: 3
position: 1
minutes: 30
objectives:
  - Write a word problem as a system of linear equations and as Ax = b
  - Solve small systems by elimination
  - Solve systems with np.linalg.solve and check the answer
  - Picture solutions as intersecting lines
skills: [linear-systems]
sources:
  - title: "MIT OpenCourseWare 18.06 Linear Algebra (Gilbert Strang)"
    url: https://ocw.mit.edu/courses/mathematics/18-06-linear-algebra-spring-2010/pages/syllabus/
  - title: "NumPy documentation: numpy.linalg.solve"
    url: https://numpy.org/doc/stable/reference/generated/numpy.linalg.solve.html
---

## Why this matters

Many problems boil down to "find the unknown numbers that satisfy several conditions at once": prices from receipts, currents in an electrical circuit, the mix of ingredients that meets a recipe's nutrition targets, the best-fit line through data, the forces in a bridge. Engineering simulations solve systems with millions of unknowns. The tool is the same at every size: write the problem as **Ax = b** and solve it.

## From words to equations

At a café, Dina pays 220 rubles for 2 coffees and 3 buns. Amir pays 90 rubles for 1 coffee and 1 bun. What does each cost?

Call the coffee price x and the bun price y:

- 2x + 3y = 220
- x + y = 90

That's a **system of linear equations**: several equations, each a sum of unknowns times numbers.

## The matrix form Ax = b

Collect the numbers in front of the unknowns into a matrix A, the unknowns into a vector x, and the right-hand sides into b:

A = [[2, 3], [1, 1]], x = [x, y], b = [220, 90]

Now the whole system is **Ax = b**: each row of A dotted with x gives one equation. This compact form works for 2 unknowns or 2 million.

## Solving by elimination

The method you may know from school, **elimination**, is also what computers do (in a refined form called LU decomposition). The idea: combine equations to remove unknowns one at a time.

From the second equation, x = 90 − y. Substitute into the first: 2(90 − y) + 3y = 220, so 180 + y = 220, giving y = 40 and x = 50. Coffee costs 50 rubles, a bun 40.

For three unknowns, do it systematically. Solve:

- x + y + z = 6
- 2x − y + z = 3
- x + 2y − z = 2

1. Use equation 1 to remove x from the others. Equation 2 − 2 × equation 1: −3y − z = −9. Equation 3 − equation 1: y − 2z = −4.
2. From y − 2z = −4, y = 2z − 4. Substitute: −3(2z − 4) − z = −9, so −7z + 12 = −9, giving z = 3.
3. Back-substitute: y = 2 × 3 − 4 = 2, and x = 6 − 2 − 3 = 1.

The solution is x = 1, y = 2, z = 3. **Always check** by putting it back into the original equations: 1 + 2 + 3 = 6 ✓, 2 − 2 + 3 = 3 ✓, 1 + 4 − 3 = 2 ✓.

## Solving with NumPy

```python
import numpy as np

# 2x + 3y = 220   (2 coffees + 3 buns = 220 rubles)
#  x +  y =  90   (1 coffee + 1 bun = 90 rubles)
A = np.array([[2, 3],
              [1, 1]])
b = np.array([220, 90])
x = np.linalg.solve(A, b)
print(x)
print(A @ x)
```

```text
[50. 40.]
[220.  90.]
```

`A @ x` gives back b: that's the check. And the three-unknown system:

```python
import numpy as np

A = np.array([[ 1,  1,  1],
              [ 2, -1,  1],
              [ 1,  2, -1]])
b = np.array([6, 3, 2])
print(np.linalg.solve(A, b))
```

```text
[1. 2. 3.]
```

`np.linalg.solve` needs A to be **square** (as many equations as unknowns) and to have a unique solution. Lesson 3.2 covers what happens otherwise.

## The picture

Each equation in two unknowns is a **line** in the plane. The solution is where the lines cross. For the café: the line 2x + 3y = 220 and the line x + y = 90 cross at the single point (50, 40).

That picture shows the three possibilities for any linear system:

- **One solution:** the lines cross at one point.
- **No solution:** the lines are parallel and never meet (the equations contradict each other).
- **Infinitely many solutions:** the "two" lines are really the same line (one equation is a multiple of the other, so it adds no information).

With three unknowns, each equation is a plane in 3D, and the same three cases apply.

## Common mistakes

- **Unknowns in a different order in different rows.** Every row of A must list the coefficients in the same order (x, then y, then z), with 0 for a missing unknown.
- **Forgetting to check.** Always compute `A @ x` and compare with b (for floats, with `np.allclose`).
- **Rounding too early by hand.** Keep fractions until the end.
- **Using `solve` for non-square or singular systems.** It raises an error; see lesson 3.2.

## Try it

A cinema sells adult tickets and child tickets. On Saturday, 40 adults and 25 children paid 22,250 rubles in total. On Sunday, 30 adults and 35 children paid 20,750 rubles. Find both prices: write the system, solve it by hand, and check with NumPy.

Possible answer: with adult price a and child price c, the system is 40a + 25c = 22250 and 30a + 35c = 20750. Multiply the first equation by 3 and the second by 4: 120a + 75c = 66750 and 120a + 140c = 83000. Subtract: 65c = 16250, so c = 250. Then 40a = 22250 − 25 × 250 = 16000, so a = 400. Check: 30 × 400 + 35 × 250 = 12000 + 8750 = 20750 ✓. In NumPy, `np.linalg.solve(np.array([[40, 25], [30, 35]]), np.array([22250, 20750]))` gives `[400. 250.]`.

## Summary

- A system of linear equations can be written as Ax = b: coefficients in A, unknowns in x, right-hand sides in b.
- Elimination removes unknowns one at a time; back-substitution finishes the job.
- `np.linalg.solve(A, b)` solves square systems with a unique solution; check with `A @ x`.
- Geometrically, each equation is a line (or plane); a system has one, none or infinitely many solutions.

## Key terms

- **System of linear equations:** Several linear equations in the same unknowns.
- **Coefficient matrix:** The matrix A of numbers in front of the unknowns.
- **Elimination:** Combining equations to remove unknowns.
- **Back-substitution:** Finding the remaining unknowns once the last one is known.
