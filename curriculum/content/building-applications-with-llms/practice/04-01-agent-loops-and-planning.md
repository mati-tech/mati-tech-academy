---
title: A bounded research agent
kind: homework
submit: [link, text]
points: 20
minutes: 240
---

## Task

Build an agent that answers a research question using at least two tools (for example a search over your RAG index and a calculator or a public API), or connect it to an MCP server you write.

1. Implement the think-act-observe loop yourself (or with an agent SDK, explaining what it does for you).
2. Enforce limits: maximum steps, tool calls, tokens and time; stop with a useful summary when limits are reached.
3. Log every step (reasoning summary, tool, arguments, result size, tokens, cost) to a JSON file.
4. Compare the agent with a fixed workflow for the same three questions on quality, cost and latency.
5. Describe the agent's failure modes you observed and how you'd mitigate them.

## What to hand in

A link to the code and a text answer with the logs of one full run, the comparison table and your failure analysis.

## How it's graded

| Criterion | Points |
| --- | --- |
| Working agent loop with tools | 6 |
| Limits and graceful stopping | 4 |
| Complete step logging | 3 |
| Workflow vs agent comparison | 4 |
| Failure analysis | 3 |
