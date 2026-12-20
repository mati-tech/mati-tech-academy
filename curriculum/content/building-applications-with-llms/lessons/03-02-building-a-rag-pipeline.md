---
title: Building a RAG pipeline
module: 3
position: 2
minutes: 30
objectives:
  - Load, chunk and index documents
  - Retrieve relevant chunks and ground answers in them
  - Return answers with citations
skills: [retrieval-augmented-generation]
sources:
  - title: "Lewis et al.: Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks"
    url: https://arxiv.org/abs/2005.11401
  - title: "Anthropic: Citations"
    url: https://docs.claude.com/en/docs/build-with-claude/citations
  - title: "Anthropic: Contextual retrieval"
    url: https://www.anthropic.com/news/contextual-retrieval
---

## Why this matters

Models don't know your company's policies, documents or yesterday's changes, and they invent answers when they don't know. **Retrieval-augmented generation (RAG)** fetches the relevant pieces of your documents and gives them to the model with the question, so answers are current, specific and checkable. It's the most common pattern in business LLM applications.

## The pipeline

**Indexing (offline):** load documents → clean → **chunk** → embed → store with metadata.
**Answering (per question):** embed the question → **retrieve** top chunks → build a prompt with them → generate an answer **with citations** → show sources.

## Chunking

Documents are split into chunks (often 200–800 tokens) so retrieval returns focused passages:

- Split on structure first (headings, paragraphs, list items), then by size.
- Add **overlap** (10–20%) so sentences at boundaries aren't lost.
- Keep the **title and section** with each chunk (or prepend a short context sentence) so a chunk like "This takes 14 days" still makes sense.
- Store source, page/section, URL and date for citations.

## A small runnable RAG retriever

This uses TF-IDF vectors (keyword-based) from scikit-learn so it runs without an embedding API; swap in real embeddings in production:

```python
import re
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

documents = {
    "returns-policy": "# Returns\nYou can return unused items within 14 days of delivery. "
                      "Refunds go to the original payment method within 5 working days.\n"
                      "# Exceptions\nCustom-built wheels and used parts cannot be returned.",
    "delivery": "# Delivery\nOrders ship within 2 working days. Delivery in Moscow takes 1-2 days, "
                "other regions 3-7 days. Delivery is free for orders over 5000 rubles.",
    "repairs": "# Repairs\nOur workshop repairs bikes bought anywhere. A standard service costs 2500 rubles "
               "and takes 3 days.",
}

def chunk(doc_id, text):
    for section in re.split(r"\n(?=# )", text):
        title, _, body = section.partition("\n")
        yield {"id": f"{doc_id}#{title.strip('# ').lower()}", "text": f"{title.strip('# ')}: {body.strip()}"}

chunks = [c for d, t in documents.items() for c in chunk(d, t)]
vectorizer = TfidfVectorizer(stop_words="english").fit([c["text"] for c in chunks])
matrix = vectorizer.transform([c["text"] for c in chunks])

def retrieve(question, k=2):
    scores = cosine_similarity(vectorizer.transform([question]), matrix)[0]
    best = scores.argsort()[::-1][:k]
    return [(chunks[i], round(float(scores[i]), 3)) for i in best if scores[i] > 0]

question = "Can I return custom wheels, and how long do refunds take?"
hits = retrieve(question)
for c, score in hits:
    print(score, c["id"])

context = "\n".join(f'<source id="{c["id"]}">{c["text"]}</source>' for c, _ in hits)
prompt = (f"Answer using only the sources below. Cite source ids in square brackets. "
          f"If the sources don't contain the answer, say you don't know.\n\n{context}\n\nQuestion: {question}")
print(len(prompt), "characters in the prompt sent to the model")
```

```text
0.378 returns-policy#exceptions
0.29 returns-policy#returns
493 characters in the prompt sent to the model
```

The prompt then goes to the model, which might answer: "Custom-built wheels can't be returned [returns-policy#exceptions]. For other items, refunds reach your original payment method within 5 working days [returns-policy#returns]."

## Grounding and citations

- Instruct the model to use **only** the provided sources and to say "I don't know" otherwise.
- Ask for **citations** (source ids) and show them as links; some APIs have built-in citation features that return exact quoted spans.
- Check citations in code: every cited id must be one you provided.
- Show the sources to users so they can verify.

## Keeping the index fresh

Re-index changed documents (track hashes or modified dates), delete removed ones, and record the index version. Respect permissions: a user must only retrieve chunks they're allowed to see (filter by metadata at query time, never only in the prompt).

## Common mistakes

- **Chunks without context** (no title or section).
- **Too many or too few chunks**: test k (often 3–10).
- **No "I don't know" path**, so the model fills gaps.
- **Retrieving documents the user isn't allowed to see.**

## Try it

Index three of your own documents (course notes, a FAQ, a policy) with the code above, ask five questions, and check whether the right chunk is retrieved first. Where does keyword-based TF-IDF fail?

Possible answer: questions using the documents' exact words retrieve well; questions using synonyms or another language ("money back" instead of "refund", Russian questions on English text) fail, which is exactly where embeddings or hybrid search (next lesson) help.

## Summary

- RAG retrieves relevant chunks of your documents and gives them to the model with the question.
- Chunk on structure with overlap and context; store metadata for citations and permissions.
- Ground answers in sources, cite them, allow "I don't know", and keep the index fresh.

## Key terms

- **RAG:** Retrieval-augmented generation.
- **Chunk:** A piece of a document indexed separately.
- **Grounding:** Basing answers on provided sources.
- **Citation:** Reference to the source supporting a statement.
- **TF-IDF:** Keyword weighting scheme for text vectors.
