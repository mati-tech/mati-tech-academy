---
title: Bag of words and TF-IDF
module: 2
position: 1
minutes: 35
objectives:
  - Represent documents as vectors
  - Weight terms with TF-IDF
  - Measure document similarity
skills: [nlp-text-processing]
sources:
  - title: "scikit-learn: Text feature extraction"
    url: https://scikit-learn.org/stable/modules/feature_extraction.html#text-feature-extraction
  - title: "Manning, Raghavan and Schütze: Introduction to Information Retrieval, chapter 6"
    url: https://nlp.stanford.edu/IR-book/html/htmledition/scoring-term-weighting-and-the-vector-space-model-1.html
  - title: "Jurafsky and Martin: SLP3, chapter 6 (vector semantics)"
    url: https://web.stanford.edu/~jurafsky/slp3/6.pdf
---

## Why this matters

Machine learning models need numbers, not words. The simplest and still very effective way to turn text into numbers is the **bag of words**: count how often each vocabulary word appears, ignoring order. Weighting those counts with **TF-IDF** makes distinctive words count more than common ones. These representations power spam filters, search engines, document clustering and duplicate detection, and they're a strong baseline that modern models must beat.

## From counts to TF-IDF

- **Vocabulary**: all tokens (or the most frequent N) in the training corpus; each becomes a column.
- **Term frequency (tf)**: how often a term appears in a document (often log-scaled or normalised).
- **Inverse document frequency (idf)**: rarer terms across the corpus get higher weight: idf(t) = log(N / df(t)), with variants for smoothing.
- **TF-IDF** = tf × idf; vectors are usually normalised to length 1 so long documents don't dominate.
- **n-grams**: adding pairs such as "not good" captures some word order.
- Matrices are **sparse**: most entries are zero, stored efficiently.

**Cosine similarity** between two normalised vectors measures how much they share distinctive words, from 0 (nothing) to 1 (same distribution).

## Vectorising support messages

```python
from sklearn.feature_extraction.text import CountVectorizer, TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import numpy as np
docs = ["My card was charged twice for the same order",
        "I was charged twice, please refund the extra payment",
        "The parcel has not arrived and tracking shows no update",
        "Tracking says delivered but the parcel is not here",
        "How do I reset my password? The reset link expired"]
counts = CountVectorizer().fit(docs)
print("vocabulary size:", len(counts.vocabulary_), "| doc 0 counts:", {w: int(c) for w, c in zip(counts.get_feature_names_out(), counts.transform(docs[:1]).toarray()[0]) if c})
tfidf = TfidfVectorizer(ngram_range=(1, 2), sublinear_tf=True)
X = tfidf.fit_transform(docs)
print(f"TF-IDF matrix: {X.shape[0]} docs x {X.shape[1]} features, {X.nnz} non-zero ({X.nnz / np.prod(X.shape):.0%})")
vocab = tfidf.get_feature_names_out()
for i in [0, 2]:
    row = X[i].toarray()[0]
    print(f"top terms doc {i}:", [vocab[j] for j in row.argsort()[::-1][:4]])
idf = dict(zip(vocab, tfidf.idf_))
print(f"idf 'the' {idf['the']:.2f} vs 'refund' {idf['refund']:.2f}")
query = tfidf.transform(["refund for a double charge on my card"])
sims = cosine_similarity(query, X)[0]
for i in sims.argsort()[::-1][:3]: print(f"  {sims[i]:.2f}  {docs[i]}")
```

```text
vocabulary size: 33 | doc 0 counts: {'card': 1, 'charged': 1, 'for': 1, 'my': 1, 'order': 1, 'same': 1, 'the': 1, 'twice': 1, 'was': 1}
TF-IDF matrix: 5 docs x 70 features, 84 non-zero (24%)
top terms doc 0: ['twice for', 'card', 'order', 'same order']
top terms doc 2: ['update', 'no update', 'not arrived', 'shows']
idf 'the' 1.00 vs 'refund' 2.10
  0.45  My card was charged twice for the same order
  0.13  I was charged twice, please refund the extra payment
  0.07  How do I reset my password? The reset link expired
```

Common words like "the" get low idf; distinctive ones like "refund" get high idf. The top terms describe each message well, and a new query about a double charge is most similar to the two billing messages, even though it shares only some of their words ("double" never appears in them, so it contributes nothing: TF-IDF matches words, not meanings, a limit that embeddings address in lesson 3.1).

## Strengths and limits

Strengths: fast, cheap, transparent (you can see which words matter), robust baselines for classification and search. Limits: no understanding of synonyms ("parcel" vs "package"), word order beyond n-grams, or context ("bank" of a river); vocabulary fixed at training time; very large sparse vectors.

## Common mistakes

- **Fitting the vectoriser on test data** (leaks vocabulary and idf statistics).
- **Huge vocabularies** of rare typos; use `min_df` and `max_features`.
- **Removing negations** with stop-word lists.
- **Comparing unnormalised count vectors** of documents with very different lengths.
- **Expecting synonyms to match.**

## Try it

You add the document "Package missing, tracking not updated" to the collection. Which existing message would TF-IDF rank most similar, and why might it miss a better match?

Possible answer: it would match the third message ("The parcel has not arrived and tracking shows no update") through the shared words "tracking", "not" and possibly the bigram; but "package" and "missing" don't match "parcel" and "not arrived", so the similarity is lower than a human would judge. Synonym lists, stemming or embeddings would capture the shared meaning better.

## Summary

- Bag of words turns documents into word-count vectors; TF-IDF weights distinctive terms more.
- n-grams add some order; vectors are sparse and usually normalised; cosine similarity compares documents.
- TF-IDF is fast and transparent but blind to synonyms and context.

## Key terms

- **Bag of words:** Representing text by word counts, ignoring order.
- **TF-IDF:** Term frequency times inverse document frequency.
- **n-gram:** A sequence of n consecutive tokens.
- **Sparse matrix:** A matrix stored by its non-zero entries.
- **Cosine similarity:** The cosine of the angle between two vectors.
