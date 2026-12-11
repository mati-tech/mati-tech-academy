---
title: Your first passing and failing tests
kind: homework
submit: text
points: 10
minutes: 25
---

## Task

1. Set up a folder with a virtual environment and install pytest, as in the lesson. Run `pytest --version`.
2. Create `shapes.py`:

   ```python
   def area_of_square(side):
       return side * side


   def perimeter_of_square(side):
       return 4 * side
   ```

3. Create `test_shapes.py` with **four** tests: the area and the perimeter of a square with side 4, and of a square with side 0.
4. Run `pytest` and confirm all four pass.
5. Break `area_of_square` so it returns `side * 4`. Run `pytest` again. How many tests fail? Explain why.
6. Add one more area test that **does** catch the broken version. Run pytest and show it failing.
7. Fix the code and run all the tests once more.

## What to hand in

Paste, as text:

- the output of `pytest --version`;
- your `test_shapes.py`;
- the pytest output from steps 4, 5, 6 and 7;
- one or two sentences answering the question in step 5.

## How it's graded

| Criterion | Points |
| --- | --- |
| Four correctly named tests with correct expected values, and passing output | 4 |
| Correct explanation for step 5: no test fails, because for side 4, side × side and side × 4 are both 16, and for side 0 both are 0, so these inputs can't tell the formulas apart | 3 |
| A new test (for example side 3: 9, not 12) shown failing on the broken code, then passing after the fix | 3 |
