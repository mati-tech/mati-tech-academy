---
title: Recover deleted files
kind: homework
submit: [link, text]
points: 15
minutes: 180
---

## Task

1. Using your image from the previous task (or a practice image from NIST CFReDS), list allocated and deleted files with The Sleuth Kit (`fls -r -d`) or Autopsy.
2. Recover at least two deleted files using metadata (`icat` or Autopsy) and at least two by carving (PhotoRec, Scalpel or your own script).
3. Verify each recovered file (hash against the original if known, structure validation) and record its byte offset or inode.
4. Explain what you can and can't say about each file (names, timestamps, completeness).

## What to hand in

A link to your notes and scripts, and a text answer with a table of recovered files, methods, offsets, hashes and reliability notes.

## How it's graded

| Criterion | Points |
| --- | --- |
| Correct listing of deleted entries | 3 |
| Metadata-based recovery | 4 |
| Carving | 4 |
| Reliability assessment | 4 |
