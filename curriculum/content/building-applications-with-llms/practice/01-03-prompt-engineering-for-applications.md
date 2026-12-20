---
title: Prompt a support classifier
kind: homework
submit: [link, text]
points: 15
minutes: 120
---

## Task

1. Collect or write 30 realistic customer messages for a business you know (shop, school, clinic), including 5 hard or ambiguous ones and 2 prompt-injection attempts.
2. Write a versioned prompt template that classifies each message into 4–6 categories and suggests a priority (low, normal, urgent), returning JSON.
3. Call a model API (any provider, or a local model via Ollama) with your key in an environment variable, temperature 0, a timeout and retries.
4. Run all 30 messages, record accuracy against your labels, and log tokens and cost.
5. Improve the prompt twice (change one thing each time) and report how accuracy and cost changed.

## What to hand in

A link to your code and a text answer with the prompt versions, the accuracy and cost table, and the cases that still fail.

## How it's graded

| Criterion | Points |
| --- | --- |
| Realistic dataset including hard cases | 3 |
| Clear, versioned prompt with format and delimiters | 4 |
| Safe API usage (keys, timeout, retries, usage logging) | 4 |
| Systematic improvement with measurements | 4 |
