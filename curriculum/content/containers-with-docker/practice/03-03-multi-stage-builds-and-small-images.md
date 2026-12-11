---
title: Slim it down with a multi-stage build
kind: homework
submit: text
points: 15
minutes: 60
---

## Task

Start from the image you built in "Containerise a web app" (or any image of your own).

1. Note its size with `docker images`.
2. Rewrite the Dockerfile as a **multi-stage build** with at least:
   - a `build` stage that installs dependencies (into a virtual environment for Python, or produces a build folder for a front-end),
   - a `test` stage that runs your tests (add at least one simple test, for example that `/health` returns status 200),
   - a `final` stage on a slim base that copies only what's needed.
3. Show that `docker build --target test .` runs the tests, and that a failing test makes the build fail (break a test on purpose, then fix it).
4. Build the final image and compare its size with step 1. Run it to prove it still works.
5. In 3–5 sentences, explain where the size difference comes from, or, if there is little difference, why (for example, no compilers were needed).

## What to hand in

The old and new Dockerfiles, the build outputs for steps 3 and 4 (shortened), both image sizes and your explanation.

## How it's graded

| Criterion | Points |
| --- | --- |
| Correct multi-stage structure with named stages | 5 |
| Test stage runs tests and fails the build on a failing test | 4 |
| Final image works; sizes compared | 3 |
| Honest, correct explanation | 3 |
