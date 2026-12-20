---
title: Improving retrieval
module: 3
position: 3
minutes: 30
objectives:
  - Combine keyword and vector search
  - Rerank and filter results with metadata
  - Measure retrieval quality
skills: [retrieval-augmented-generation]
sources:
  - title: "Anthropic: Contextual retrieval"
    url: https://www.anthropic.com/news/contextual-retrieval
  - title: "Cormack et al.: Reciprocal Rank Fusion"
    url: https://plg.uwaterloo.ca/~gvcormac/cormacksigir09-rrf.pdf
  - title: "Robertson & Zaragoza: The Probabilistic Relevance Framework: BM25 and Beyond"
    url: https://www.staff.city.ac.uk/~sbrp622/papers/foundations_bm25_review.pdf
---

## Why this matters

A RAG system can only answer as well as it retrieves: if the right chunk isn't in the top results, the model can't use it. Most RAG quality problems are retrieval problems. You improve them by combining search methods, reranking, filtering, and above all by **measuring**.

## Hybrid search

**Keyword search** (BM25) is excellent for exact terms: product codes, names, error messages. **Vector search** handles synonyms and paraphrases. **Hybrid search** runs both and merges the rankings, commonly with **Reciprocal Rank Fusion (RRF)**: each document scores the sum of 1/(k + rank) over the lists (k ≈ 60).

```python
def rrf(rankings, k=60):
    scores = {}
    for ranking in rankings:
        for rank, doc in enumerate(ranking, start=1):
            scores[doc] = scores.get(doc, 0) + 1 / (k + rank)
    return sorted(scores, key=scores.get, reverse=True)

keyword_results = ["err-E42-manual", "battery-care", "warranty"]          # BM25 found the exact error code
vector_results  = ["battery-care", "charging-problems", "err-E42-manual"]  # embeddings found related meaning
print(rrf([keyword_results, vector_results]))
```

```text
['battery-care', 'err-E42-manual', 'charging-problems', 'warranty']
```

Documents found by both methods rise to the top.

## Better chunks and queries

- **Contextual chunks**: prepend a short description of where the chunk sits in its document (title, section, a model-written context sentence) before embedding; this noticeably improves retrieval in published experiments.
- **Query rewriting**: have a small model rewrite a chat follow-up ("and for Kazan?") into a standalone query ("delivery time to Kazan"), or generate several query variants.
- **Metadata filters**: language, product, date range, document type and **access rights** narrow the search before ranking.

## Reranking

Retrieve more candidates (for example 30–50) cheaply, then use a **reranker** (a cross-encoder model or a reranking API) that reads query and chunk together and scores relevance precisely; keep the top 5. This often gives the biggest quality jump for little cost.

## Measuring retrieval

Build a test set: questions with the chunk(s) that should be found. Then measure:

- **Recall@k**: fraction of questions whose correct chunk appears in the top k.
- **MRR** (mean reciprocal rank): rewards the correct chunk appearing near the top.

```python
tests = {                                      # question -> correct chunk id
    "refund time": "returns#refunds",
    "error E42 on display": "manual#e42",
    "free shipping threshold": "delivery#fees",
    "service price": "repairs#prices",
}
system_results = {                             # what our retriever returned, best first
    "refund time": ["returns#refunds", "delivery#fees", "repairs#prices"],
    "error E42 on display": ["battery#care", "manual#e42", "returns#refunds"],
    "free shipping threshold": ["delivery#times", "repairs#prices", "returns#refunds"],
    "service price": ["repairs#prices", "repairs#times", "delivery#fees"],
}

def evaluate(k):
    hits, rr = 0, 0.0
    for q, correct in tests.items():
        ranked = system_results[q][:k]
        if correct in ranked:
            hits += 1
            rr += 1 / (ranked.index(correct) + 1)
    return hits / len(tests), rr / len(tests)

for k in (1, 3):
    recall, mrr = evaluate(k)
    print(f"recall@{k} = {recall:.2f}   MRR@{k} = {mrr:.2f}")
```

```text
recall@1 = 0.50   MRR@1 = 0.50
recall@3 = 0.75   MRR@3 = 0.62
```

The failing question ("free shipping threshold") tells you what to fix: maybe the delivery fees chunk lacks the words users use, or needs a contextual description. Rerun the evaluation after every change; keep it in CI (lesson 5.1).

## Other techniques

Parent-child retrieval (retrieve small chunks, send their larger parent section), summaries of whole documents for broad questions, knowledge graphs for relationship questions, and **agentic search** where the model decides what to search next (module 4). Add them when measurements show a need.

## Common mistakes

- **Tuning prompts when retrieval is the problem.**
- **No retrieval test set.**
- **Only vector search** for code- and name-heavy content.
- **Filtering after ranking** and losing good candidates.

## Try it

Your support bot fails on questions containing model numbers like "VX-200". What do you change, and how do you prove it helped?

Possible answer: add BM25 keyword search and merge with RRF (hybrid), make sure model numbers are kept intact in chunks and metadata, optionally rerank; prove it with a test set of questions containing model numbers, comparing recall@5 and MRR before and after.

## Summary

- Hybrid search (BM25 + vectors, merged with RRF) covers exact terms and meaning.
- Contextual chunks, query rewriting, metadata filters and reranking improve results.
- Measure recall@k and MRR on a test set and fix the failures it reveals.

## Key terms

- **BM25:** A standard keyword ranking function.
- **Hybrid search:** Combining keyword and vector search.
- **RRF:** Reciprocal Rank Fusion of several rankings.
- **Reranker:** A model that rescores candidate results.
- **Recall@k:** Share of queries whose correct item is in the top k.
