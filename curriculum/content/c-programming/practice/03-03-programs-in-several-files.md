---
title: A geometry module with a Makefile
kind: homework
submit: [file, link]
points: 20
minutes: 60
---

## Task

Build a small project in three source files plus a Makefile.

1. `shapes.h` and `shapes.c`: a module with at least these functions:
   - `double circle_area(double radius)`
   - `double rectangle_area(double width, double height)`
   - `double triangle_area(double a, double b, double c)` using Heron's formula: with `s = (a + b + c) / 2`, the area is `sqrt(s * (s - a) * (s - b) * (s - c))`. Return `-1.0` if the three sides can't form a triangle (one side is greater than or equal to the sum of the other two).
   - One `static` helper function used inside `shapes.c`.
   For π, use `#define PI 3.14159265358979323846` in `shapes.c`.
2. `test_shapes.c`: a program with at least six `assert` tests, including an impossible triangle and a zero size. To compare doubles, check that the difference is tiny, for example `fabs(result - expected) < 1e-9`.
3. `main.c`: a program that prints the areas of a few shapes in a neat table.
4. A `Makefile` with targets `shapes` (the main program), `test` (builds and runs the tests), and `clean`. Use `CFLAGS = -std=c17 -Wall -Wextra -pedantic -g`, list header dependencies, and link the maths library with `-lm`.

`make`, `make test` and `make clean` must all work, with no warnings.

## What to hand in

Upload the four source files and the Makefile, or a link to a GitHub repository containing them. Include the output of `make test`.

## How it's graded

| Criterion | Points |
| --- | --- |
| Correct header with include guard and prototypes; definitions in shapes.c | 4 |
| All three area functions correct, including the impossible-triangle case | 5 |
| A static helper used in shapes.c | 2 |
| At least six meaningful asserts that pass | 4 |
| Makefile with shapes, test and clean targets, header dependencies and -lm | 5 |

## Hints

A `test` target can depend on the test program and then run it:

```make
test: test_shapes
	./test_shapes
```

Remember that the recipe line starts with a tab.
