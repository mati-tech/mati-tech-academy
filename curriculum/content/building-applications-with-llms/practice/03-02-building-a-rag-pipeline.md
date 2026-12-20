---
title: Ask your documents
kind: homework
submit: [link, text]
points: 20
minutes: 240
---

## Task

1. Choose 20–100 pages of documents you're allowed to use (course notes, a public policy, product manuals).
2. Build an indexing script: load, clean, chunk by structure with overlap, add titles and metadata, embed (an embedding API or an open model) and store in pgvector, Chroma or similar.
3. Build an answering function that retrieves the top chunks, prompts the model to answer only from them with citations, and says "I don't know" otherwise.
4. Create a test set of 20 questions with the correct chunk ids (including 3 unanswerable ones) and measure recall@5 and MRR.
5. Add hybrid search (BM25 + vectors with RRF) or a reranker and report the change in the metrics.

## What to hand in

A link to the code and a text answer with example answers and citations, the metrics before and after your improvement, and the remaining failure cases.

## How it's graded

| Criterion | Points |
| --- | --- |
| Sound chunking and indexing with metadata | 5 |
| Grounded answers with valid citations and an "I don't know" path | 5 |
| Retrieval test set and metrics | 5 |
| Measured improvement | 5 |
