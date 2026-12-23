---
title: Analyse a real signal
kind: homework
submit: [link, text]
points: 15
minutes: 210
---

## Task

Record or download a signal: your phone's accelerometer while walking or near a running machine (many free apps export CSV), an audio recording of an instrument, or open data such as sunspot numbers or a power-grid frequency log.

1. Report the sampling rate, duration, resulting frequency resolution and Nyquist frequency.
2. Compute the spectrum with and without a window and with Welch's method; identify the main frequencies and explain them physically.
3. Design a filter (low-pass, band-pass or notch) to isolate or remove a component; show the signal and spectrum before and after.
4. Demonstrate aliasing by downsampling without and with an anti-aliasing filter (`decimate`).

## What to hand in

A repository link and a text answer with figures and explanations.

## How it's graded

| Criterion | Points |
| --- | --- |
| Correct sampling analysis | 3 |
| Spectra and interpretation | 5 |
| Filter design and effect | 4 |
| Aliasing demonstration | 3 |
