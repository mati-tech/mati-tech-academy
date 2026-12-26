---
title: Profile, secure and prepare a release
kind: homework
submit: [link, text]
points: 15
minutes: 210
---

## Task

1. Measure cold start-up and scrolling jank of your release build on a real device with Macrobenchmark (or the profilers) and improve one of them with a measured result (for example a baseline profile).
2. Add LeakCanary to the debug build and fix any leak it reports (or show that none exist after exercising every screen).
3. Audit your merged manifest and permissions; fix exported components, cleartext traffic and unneeded permissions; request any runtime permission in context with a fallback.
4. Build a signed release AAB with R8 and write your Data safety form answers.

## What to hand in

A link to your code, measurement results and AAB build log, and a text answer with your audit findings and Data safety answers.

## How it's graded

| Criterion | Points |
| --- | --- |
| Measured performance improvement | 4 |
| Leak check | 3 |
| Security and permission fixes | 5 |
| Release build and Data safety answers | 3 |
