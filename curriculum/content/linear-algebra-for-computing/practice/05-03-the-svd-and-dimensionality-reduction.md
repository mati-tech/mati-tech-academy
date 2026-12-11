---
title: Compress an image with the SVD
kind: homework
submit: [link, text]
points: 20
minutes: 60
---

## Task

1. Get a greyscale image as a matrix. Either:
   - load a photo you took yourself (not someone else's) with `matplotlib.pyplot.imread("photo.png")`, and if it's in colour, convert it to grey with `img = img[..., :3].mean(axis=2)`; or
   - generate one with NumPy, as in the lesson, using at least three different shapes or patterns.
2. Print its shape and compute its SVD with `np.linalg.svd(img, full_matrices=False)`.
3. Print the first 10 singular values. How fast do they fall?
4. For k = 1, 5, 20 and 50 (or as many as the image allows), build the rank-k approximation and report:
   - the relative error `‖img − approx‖ / ‖img‖`;
   - the number of stored values `k × (rows + columns + 1)` as a percentage of the original `rows × columns`.
5. Choose the smallest k whose approximation you'd call "good enough", and justify it with your numbers.
6. Save the original and your chosen approximation side by side as an image with matplotlib (`plt.imshow(..., cmap="gray")`, `plt.savefig(...)`), upload it (for example to your GitHub repository), and include the link.
7. In two or three sentences: why does a photo of a clear sky compress better than a photo of tree leaves?

## What to hand in

Your code, the printed numbers, a link to the comparison image, and your answers to steps 5 and 7, as text.

## How it's graded

| Criterion | Points |
| --- | --- |
| Image loaded or generated correctly as a 2D matrix, SVD computed | 3 |
| Singular values printed and their decay described | 3 |
| Correct rank-k approximations, relative errors and storage percentages | 6 |
| A justified choice of k | 3 |
| Comparison image linked | 2 |
| Good explanation linking image detail to how fast singular values fall | 3 |
