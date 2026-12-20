---
title: Parallel word count
kind: homework
submit: [link, text]
points: 15
minutes: 150
---

## Task

Count word frequencies in a large text (download a public-domain book from Project Gutenberg, or concatenate several). Write two versions:

1. Single-threaded.
2. Multi-threaded: split the text into N chunks at word boundaries, count each chunk in its own `std::jthread` into a local `std::unordered_map`, then merge the maps.

Print the ten most common words and check both versions give identical results. Time both with 1, 2, 4 and 8 threads in a release build, and run the parallel version under ThreadSanitizer.

## What to hand in

A link to the code and a text answer with the top-ten list, a timing table, the ThreadSanitizer result and an explanation of why the speed-up is or isn't linear.

## How it's graded

| Criterion | Points |
| --- | --- |
| Correct single- and multi-threaded counts | 6 |
| No data races (clean TSan) | 4 |
| Timing measured properly | 3 |
| Explanation of speed-up | 2 |
