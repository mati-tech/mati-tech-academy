---
title: Search and information retrieval
module: 3
position: 3
minutes: 40
objectives:
  - Build an inverted index
  - Rank documents with BM25
  - Evaluate search results
skills: [nlp-applications]
sources:
  - title: "Robertson and Zaragoza: The probabilistic relevance framework, BM25 and beyond (2009)"
    url: https://www.staff.city.ac.uk/~sbrp622/papers/foundations_bm25_review.pdf
  - title: "Manning, Raghavan and Schütze: Introduction to Information Retrieval"
    url: https://nlp.stanford.edu/IR-book/
  - title: "Elasticsearch: Similarity module (BM25)"
    url: https://www.elastic.co/guide/en/elasticsearch/reference/current/index-modules-similarity.html
---

## Why this matters

Search is the most used NLP application in the world: web search, shop search, document search in companies, and now the retrieval step inside RAG systems (lesson 5.2). A good search system finds the right documents among millions in milliseconds. Its foundation is still the **inverted index** and the **BM25** ranking function, which Elasticsearch, OpenSearch, Solr and Lucene use by default; modern systems add embedding-based (dense) retrieval on top.

## How search works

1. **Indexing**: tokenise each document (lesson 1.2) and build an **inverted index**: for each term, the list of documents (and positions) containing it.
2. **Querying**: tokenise the query the same way, fetch the postings lists for its terms, and score candidate documents.
3. **Ranking**: BM25 scores documents by term frequency (with diminishing returns: the tenth occurrence adds less than the first), inverse document frequency, and document length normalisation (long documents shouldn't win just by being long).

BM25 for a query term t in document d: idf(t) × tf × (k1 + 1) / (tf + k1 × (1 − b + b × |d| / avgdl)), with typical k1 ≈ 1.2–2.0 and b ≈ 0.75.

## BM25 from scratch, with evaluation

```python
import math, re
from collections import defaultdict, Counter
docs = {
 "faq-01": "How to request a refund for a damaged parcel. Refunds are paid to the original card within 5 days.",
 "faq-02": "Delivery times: standard delivery takes 2 to 4 days, express delivery arrives the next day.",
 "faq-03": "Your parcel tracking number is sent by email after dispatch. Use it on the tracking page.",
 "faq-04": "Changing your password: open account settings, choose security, then reset password.",
 "faq-05": "Returns: you can return unused items within 30 days for a refund or exchange.",
 "faq-06": "Payment methods: we accept cards, bank transfer and cash on delivery in some regions.",
 "faq-07": "If your parcel is damaged on arrival, take photos and contact support to request a replacement or refund.",
}
tok = lambda s: re.findall(r"\w+", s.lower())
index, lengths = defaultdict(dict), {}
for d, text in docs.items():
    t = tok(text); lengths[d] = len(t)
    for term, c in Counter(t).items(): index[term][d] = c
N, avgdl = len(docs), sum(lengths.values()) / len(docs)
def bm25(query, k1=1.5, b=0.75):
    scores = Counter()
    for term in tok(query):
        postings = index.get(term, {})
        idf = math.log(1 + (N - len(postings) + 0.5) / (len(postings) + 0.5))
        for d, tf in postings.items():
            scores[d] += idf * tf * (k1 + 1) / (tf + k1 * (1 - b + b * lengths[d] / avgdl))
    return scores.most_common()
print(f"index: {len(index)} terms; postings for 'refund': {index['refund']}")
judgements = {"refund damaged parcel": {"faq-07", "faq-01"}, "how long is delivery": {"faq-02"},
              "where is my tracking number": {"faq-03"}, "forgot password": {"faq-04"}, "money back for broken item": {"faq-01", "faq-07", "faq-05"}}
mrr, p_at_3 = 0, 0
for q, relevant in judgements.items():
    ranked = [d for d, _ in bm25(q)]
    first = next((i + 1 for i, d in enumerate(ranked) if d in relevant), None)
    mrr += 1 / first if first else 0
    p_at_3 += len(set(ranked[:3]) & relevant) / 3
    print(f"{q:30} top 3 {ranked[:3]}  first relevant at rank {first}")
print(f"MRR {mrr / len(judgements):.2f}, precision@3 {p_at_3 / len(judgements):.2f}")
q = "money back for broken item"
print("query terms found in the index:", [t for t in tok(q) if t in index])
```

```text
index: 77 terms; postings for 'refund': {'faq-01': 1, 'faq-05': 1, 'faq-07': 1}
refund damaged parcel          top 3 ['faq-07', 'faq-01', 'faq-05']  first relevant at rank 1
how long is delivery           top 3 ['faq-02', 'faq-01', 'faq-06']  first relevant at rank 1
where is my tracking number    top 3 ['faq-03', 'faq-07']  first relevant at rank 1
forgot password                top 3 ['faq-04']  first relevant at rank 1
money back for broken item     top 3 ['faq-05', 'faq-01']  first relevant at rank 1
MRR 1.00, precision@3 0.47
query terms found in the index: ['for']
```

Every query has a relevant answer at rank 1, so MRR is perfect, but look closer. Precision@3 is lower partly because some queries have only one relevant FAQ (so precision@3 can't exceed 0.33 for them). More importantly, "money back for broken item" only "worked" because of the word **for**: none of its meaningful words appear in the refund FAQs ("money back" versus "refund", "broken" versus "damaged"), and a slightly different query ("broken item, want my money back") would find nothing. This **vocabulary mismatch** is BM25's main weakness, and a good reminder to read results, not just metrics. Fixes include synonym lists, stemming, query expansion, and **dense retrieval** with sentence embeddings, which match meaning rather than words. In practice, **hybrid search** combines BM25 and embeddings (for example with reciprocal rank fusion), because BM25 is better at exact terms like product codes and names.

## Evaluating search

Build a set of real queries with **relevance judgements** (which documents are relevant), then measure: **precision@k** (share of the top k that are relevant), **recall@k**, **MRR** (mean reciprocal rank of the first relevant result), and **nDCG** (graded relevance with position discount). Also watch online metrics: click-through, reformulated queries, zero-result rate.

## Common mistakes

- **Different tokenisation** for documents and queries.
- **No relevance judgements**, so changes can't be measured.
- **Ignoring vocabulary mismatch** and zero-result queries.
- **Dense retrieval only**, losing exact matches for codes and names.
- **Untuned length normalisation** for very short or very long documents.

## Try it

Users of an online shop search "iphone 15 case" and get iPhone 15 phones first. How would you improve ranking?

Possible answer: give more weight to matches in the product category and title fields (field boosting: "case" in the category "Phone cases" should outweigh "iPhone 15" in a phone's title), treat "case" as an important term rather than letting the frequent "iphone 15" dominate, use click and purchase data from past searches as a learning-to-rank signal, and evaluate changes with relevance judgements on common queries and an A/B test.

## Summary

- Search builds an inverted index and ranks candidates; BM25 balances term frequency, rarity and document length.
- Evaluate with relevance judgements and metrics such as precision@k, MRR and nDCG, plus online signals.
- Vocabulary mismatch is BM25's weakness; hybrid search with embeddings addresses it while keeping exact matching.

## Key terms

- **Inverted index:** A map from terms to the documents containing them.
- **BM25:** A ranking function based on term frequency, idf and length normalisation.
- **MRR:** Mean reciprocal rank of the first relevant result.
- **Vocabulary mismatch:** Relevant documents using different words from the query.
- **Hybrid search:** Combining lexical and dense retrieval.
