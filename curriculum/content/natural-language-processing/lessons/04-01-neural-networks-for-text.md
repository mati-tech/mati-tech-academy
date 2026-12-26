---
title: Neural networks for text
module: 4
position: 1
minutes: 40
objectives:
  - Feed text into neural networks
  - Compare neural and classic classifiers
  - Understand recurrent networks
skills: [nlp-models]
sources:
  - title: "Goldberg: A primer on neural network models for natural language processing"
    url: https://arxiv.org/abs/1510.00726
  - title: "Hochreiter and Schmidhuber: Long short-term memory (1997)"
    url: https://www.bioinf.jku.at/publications/older/2604.pdf
  - title: "Jurafsky and Martin: SLP3, chapters 7–8 (neural networks, RNNs)"
    url: https://web.stanford.edu/~jurafsky/slp3/
---

## Why this matters

Bag-of-words models ignore word order, so "the delivery was not late, it was great" and "the delivery was not great, it was late" look almost identical to them. Neural networks can learn from **sequences**: they combine embeddings of words in order and build representations that capture negation, phrases and longer context. Understanding how text enters a network, and how recurrent networks process sequences, explains why transformers (lesson 4.2) were such a leap.

## Text into a network

1. Tokenise and map each token to an integer ID (vocabulary).
2. Look up each ID in an **embedding layer** (a learned matrix, vocabulary size × dimension), giving a sequence of vectors.
3. Combine the sequence: average it (fast, order-free), run a **convolution** over windows (captures local phrases), a **recurrent network** (reads left to right, keeping a state), or **attention** (lesson 4.2).
4. Feed the result into layers that output class probabilities, and train everything with backpropagation.

## Order matters: a test case

The example builds short reviews where the label depends on what is negated ("not late, great" versus "not great, late"), then compares an order-free bag-of-words model with one that sees adjacent word pairs, and runs a tiny recurrent network forward to show that its final state depends on word order:

```python
import random, numpy as np
from sklearn.feature_extraction.text import CountVectorizer
from sklearn.linear_model import LogisticRegression
random.seed(2)
good, bad = ["great", "fast", "friendly", "perfect"], ["late", "rude", "broken", "slow"]
def review():
    g, b = random.choice(good), random.choice(bad)
    if random.random() < 0.5: return f"the delivery was not {b} it was {g}", 1      # positive
    return f"the delivery was not {g} it was {b}", 0                               # negative
data = [review() for _ in range(2000)]; X, y = [t for t, _ in data], [l for _, l in data]
for name, ngrams in [("bag of words (unigrams)", (1, 1)), ("with bigrams", (1, 2))]:
    vec = CountVectorizer(ngram_range=ngrams).fit(X[:1500])
    clf = LogisticRegression(max_iter=1000).fit(vec.transform(X[:1500]), y[:1500])
    print(f"{name:25} accuracy {clf.score(vec.transform(X[1500:]), y[1500:]):.2f}")

rng = np.random.default_rng(0)
vocab = {w: i for i, w in enumerate(sorted({w for t in X for w in t.split()}))}
E = rng.normal(0, 1, (len(vocab), 8)); Wx = rng.normal(0, 0.5, (8, 8)); Wh = rng.normal(0, 0.5, (8, 8))
def rnn_state(text):                                     # h_t = tanh(W_x x_t + W_h h_{t-1})
    h = np.zeros(8)
    for w in text.split(): h = np.tanh(E[vocab[w]] @ Wx + h @ Wh)
    return h
a, b = rnn_state("the delivery was not late it was great"), rnn_state("the delivery was not great it was late")
print(f"same words, different order: bag-of-words vectors identical? "
      f"{(CountVectorizer().fit(X).transform(['the delivery was not late it was great']) != CountVectorizer().fit(X).transform(['the delivery was not great it was late'])).nnz == 0}; "
      f"RNN final states distance {np.linalg.norm(a - b):.2f}")
```

```text
bag of words (unigrams)   accuracy 0.50
with bigrams              accuracy 1.00
same words, different order: bag-of-words vectors identical? True; RNN final states distance 2.81
```

The unigram model is at chance: both kinds of review contain exactly the same words. Bigrams ("not late", "not great") solve this simple pattern. A recurrent network's state, even with random untrained weights, already differs between the two orders, so after training it can learn which order means what, without anyone designing bigram features. Real negation is harder ("I wouldn't say it was anything but great"), which is where learned sequence models shine.

## Recurrent networks and their limits

RNNs read one token at a time, updating a hidden state. **LSTMs** and **GRUs** add gates that decide what to keep and forget, handling longer dependencies, and were the state of the art for translation and speech until about 2017. Their limits: processing is sequential (slow to train on long texts, hard to parallelise on GPUs), and information from far back still fades. Transformers replace recurrence with attention, which looks at all positions at once.

## Neural or classic?

For many classification tasks with plenty of data and clear vocabulary, TF-IDF + logistic regression comes within a few points of neural models at a fraction of the cost. Neural models pay off when order and context matter, data is large, or you can start from pretrained models (lesson 4.3).

## Common mistakes

- **Assuming bag-of-words handles negation.**
- **Training neural models from scratch** on small datasets.
- **Skipping a classic baseline.**
- **Padding mistakes**: forgetting masks for padded positions in batches.
- **Comparing models** trained with different preprocessing or splits.

## Try it

Your sentiment model misclassifies "not bad at all" as negative. Give two ways to fix it, one classic and one neural.

Possible answer: classic: add bigrams and trigrams ("not bad", "bad at all") or a negation-marking preprocessing step (append "_NEG" to words after "not" until punctuation), then retrain. Neural: use a sequence model that sees word order, ideally a pretrained transformer fine-tuned on sentiment data containing negations; add such examples to training and to the test set to measure the fix.

## Summary

- Neural text models map tokens to embeddings and combine them by averaging, convolution, recurrence or attention.
- Word order matters: bag-of-words can't separate sentences with the same words in different orders; n-grams and sequence models can.
- RNNs and LSTMs process sequences step by step; their sequential nature and fading memory motivated transformers.

## Key terms

- **Embedding layer:** A learned lookup table mapping token IDs to vectors.
- **Recurrent neural network (RNN):** A network that processes sequences step by step with a hidden state.
- **LSTM:** An RNN with gates for longer memory.
- **Padding and masking:** Making sequences equal length and ignoring the padding.
- **Backpropagation:** Computing gradients to train a network.
