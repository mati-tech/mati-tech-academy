---
title: Build a tiny search engine
kind: homework
submit: text
points: 15
minutes: 50
---

## Task

1. Write at least **six** short documents (2–4 sentences each) on at least three different topics, for example programming, cooking and football. Write them yourself.
2. Build a vocabulary: lower-case the text, split it into words (`text.lower().split()`, and remove punctuation with `str.strip(".,!?")`), and keep words that appear in at least one document. Leave out very common words such as "the", "a", "and", "is", "to", "of".
3. Build the document–word count matrix (one row per document, one column per vocabulary word) as a NumPy array.
4. Write `search(query, k=3)` that turns the query into a count vector and returns the top k documents ranked by **cosine similarity**, computed for all documents with one matrix–vector product. Handle a query with no known words without crashing.
5. Test four queries: two that clearly match one topic, one that mixes two topics, and one with no known words. Show the scores.
6. In three or four sentences: give one query where your engine does badly, explain why (think about synonyms and word forms such as "cook" and "cooking"), and say how embeddings (lesson 6.1) would help.

## What to hand in

Your documents, code, output for the four queries and your explanation, as text.

## How it's graded

| Criterion | Points |
| --- | --- |
| Six or more original documents and a cleaned vocabulary | 3 |
| Correct count matrix | 3 |
| Vectorised cosine-similarity search with `@`, returning the top k | 5 |
| Four queries tested, including the no-match case handled safely | 2 |
| Clear explanation of a failure and how embeddings would help | 2 |
