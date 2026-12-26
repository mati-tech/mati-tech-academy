---
title: Architect a screen with ViewModel and Flow
kind: homework
submit: [link, text]
points: 15
minutes: 210
---

## Task

1. Add a ViewModel and repository to your app: the repository exposes a `Flow` of data from a fake data source; the ViewModel exposes a sealed UI state as `StateFlow`.
2. Implement search-as-you-type with `debounce`, `distinctUntilChanged` and `flatMapLatest`, and a refresh with loading and error states.
3. Make the screen survive rotation and process death (test with "Don't keep activities"), using `SavedStateHandle` for the query.
4. Write unit tests for the ViewModel with `runTest` and a fake repository.

## What to hand in

A link to your code and tests, and a text answer describing how state survives each event.

## How it's graded

| Criterion | Points |
| --- | --- |
| Layered architecture with StateFlow | 4 |
| Correct Flow operators | 4 |
| Survives rotation and process death | 4 |
| ViewModel tests | 3 |
