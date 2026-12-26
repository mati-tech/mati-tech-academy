---
title: Attention and transformers
module: 4
position: 2
minutes: 45
objectives:
  - Explain self-attention step by step
  - Describe the transformer architecture
  - Explain positional information and masking
skills: [nlp-models]
sources:
  - title: "Vaswani et al.: Attention is all you need (2017)"
    url: https://arxiv.org/abs/1706.03762
  - title: "Jay Alammar: The illustrated transformer"
    url: https://jalammar.github.io/illustrated-transformer/
  - title: "Harvard NLP: The annotated transformer"
    url: https://nlp.seas.harvard.edu/annotated-transformer/
---

## Why this matters

The transformer is the architecture behind BERT, GPT, Claude, Gemini, LLaMA, modern translation and speech systems, and many vision models. Its central idea, **self-attention**, lets every token look directly at every other token and decide which ones matter for its meaning, in parallel. Understanding attention at the level of matrices demystifies what "the model attends to" means, why context windows are limited, and why transformers train so well on GPUs.

## Self-attention in four steps

For a sequence of token vectors X (n tokens × d dimensions):

1. **Project** each token into a **query** (what am I looking for?), a **key** (what do I contain?) and a **value** (what do I pass on?): Q = XW_Q, K = XW_K, V = XW_V.
2. **Score** every pair: S = QKᵀ / √d_k (scaling keeps scores in a range where softmax works well).
3. **Normalise** each row with softmax into attention weights that sum to 1.
4. **Mix**: each output is the weighted sum of values, Z = softmax(S)V.

**Multi-head attention** runs several of these in parallel with different projections (one head may track grammar, another coreference) and concatenates the results.

## Attention by hand

The example uses hand-made 2-D vectors so the numbers are easy to follow: the pronoun "it" should attend to the noun it refers to. It then shows the causal mask that generative models use so tokens can't see the future:

```python
import numpy as np
np.set_printoptions(precision=2, suppress=True)
tokens = ["the", "parcel", "arrived", "but", "it", "was", "damaged"]
X = np.array([[0.1, 0.0], [1.0, 0.2], [0.2, 1.0], [0.0, 0.1], [0.9, 0.3], [0.1, 0.2], [0.3, 0.9]])   # toy embeddings
W_Q = np.array([[1.0, 0.0], [0.0, 1.0]]); W_K = np.array([[1.0, 0.0], [0.0, 1.0]]); W_V = np.eye(2)
def attention(X, mask=None):
    Q, K, V = X @ W_Q, X @ W_K, X @ W_V
    S = Q @ K.T / np.sqrt(K.shape[1])
    if mask is not None: S = np.where(mask, S, -np.inf)
    A = np.exp(S - S.max(1, keepdims=True)); A = A / A.sum(1, keepdims=True)
    return A @ V, A
Z, A = attention(X * 3)                                   # scale embeddings up to sharpen attention
i = tokens.index("it")
print("attention of 'it':", {t: round(float(a), 2) for t, a in zip(tokens, A[i])})
causal = np.tril(np.ones((len(tokens), len(tokens)), dtype=bool))
_, A_causal = attention(X * 3, causal)
print("with a causal mask, 'arrived' attends to:", {t: round(float(a), 2) for t, a in zip(tokens, A_causal[2]) if a > 0})
print("rows sum to 1:", np.allclose(A_causal.sum(1), 1))
def positional(n, d=8):                                   # sinusoidal encodings from the original paper
    pos, i = np.arange(n)[:, None], np.arange(d)[None, :]
    angle = pos / 10000 ** (2 * (i // 2) / d)
    return np.where(i % 2 == 0, np.sin(angle), np.cos(angle))
P = positional(7)
print("positional encodings, first 3 positions:\n", P[:3])
print(f"attention matrix size for 1,000 tokens: {1000**2:,} scores per head; for 100,000 tokens: {100000**2:,}")
```

```text
attention of 'it': {'the': 0.0, 'parcel': 0.55, 'arrived': 0.03, 'but': 0.0, 'it': 0.38, 'was': 0.0, 'damaged': 0.04}
with a causal mask, 'arrived' attends to: {'the': 0.0, 'parcel': 0.02, 'arrived': 0.98}
rows sum to 1: True
positional encodings, first 3 positions:
 [[ 0.    1.    0.    1.    0.    1.    0.    1.  ]
 [ 0.84  0.54  0.1   1.    0.01  1.    0.    1.  ]
 [ 0.91 -0.42  0.2   0.98  0.02  1.    0.    1.  ]]
attention matrix size for 1,000 tokens: 1,000,000 scores per head; for 100,000 tokens: 10,000,000,000
```

"It" attends most to "parcel" (and to itself), because their query and key vectors point the same way; in a trained model, the projections W_Q and W_K are learned so that such useful relationships produce high scores. With the causal mask, "arrived" can only use "the", "parcel" and itself, which is how GPT-style models generate text one token at a time. Attention by itself ignores order (shuffle the tokens and the weights shuffle with them), so transformers add **positional information**: the original sinusoidal encodings shown here, or learned and rotary (RoPE) position embeddings in modern models. The last line shows why long contexts are expensive: attention compares every token with every other, so cost grows with the square of the length (many efficiency techniques exist to reduce this).

## The transformer block

Each layer: multi-head self-attention → add and normalise (residual connection, layer normalisation) → a feed-forward network applied to each position → add and normalise. Stacks of 12 to over 100 such layers form the model. Variants:

- **Encoder-only** (BERT): bidirectional attention, good for understanding tasks (classification, NER, embeddings).
- **Decoder-only** (GPT, LLaMA, Claude): causal attention, trained to predict the next token, good for generation.
- **Encoder–decoder** (original transformer, T5, many translation models): the decoder also attends to the encoder's output (cross-attention).

## Common mistakes

- **Treating attention weights as full explanations** of model decisions (they're one signal among many).
- **Forgetting the scaling** by √d_k (softmax saturates).
- **Ignoring masks** for padding or future tokens.
- **Assuming transformers know order** without positional information.
- **Underestimating quadratic cost** of long contexts.

## Try it

Compute by hand: two tokens with query q = [1, 0], keys k₁ = [1, 0], k₂ = [0, 1], values v₁ = [10, 0], v₂ = [0, 10], with d_k = 2. What is the output for q?

Possible answer: scores are q·k₁/√2 = 0.707 and q·k₂/√2 = 0. Softmax: e^0.707 = 2.03 and e^0 = 1, so weights are 2.03/3.03 ≈ 0.67 and 0.33. Output = 0.67 × [10, 0] + 0.33 × [0, 10] ≈ [6.7, 3.3]: mostly the first value, because the query matches the first key.

## Summary

- Self-attention projects tokens into queries, keys and values, scores all pairs, normalises with softmax and mixes values.
- Multi-head attention, residual connections, layer normalisation and feed-forward layers make up the transformer block; masks and positional encodings handle generation and order.
- Encoder-only, decoder-only and encoder–decoder variants suit understanding, generation and translation; attention cost grows quadratically with length.

## Key terms

- **Self-attention:** Each token computes a weighted mix of all tokens' values.
- **Query, key, value:** Projections used to score and combine tokens.
- **Multi-head attention:** Several attention operations in parallel.
- **Causal mask:** Preventing tokens from attending to later positions.
- **Positional encoding:** Information about token positions added to embeddings.
