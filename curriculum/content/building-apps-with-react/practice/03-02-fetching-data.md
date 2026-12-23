---
title: Load data from an API
kind: homework
submit: [link, text]
points: 20
minutes: 240
---

## Task

Connect your app to a real API (your own FastAPI back end, a public API such as Open Library, or a mock server with json-server):

1. Implement a course details page with `useEffect` + `fetch`: loading, error and success states, `response.ok` checks and cancellation on change.
2. Demonstrate (with a deliberately slow endpoint or devtools throttling) that switching quickly doesn't show stale data.
3. Replace the hand-written fetching with TanStack Query: caching, refetch on focus, a mutation (for example "enrol") that invalidates the course query, and an optimistic update for a "like" button.
4. Move the cart into context + `useReducer` with action-based updates.
5. Write down three bugs you hit and how you fixed them.

## What to hand in

A link to the repository and a text answer with the bug notes.

## How it's graded

| Criterion | Points |
| --- | --- |
| Correct manual fetching with cancellation | 5 |
| Race-condition demonstration | 3 |
| TanStack Query with mutation and optimistic update | 6 |
| Context and reducer | 4 |
| Bug notes | 2 |
