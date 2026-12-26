---
title: Persist and sync data
kind: homework
submit: [link, text]
points: 15
minutes: 240
---

## Task

1. Store your app's data in Room with a DAO returning `Flow`s; add a second schema version with a migration and a migration test.
2. Fetch data from a public or your own REST API with Retrofit and kotlinx.serialization; map DTOs to entities in the repository.
3. Handle errors: offline, timeouts, 4xx and 5xx, with exponential backoff for retryable errors and clear UI states.
4. Make the screen show cached data immediately and refresh in the background.

## What to hand in

A link to your code, tests and a short screen recording offline and online, and a text answer explaining your error handling.

## How it's graded

| Criterion | Points |
| --- | --- |
| Room with migration and test | 5 |
| Retrofit with DTO mapping | 4 |
| Error handling and retries | 4 |
| Cached-first behaviour | 2 |
