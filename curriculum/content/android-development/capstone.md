---
title: "Capstone: a production-quality Android app"
kind: capstone
submit: [link, text]
points: 100
minutes: 3000
---

## The brief

Design, build, test and release (at least to a closed testing track or as a signed build) an Android app that solves a real problem for real users: for example, an offline-capable field tool, a community service app, a booking app with a backend, or a personal finance or health tracker with careful privacy.

## Requirements

**Design (10 points)**

- Users and goals, screens and navigation map, data model, offline and sync strategy, permissions and privacy plan.

**Implementation (40 points)**

- Kotlin and Jetpack Compose with Material 3; hoisted state and adaptive layouts (compact and expanded); ViewModels with StateFlow, repositories and dependency injection; Room with at least one migration; networking with error handling; WorkManager for background work.

**Quality (25 points)**

- Unit tests for ViewModels and logic with fakes, a Room migration test, at least three Compose UI tests, CI running them; measured start-up and jank on a real device with at least one improvement; accessibility checks; a security and permission review.

**Release (15 points)**

- A signed release AAB with R8, a store listing draft and Data safety answers, a closed test with feedback (or a documented internal test), and a staged rollout plan with monitoring.

**Report and demo (10 points)**

- A 4–6 page report on architecture, decisions, measurements and what you'd do next, and a video demonstration.

## What to hand in

A repository link with code, tests, CI configuration and the report, plus a video link and a short text summary.

## How it's graded

| Criterion | Points |
| --- | --- |
| Design | 10 |
| Implementation | 40 |
| Quality | 25 |
| Release | 15 |
| Report and demo | 10 |
