---
title: Attention and transformers
module: 5
position: 2
minutes: 40
objectives:
  - Compute scaled dot-product attention step by step
  - Explain queries, keys, values and multi-head attention
  - Describe the transformer block and positional information
  - Distinguish encoder, decoder and encoder-decoder models
skills: [sequence-models-transformers]
sources:
  - title: "Vaswani et al. (2017): Attention Is All You Need"
    url: https://arxiv.org/abs/1706.03762
  - title: "Jay Alammar: The Illustrated Transformer"
    url: https://jalammar.github.io/illustrated-transformer/
  - title: "PyTorch documentation: scaled_dot_product_attention"
    url: https://docs.pytorch.org/docs/stable/generated/torch.nn.functional.scaled_dot_product_attention.html
---

## Why this matters

The transformer is the architecture behind ChatGPT, Claude, BERT, translation systems, speech recognition (Whisper), and vision transformers. Its core idea, **attention**, lets every token look directly at every other token and decide what's relevant. Understanding it turns "large language model" from magic into mechanics.

## The idea

In "The farmer sold the maize because **it** was ripe", the meaning of "it" depends on "maize". Attention lets the representation of "it" pull in information from "maize" directly, no matter how far apart they are, and for all tokens at once (in parallel on a GPU).

## Queries, keys and values

Each token's embedding x is multiplied by three learned matrices to get:

- a **query** q ("what am I looking for?"),
- a **key** k ("what do I contain?"),
- a **value** v ("what do I pass on if chosen?").

Attention for all tokens at once:

**Attention(Q, K, V) = softmax(Q·Kᵀ / √d) · V**

1. Scores: each query is compared with every key by a dot product.
2. Divide by √d (d = key dimension) so scores don't get too large and make softmax too sharp.
3. Softmax each row: attention weights that sum to 1.
4. Output: a weighted average of the values.

Here it is in NumPy for 4 tokens with 3-dimensional vectors (random weights, so the numbers only show the mechanics):

```python
import numpy as np
np.random.seed(0)

tokens = ["the", "maize", "was", "ripe"]
X = np.random.randn(4, 3)                        # one embedding per token
Wq, Wk, Wv = (0.5 * np.random.randn(3, 3) for _ in range(3))
Q, K, V = X @ Wq, X @ Wk, X @ Wv

def softmax(z):
    e = np.exp(z - z.max(axis=-1, keepdims=True))
    return e / e.sum(axis=-1, keepdims=True)

scores = Q @ K.T / np.sqrt(K.shape[1])
weights = softmax(scores)
output = weights @ V

np.set_printoptions(precision=2, suppress=True)
print("attention weights (row = query token):")
for t, row in zip(tokens, weights):
    print(f"  {t:>5}: {row}   sum={row.sum():.2f}")
print("output shape:", output.shape)

# causal mask: a token may only attend to itself and earlier tokens (used in GPT-style models)
mask = np.triu(np.ones((4, 4), dtype=bool), k=1)
causal = softmax(np.where(mask, -np.inf, scores))
print("causal weights for 'was':", causal[2])
```

```text
attention weights (row = query token):
    the: [0.11 0.74 0.1  0.05]   sum=1.00
  maize: [0.4  0.02 0.07 0.52]   sum=1.00
    was: [0.26 0.27 0.2  0.27]   sum=1.00
   ripe: [0.05 0.84 0.09 0.02]   sum=1.00
output shape: (4, 3)
causal weights for 'was': [0.35 0.37 0.28 0.  ]
```

Each row of weights sums to 1, and with the causal mask "was" can't look at "ripe", which comes later. In PyTorch the whole computation is `torch.nn.functional.scaled_dot_product_attention(q, k, v, is_causal=True)`, which uses fast fused kernels.

## Multi-head attention

One attention pattern can't capture everything (grammar, meaning, which noun a pronoun refers to). **Multi-head attention** runs several attentions in parallel (for example 8 or 12 heads), each with its own smaller Q, K, V projections, then concatenates and projects the results. Different heads learn to focus on different relationships.

## Positional information

Attention by itself ignores order: shuffling the tokens just shuffles the outputs. Transformers add **positional information**: learned position embeddings, sinusoidal encodings (the original paper), or rotary embeddings (RoPE, used by most modern LLMs) that rotate queries and keys according to position.

## The transformer block

A transformer stacks N identical blocks (12 in BERT-base, dozens in large LLMs). Each block (in the common pre-norm form):

```text
x = x + MultiHeadAttention(LayerNorm(x))     # tokens exchange information
x = x + FeedForward(LayerNorm(x))            # each token processed separately (2 linear layers + GELU)
```

Residual connections and layer normalisation (lesson 3.3) make deep stacks trainable. PyTorch has `nn.TransformerEncoderLayer`, but in practice you'll mostly load pretrained transformers (lesson 5.3).

## Three families

| Family | Attention | Trained to | Examples | Good for |
| --- | --- | --- | --- | --- |
| **Encoder** | Every token sees every token | Fill in masked words | BERT, RoBERTa, XLM-R | Classification, named entities, embeddings and search |
| **Decoder** | Causal (only earlier tokens) | Predict the next token | GPT, Llama, Claude, Mistral | Generating text, chat, code |
| **Encoder-decoder** | Encoder full, decoder causal + cross-attention to the encoder | Map input to output text | T5, BART, Whisper, NLLB | Translation, summarisation, speech to text |

A decoder generates text one token at a time: predict a probability distribution over the vocabulary, pick a token (greedy, or sample with a **temperature**), append it, repeat.

**Cost:** attention compares every token with every other, so compute and memory grow with the **square** of the sequence length. That's why models have a context limit and why long-context techniques exist.

## Common mistakes

- **Forgetting the √d scaling** or the causal mask when implementing attention.
- **Assuming attention weights are a full explanation** of a model's decision; they're one signal among many.
- **Training a transformer from scratch on a small dataset**; fine-tune a pretrained one.
- **Ignoring the quadratic cost** when feeding very long inputs.

## Try it

1. A sequence has 2,048 tokens. How many query–key scores does one attention head compute? What happens if the sequence doubles?
2. Which family would you choose for (a) sorting customer messages into 5 topics, (b) translating Dari to English, (c) a chatbot?

Possible answers: 1. 2,048² ≈ 4.2 million; doubling to 4,096 gives about 16.8 million, four times as many. 2. (a) An encoder such as BERT or XLM-R (multilingual) fine-tuned for classification; (b) an encoder-decoder translation model such as NLLB or a large decoder LLM; (c) a decoder (GPT-style) model.

## Summary

- Attention: softmax(QKᵀ/√d)·V lets every token draw information from every other token in parallel.
- Multi-head attention learns several relationships; positional encodings add order.
- A transformer block = attention + feed-forward, each with layer norm and a residual connection.
- Encoders understand, decoders generate (causal mask), encoder-decoders transform one sequence into another. Cost grows with the square of the length.

## Key terms

- **Attention:** A weighted average of values, with weights from query–key similarity.
- **Query, key, value:** Learned projections of each token used in attention.
- **Causal mask:** Prevents tokens from attending to later tokens.
- **Multi-head attention:** Several attention computations in parallel.
- **Positional encoding:** Information added so the model knows token order.
- **Context window:** The maximum number of tokens a model can process at once.
