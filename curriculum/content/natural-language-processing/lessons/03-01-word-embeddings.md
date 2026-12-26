---
title: Word embeddings
module: 3
position: 1
minutes: 40
objectives:
  - Explain distributional meaning
  - Build embeddings from co-occurrence
  - Use embeddings for similarity and analogies
skills: [nlp-text-processing, nlp-models]
sources:
  - title: "Mikolov et al.: Efficient estimation of word representations in vector space (word2vec, 2013)"
    url: https://arxiv.org/abs/1301.3781
  - title: "Levy and Goldberg: Neural word embedding as implicit matrix factorization (2014)"
    url: https://papers.nips.cc/paper_files/paper/2014/hash/feab05aa91085b7a8012516bc3533958-Abstract.html
  - title: "Jurafsky and Martin: SLP3, chapter 6 (vector semantics and embeddings)"
    url: https://web.stanford.edu/~jurafsky/slp3/6.pdf
---

## Why this matters

TF-IDF treats "parcel" and "package" as unrelated (lesson 2.1). **Embeddings** fix this by representing each word as a dense vector of a few hundred numbers, learned so that words used in similar contexts get similar vectors. They let models generalise ("parcel" behaves like "package"), power semantic search and recommendation, and are the input layer of every neural language model. Sentence and document embeddings, built the same way at a larger scale, drive today's retrieval systems (lesson 5.2).

## Distributional meaning

"You shall know a word by the company it keeps" (J. R. Firth, 1957). If "Kazan" and "Samara" both appear near "city", "flight to" and "live in", they're probably similar kinds of things. Methods:

- **Count-based**: build a word × context co-occurrence matrix, weight it with **PPMI** (positive pointwise mutual information: how much more often two words co-occur than chance), then reduce dimensions with **SVD**.
- **Prediction-based**: **word2vec** (predict context words from a word, or vice versa), **GloVe**, **fastText** (adds subword pieces, so it handles rare and misspelled words). Levy and Goldberg showed word2vec implicitly factorises a shifted PMI matrix, so the two families are closely related.
- **Contextual embeddings** (BERT and later): a word's vector depends on its sentence ("bank" by a river differs from "bank" with money), lesson 4.3.

## Building embeddings from co-occurrence

The example generates a corpus where words appear in typical contexts, builds a co-occurrence matrix within a small window, applies PPMI and SVD, and looks at nearest neighbours:

```python
import numpy as np, random
from collections import Counter
random.seed(0)
groups = {"city": ["moscow", "kazan", "berlin", "paris", "tashkent"], "food": ["pizza", "plov", "soup", "salad", "bread"],
          "vehicle": ["car", "bus", "train", "bike", "tram"], "colour": ["red", "blue", "green", "black", "white"]}
templates = {"city": ["i live in {}", "a flight to {}", "the streets of {} are busy", "we visited {} last year"],
             "food": ["i ate {} for lunch", "the {} was delicious", "she cooked {} tonight", "a plate of {}"],
             "vehicle": ["i took the {} to work", "the {} was late", "she drives a {}", "we waited for the {}"],
             "colour": ["a {} jacket", "the wall is painted {}", "he likes {} shoes", "her {} dress"]}
shared = ["i really love {}", "there is nothing like {}", "a photo of the {}"]                 # contexts any word can appear in
sents = []
for _ in range(6000):
    g, ws = random.choice(list(groups.items()))
    t = random.choice(shared) if random.random() < 0.4 else random.choice(templates[g])
    sents.append(t.format(random.choice(ws)).split())
vocab = sorted({w for s in sents for w in s}); idx = {w: i for i, w in enumerate(vocab)}
C = np.zeros((len(vocab), len(vocab)))
for s in sents:
    for i, w in enumerate(s):
        for j in range(max(0, i - 2), min(len(s), i + 3)):
            if i != j: C[idx[w], idx[s[j]]] += 1
total = C.sum(); pw = C.sum(1, keepdims=True) / total; pc = C.sum(0, keepdims=True) / total
with np.errstate(divide="ignore"): ppmi = np.maximum(np.log((C / total) / (pw * pc)), 0)
U, S, _ = np.linalg.svd(ppmi); E = U[:, :10] * S[:10]                        # 10-dimensional embeddings
E = E / np.linalg.norm(E, axis=1, keepdims=True)
def neighbours(w, k=4):
    sims = E @ E[idx[w]]; return [(vocab[i], round(float(sims[i]), 2)) for i in sims.argsort()[::-1][1:k + 1]]
print(f"{len(vocab)} words, co-occurrence matrix {C.shape}, embeddings {E.shape}")
for w in ["kazan", "plov", "tram", "green"]: print(f"{w:7} ->", neighbours(w))
print("across groups: kazan-pizza", round(float(E[idx["kazan"]] @ E[idx["pizza"]]), 2), " tram-red", round(float(E[idx["tram"]] @ E[idx["red"]]), 2))
```

```text
64 words, co-occurrence matrix (64, 64), embeddings (64, 10)
kazan   -> [('paris', 1.0), ('moscow', 1.0), ('tashkent', 1.0), ('berlin', 1.0)]
plov    -> [('soup', 1.0), ('bread', 0.99), ('salad', 0.99), ('pizza', 0.99)]
tram    -> [('bus', 1.0), ('car', 1.0), ('bike', 1.0), ('train', 1.0)]
green   -> [('blue', 1.0), ('black', 1.0), ('red', 1.0), ('white', 1.0)]
across groups: kazan-pizza 0.04  tram-red 0.03
```

Without being told any categories, words that share contexts ended up close together: cities near cities, dishes near dishes, even though 40% of sentences used contexts shared by every category. Words from different groups are nearly orthogonal (similarity about 0.04). The contrast is sharper than you'd see in real text because this corpus is tiny and regular. The same principle, applied to billions of words with word2vec or fastText, produces embeddings where "parcel" is near "package" and "Kazan" near "Samara". With real data, embeddings also capture analogies (the famous king − man + woman ≈ queen), though less reliably than early papers suggested.

## Using embeddings

- **Similarity and search**: nearest neighbours by cosine similarity, with libraries such as FAISS for millions of vectors.
- **Features**: average word vectors for a document (simple, surprisingly strong), or use sentence embedding models.
- **Initialising neural networks** with pretrained vectors.
- **Caution**: embeddings learn social biases from text (occupations associated with gender, for example), which then appear in downstream systems (lesson 6.2).

## Common mistakes

- **Too little data**: embeddings need lots of text to be meaningful.
- **Domain mismatch**: general embeddings miss medical or legal meanings.
- **Ignoring polysemy** in static embeddings.
- **Comparing raw dot products** instead of normalised cosine similarity.
- **Assuming embeddings are neutral.**

## Try it

You need to find similar products from short descriptions in Russian and English. Which embeddings would you consider and how would you evaluate them?

Possible answer: multilingual sentence embedding models (for example LaBSE or multilingual E5 models) that map both languages into one space, so a Russian description can match an English one. Evaluate by labelling a set of product pairs as similar or not (including cross-language pairs), and measuring retrieval quality (recall@10, MRR) for each candidate model; also check speed and cost. Compare against a TF-IDF baseline per language.

## Summary

- Embeddings represent words as dense vectors learned from contexts, so similar words are close.
- Count-based (PPMI + SVD) and prediction-based (word2vec, GloVe, fastText) methods are closely related; contextual models give each occurrence its own vector.
- Embeddings support similarity, search and features, but need lots of matching-domain data and carry biases.

## Key terms

- **Embedding:** A dense vector representing a word or text.
- **Distributional hypothesis:** Words in similar contexts have similar meanings.
- **PPMI:** Positive pointwise mutual information.
- **SVD:** Singular value decomposition, used for dimensionality reduction.
- **Contextual embedding:** A vector that depends on the surrounding sentence.
