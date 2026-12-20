---
title: Embeddings and semantic search
module: 3
position: 1
minutes: 30
objectives:
  - Explain what embeddings represent
  - Compare texts with cosine similarity
  - Store and query vectors with a vector database
skills: [retrieval-augmented-generation]
sources:
  - title: "OpenAI: Embeddings guide"
    url: https://platform.openai.com/docs/guides/embeddings
  - title: "pgvector: open-source vector similarity search for PostgreSQL"
    url: https://github.com/pgvector/pgvector
  - title: "Sentence Transformers documentation"
    url: https://www.sbert.net/
---

## Why this matters

Keyword search fails when users and documents use different words: "my card was charged twice" should find the article "Duplicate payments and refunds". **Embeddings** let you search by meaning. They power semantic search, recommendations, clustering, duplicate detection and retrieval-augmented generation (RAG).

## What an embedding is

An **embedding model** turns a text into a vector: a list of numbers (often 256–3,072 of them). Texts with similar meaning get vectors that point in similar directions. Embedding models are separate from chat models, cheap, and available from API providers (OpenAI, Google, Voyage, Cohere, Mistral) or as open models you run yourself (Sentence Transformers, BGE, E5, multilingual models for Russian and other languages).

Rules:

- Use the **same embedding model** for documents and queries; vectors from different models aren't comparable.
- If you change the model, **re-embed everything**.
- Choose a **multilingual** model if documents and users use different languages.

## Similarity

**Cosine similarity** compares directions: 1 means identical direction, 0 unrelated (for typical text embeddings values are mostly between 0 and 1). Search = embed the query, compute similarity to every document vector, return the highest.

Real embeddings need a model; to see the mechanics, this example uses a tiny hand-made "meaning" space with three dimensions (money, delivery, repair):

```python
import numpy as np

docs = {
    "Duplicate payments and refunds":      [0.95, 0.05, 0.00],
    "Tracking your delivery":              [0.05, 0.95, 0.10],
    "Fixing a slipping bicycle chain":     [0.00, 0.10, 0.95],
    "Delivery fees and payment methods":   [0.60, 0.70, 0.00],
}
query = ("my card was charged twice", [0.90, 0.10, 0.05])

def cosine(a, b):
    a, b = np.array(a), np.array(b)
    return float(a @ b / (np.linalg.norm(a) * np.linalg.norm(b)))

ranked = sorted(docs.items(), key=lambda kv: cosine(query[1], kv[1]), reverse=True)
print("query:", query[0])
for title, vec in ranked:
    print(f"  {cosine(query[1], vec):.3f}  {title}")
```

```text
query: my card was charged twice
  0.997  Duplicate payments and refunds
  0.730  Delivery fees and payment methods
  0.167  Tracking your delivery
  0.066  Fixing a slipping bicycle chain
```

Real models produce hundreds of dimensions learned from data, but the search is exactly this: nearest vectors win.

## Vector databases

Comparing against every vector is fine for thousands of items; for millions, use an index for **approximate nearest neighbour** (ANN) search (HNSW, IVF):

| Option | Notes |
| --- | --- |
| **pgvector** (PostgreSQL extension) | Keep vectors next to your data; Neon and most hosted Postgres support it |
| Chroma, Qdrant, Weaviate, Milvus | Dedicated vector databases |
| Elasticsearch / OpenSearch | Keyword and vector search together |
| FAISS | In-process library for experiments and batch jobs |

With pgvector:

```text
CREATE EXTENSION IF NOT EXISTS vector;
CREATE TABLE chunks (id bigserial PRIMARY KEY, doc_id int, text text, embedding vector(1024));
CREATE INDEX ON chunks USING hnsw (embedding vector_cosine_ops);
SELECT id, text, 1 - (embedding <=> $1) AS similarity
FROM chunks ORDER BY embedding <=> $1 LIMIT 5;          -- <=> is cosine distance
```

Store **metadata** with each vector (source, date, language, access rights) so you can filter results (lesson 3.3).

## Common mistakes

- **Mixing embedding models** between indexing and querying.
- **Embedding whole long documents** as one vector (meaning gets blurred; chunk them, next lesson).
- **No metadata**, so you can't filter by permissions or date.
- **Assuming semantic search beats keywords everywhere**: product codes, names and error numbers often need keyword search.

## Try it

You have 50,000 support articles in Russian and English and users write in both languages. Which embedding approach and storage would you choose?

Possible answer: a multilingual embedding model (so a Russian query can find an English article and vice versa), chunked articles stored in PostgreSQL with pgvector and an HNSW index, plus metadata (language, product, updated date, visibility), combined with keyword search for codes and names.

## Summary

- Embeddings turn text into vectors where similar meanings are close; use one model consistently.
- Cosine similarity ranks documents; ANN indexes make it fast at scale.
- pgvector and dedicated vector stores hold vectors with metadata for filtering.

## Key terms

- **Embedding:** A vector representing meaning.
- **Cosine similarity:** Similarity of vector directions.
- **Vector database:** Storage with nearest-neighbour search.
- **ANN:** Approximate nearest neighbour search.
- **HNSW:** A popular graph-based ANN index.
