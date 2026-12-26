---
title: Build a small RAG assistant
kind: homework
submit: [link, text]
points: 15
minutes: 240
---

## Task

1. Choose a document collection (a product manual, university regulations or company policies you may use) and chunk it with metadata.
2. Build retrieval (BM25 and/or embeddings) with a relevance threshold, and a prompt that asks an LLM to answer only from retrieved extracts with citations.
3. Create 30 questions, including some the documents can't answer and one prompt injection attempt.
4. Evaluate retrieval hit rate, answer faithfulness and correctness (by your own review), and describe failure cases.

## What to hand in

A link to your code and evaluation sheet, and a text answer with results and failures. Don't include private or personal data.

## How it's graded

| Criterion | Points |
| --- | --- |
| Chunking and retrieval | 4 |
| Grounded prompt with citations and "don't know" | 4 |
| Evaluation set and metrics | 4 |
| Failure analysis | 3 |
