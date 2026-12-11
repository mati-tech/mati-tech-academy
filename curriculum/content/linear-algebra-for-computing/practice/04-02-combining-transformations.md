---
title: Move a shape like a game engine
kind: homework
submit: text
points: 20
minutes: 60
---

## Task

A simple "house" shape has these corners, in order: (0, 0), (2, 0), (2, 2), (1, 3), (0, 2).

1. Store the corners as **columns** of a 3 × 5 array in homogeneous coordinates (a row of 1s at the bottom).
2. Write functions `translate(tx, ty)`, `rotate(degrees)` and `scale(sx, sy)` that return 3 × 3 matrices.
3. Compute, and print rounded to 3 decimals:
   - a. the house scaled by 2 in both directions;
   - b. the house rotated by 90° anticlockwise around the origin;
   - c. the house rotated by 90° around its **own centre** (1, 1.5);
   - d. the house rotated by 45° and then moved by (10, 5), as **one** combined matrix.
4. **Predict before you run:** for (c), where should the corner (0, 0) end up? Work it out on paper first, then compare with your output.
5. Show that order matters: compute "move by (10, 5), then rotate by 45°" and explain in one or two sentences why the result differs from (d).
6. Optional: plot the original and transformed houses with matplotlib (`plt.fill(x, y, alpha=0.4)`) and include a screenshot or describe the picture.

## What to hand in

Your code, its printed output, your hand prediction for step 4 and your explanation for step 5, as text (and a picture link if you did step 6).

## How it's graded

| Criterion | Points |
| --- | --- |
| Correct homogeneous matrices for translate, rotate and scale | 5 |
| Correct results for a and b | 3 |
| Rotation around the house's centre done with the translate–rotate–translate pattern, and the hand prediction matches | 5 |
| One combined matrix for d, built in the right order | 4 |
| Clear explanation of why the reversed order gives a different result | 3 |
