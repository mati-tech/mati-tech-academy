---
title: Data-driven configuration
kind: homework
submit: [link, text]
points: 20
minutes: 120
---

## Task

Build a configuration driven entirely by a variable. You can use the `local` provider (files stand in for resources) or a free-tier cloud account.

1. Declare a variable `services` of type `map(object({ port = number, public = optional(bool, false), replicas = optional(number, 1) }))` with validation that every port is between 1024 and 65535.
2. With `for_each`, create one resource per service (for example a file `out/<name>.conf` containing its port and replicas, or one DNS record or security-group rule per service in the cloud).
3. With a `for` expression, output a map of only the **public** services and their URLs (`https://<name>.example.com`).
4. Create an extra "monitoring" resource only when `var.environment == "prod"`.
5. Show what happens in the plan when you remove one service from the map, then repeat the experiment with a `count`-based version and compare.
6. Use `terraform console` to evaluate three expressions from your configuration and paste the results.

## What to hand in

A link to your repository and a text answer with: the plans from step 5 (both versions) with your explanation, the output from step 3 and the console session from step 6.

## How it's graded

| Criterion | Points |
| --- | --- |
| Typed variable with optional attributes and validation | 4 |
| Correct for_each resources | 4 |
| Correct for expression output | 3 |
| Conditional resource | 3 |
| count vs for_each comparison explained | 4 |
| Console exploration | 2 |
