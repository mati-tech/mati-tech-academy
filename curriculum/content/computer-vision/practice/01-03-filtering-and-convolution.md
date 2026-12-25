---
title: Build and compare image filters
kind: homework
submit: [link, text]
points: 15
minutes: 150
---

## Task

1. Implement 2-D convolution in NumPy with selectable padding (zero, edge, reflect), vectorised (no Python loop over every pixel; hint: sliding windows with `numpy.lib.stride_tricks.sliding_window_view`).
2. Check it against `cv2.filter2D` on a test image for box, Gaussian, sharpen and Sobel kernels (report maximum difference).
3. Add Gaussian noise and salt-and-pepper noise to three of your own photos (or scikit-image samples), and compare box, Gaussian, median, bilateral and non-local means (`cv2.fastNlMeansDenoising`) by PSNR and visually.
4. Write a short recommendation: which filter for which noise, and the trade-offs (speed, edge preservation).

## What to hand in

A link to your code, and a text answer with the comparison table, sample images and recommendation.

## How it's graded

| Criterion | Points |
| --- | --- |
| Correct, vectorised convolution | 5 |
| Verification against OpenCV | 3 |
| Sound denoising comparison | 4 |
| Clear recommendation | 3 |
