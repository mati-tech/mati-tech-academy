---
title: Explore a real API with curl
kind: homework
submit: text
points: 10
minutes: 45
---

## Task

Use the public GitHub REST API (no account needed for these requests) or another public API you're allowed to use.

1. With `curl -i`, request `https://api.github.com/repos/python/cpython`. Report the status code and three response headers, and explain what each header means (look for `content-type`, `etag`, rate-limit headers such as `x-ratelimit-remaining`).
2. Request a repository that doesn't exist. What status code and body do you get?
3. Repeat the first request with `-H 'If-None-Match: <etag value>'`. What status code do you get, and why is that useful?
4. Request `https://api.github.com/repos/python/cpython/issues?per_page=3&state=open` and describe how the API paginates (look at the `link` header).
5. In 5–8 sentences, describe what you would copy from GitHub's API design in your own API, and one thing you would do differently.

## What to hand in

Your commands, the relevant parts of the output, and your answers.

## How it's graded

| Criterion | Points |
| --- | --- |
| Status codes and headers correctly explained | 3 |
| Error response and conditional request explained | 3 |
| Pagination described correctly | 2 |
| Thoughtful design reflection | 2 |
