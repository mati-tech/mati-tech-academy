---
title: Async API client with caching
kind: homework
submit: [link, text]
points: 20
minutes: 150
---

## Task

Build a console app that fetches data from a free public JSON API (for example https://api.github.com, Open-Meteo weather, or a REST countries API):

1. Use one `HttpClient` with a timeout and a User-Agent; deserialise with `ReadFromJsonAsync` into records.
2. Fetch several resources concurrently with `Task.WhenAll`, then compare with a sequential version and report both timings.
3. Cache responses in a JSON file on disk; reuse cached data when it's newer than 10 minutes.
4. Handle errors: 404 as "not found", other HTTP errors and timeouts with clear messages; support cancellation with Ctrl+C (`CancellationTokenSource` and `Console.CancelKeyPress`).
5. No `.Result` or `.Wait()` anywhere.

## What to hand in

A link to the code and a text answer with sample output, the timing comparison and a description of the cache behaviour.

## How it's graded

| Criterion | Points |
| --- | --- |
| Correct HttpClient and JSON use | 4 |
| Concurrency with timing comparison | 4 |
| Working file cache | 4 |
| Error handling and cancellation | 6 |
| Async correctness throughout | 2 |
