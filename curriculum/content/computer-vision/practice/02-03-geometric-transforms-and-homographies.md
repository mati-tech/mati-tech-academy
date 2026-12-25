---
title: Document scanner
kind: homework
submit: [link, text]
points: 15
minutes: 180
---

## Task

Build a document scanner in Python with OpenCV:

1. Find the page in a photo automatically (edges or thresholding, largest four-sided contour with `approxPolyDP`), ordering corners consistently.
2. Compute the homography and warp to a flat page with the correct aspect ratio (A4 or the detected ratio).
3. Improve readability: adaptive thresholding or contrast enhancement for a "scanned" look.
4. Test on at least 10 photos with different angles, backgrounds and lighting; report success rate and failures.
5. Bonus: use ORB + RANSAC to align a filled form to a blank template.

## What to hand in

A link to your code and test images (before and after), and a text answer with results and failure analysis.

## How it's graded

| Criterion | Points |
| --- | --- |
| Robust page detection | 5 |
| Correct rectification | 4 |
| Readable output | 3 |
| Testing and analysis | 3 |
