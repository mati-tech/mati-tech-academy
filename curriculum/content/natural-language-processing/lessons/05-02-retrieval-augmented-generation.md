---
title: Retrieval-augmented generation
module: 5
position: 2
minutes: 45
objectives:
  - Ground answers in documents
  - Build the retrieval part of RAG
  - Reduce hallucination risks
skills: [nlp-applications]
sources:
  - title: "Lewis et al.: Retrieval-augmented generation for knowledge-intensive NLP tasks (2020)"
    url: https://arxiv.org/abs/2005.11401
  - title: "Anthropic: Contextual retrieval"
    url: https://www.anthropic.com/news/contextual-retrieval
  - title: "OWASP Top 10 for LLM applications"
    url: https://genai.owasp.org/llm-top-10/
---

## Why this matters

An LLM on its own answers from what it memorised during training: it doesn't know your company's return policy, last week's price changes or a customer's contract, and it may invent a plausible answer. **Retrieval-augmented generation** (RAG) first **retrieves** relevant passages from your documents, then asks the model to answer **using only those passages**, with citations. It's the most common way to build assistants over company knowledge, because it keeps answers current (update the documents, not the model), traceable and cheaper than fine-tuning.

## The RAG pipeline

1. **Ingest**: split documents into chunks (a few hundred tokens, with some overlap, respecting headings), keep metadata (title, date, URL, access rights).
2. **Index**: BM25 (lesson 3.3) and/or embeddings in a vector database; hybrid search is often best.
3. **Retrieve**: find the top chunks for the user's question; optionally **rerank** them with a cross-encoder.
4. **Generate**: put the question and retrieved chunks into a prompt that instructs the model to answer only from them, cite sources, and say when the answer isn't there.
5. **Evaluate and monitor**: retrieval quality (did we fetch the right chunk?) and answer quality (faithful, complete, cited).

## Building the retrieval and prompt

The example chunks a small policy document, retrieves the most relevant chunks with TF-IDF for a question, checks whether retrieval is confident enough to answer, and assembles the prompt an LLM would receive (the generation step itself needs an LLM API and isn't run here):

```python
import re, numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
policy = """# Returns
You can return unused items within 30 days of delivery. Items must be in original packaging. Sale items can be returned within 14 days.
# Refunds
Refunds are paid to the original payment method within 5 business days after we receive the return. Delivery fees are refunded only if the item was faulty.
# Damaged parcels
If a parcel arrives damaged, take photos within 48 hours and contact support. We send a replacement or a full refund including delivery fees.
# Delivery
Standard delivery takes 2 to 4 business days. Express delivery arrives the next business day if ordered before 14:00."""
chunks = []
for section in policy.split("# ")[1:]:
    title, body = section.split("\n", 1)
    sents = re.split(r"(?<=\.)\s+", body.strip())
    for i in range(0, len(sents), 2): chunks.append({"id": f"{title.lower().replace(' ', '-')}-{i // 2 + 1}", "title": title, "text": " ".join(sents[i:i + 2])})
vec = TfidfVectorizer(ngram_range=(1, 2), sublinear_tf=True).fit([c["title"] + " " + c["text"] for c in chunks])
M = vec.transform([c["title"] + " " + c["text"] for c in chunks])
def retrieve(q, k=2, min_score=0.15):
    s = cosine_similarity(vec.transform([q]), M)[0]; top = s.argsort()[::-1][:k]
    return [(chunks[i], float(s[i])) for i in top if s[i] >= min_score]
def build_prompt(q, hits):
    ctx = "\n".join(f"[{c['id']}] {c['text']}" for c, _ in hits)
    return (f"Answer the customer's question using only the policy extracts below. Cite the extract IDs in square brackets. "
            f"If the extracts don't contain the answer, say you don't know and offer to connect them with support.\n\n"
            f"Policy extracts:\n{ctx}\n\nQuestion: {q}")
for q in ["My parcel arrived damaged, do I get the delivery fee back?", "Can I return a sale item after 20 days?", "Do you deliver to Kazakhstan?"]:
    hits = retrieve(q)
    print(f"Q: {q}\n   retrieved: {[(c['id'], round(s, 2)) for c, s in hits] or 'nothing above threshold -> answer: not in the policy, offer human support'}")
print("\nprompt sent to the LLM for the first question:\n" + build_prompt("My parcel arrived damaged, do I get the delivery fee back?", retrieve("My parcel arrived damaged, do I get the delivery fee back?")))
```

```text
Q: My parcel arrived damaged, do I get the delivery fee back?
   retrieved: [('damaged-parcels-1', 0.27)]
Q: Can I return a sale item after 20 days?
   retrieved: [('returns-2', 0.22), ('returns-1', 0.2)]
Q: Do you deliver to Kazakhstan?
   retrieved: nothing above threshold -> answer: not in the policy, offer human support

prompt sent to the LLM for the first question:
Answer the customer's question using only the policy extracts below. Cite the extract IDs in square brackets. If the extracts don't contain the answer, say you don't know and offer to connect them with support.

Policy extracts:
[damaged-parcels-1] If a parcel arrives damaged, take photos within 48 hours and contact support. We send a replacement or a full refund including delivery fees.

Question: My parcel arrived damaged, do I get the delivery fee back?
```

The damaged-parcel question retrieves the right section, and the prompt contains exactly the facts needed (delivery fees are refunded for damaged parcels) with IDs to cite. The sale-item question retrieves the returns rule with the 14-day limit, so a faithful answer is "no". The delivery question about Kazakhstan finds nothing relevant above the threshold, and the system should say so instead of letting the model guess. Most RAG failures are retrieval failures: if the right chunk isn't retrieved, even the best model can't answer correctly.

## Reducing hallucination and risk

- Instruct the model to answer only from context and to say "I don't know"; check that cited IDs exist and that claims appear in the cited text (automated faithfulness checks).
- Improve retrieval: hybrid search, reranking, better chunking (keep headings and context with each chunk, "contextual retrieval").
- **Access control**: retrieve only documents the user may see, filtered before generation.
- **Prompt injection**: retrieved documents and user input can contain instructions ("ignore previous instructions..."); treat them as data, limit tools and permissions, and filter outputs.
- Keep documents current, and show sources to users so they can verify.

## Common mistakes

- **Chunks too large or too small** (diluted or context-free).
- **No threshold** for "nothing relevant found".
- **Evaluating only final answers**, not retrieval.
- **Ignoring document permissions.**
- **Assuming RAG eliminates hallucination** entirely.

## Try it

Users ask an HR assistant "How many vacation days do I get?" and it answers 28 days for everyone, though the policy differs by country. How would you fix it?

Possible answer: include the user's country (from their profile) in retrieval as a metadata filter so only that country's policy chunks are retrieved; add metadata (country, effective date) to chunks; instruct the model to state which country's policy it used and cite it; build an evaluation set of questions per country, measure retrieval of the right chunk, and add a fallback ("ask HR") when no country-specific policy is found.

## Summary

- RAG retrieves relevant document chunks and asks the model to answer from them with citations, keeping answers current and traceable.
- The pipeline is ingest, chunk, index, retrieve (hybrid, reranked), generate and evaluate; retrieval quality usually decides success.
- Reduce risk with "don't know" behaviour, faithfulness checks, access control and defences against prompt injection.

## Key terms

- **Retrieval-augmented generation (RAG):** Generating answers grounded in retrieved documents.
- **Chunk:** A passage of a document indexed for retrieval.
- **Reranker:** A model that reorders retrieved candidates more accurately.
- **Faithfulness:** Whether an answer is supported by the provided context.
- **Vector database:** A store for embeddings with similarity search.
