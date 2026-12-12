---
title: Embeddings and sequence models
module: 5
position: 1
minutes: 30
objectives:
  - Turn text into tokens and token IDs
  - Explain embeddings and measure similarity between them
  - Describe how recurrent networks process sequences and their limits
  - Build a simple text classifier with an embedding layer
skills: [sequence-models-transformers]
sources:
  - title: "PyTorch documentation: nn.Embedding"
    url: https://docs.pytorch.org/docs/stable/generated/torch.nn.Embedding.html
  - title: "Hugging Face LLM Course: Tokenizers"
    url: https://huggingface.co/learn/llm-course/chapter2/4
  - title: "Christopher Olah: Understanding LSTM Networks"
    url: https://colah.github.io/posts/2015-08-Understanding-LSTMs/
---

## Why this matters

Text, speech, sensor readings and transactions are **sequences**: order matters and lengths vary. Networks need a way to turn words into numbers that carry meaning, and a way to combine information along a sequence. Embeddings and sequence models are that foundation, and they lead directly to transformers in the next lesson.

## From text to numbers: tokens

A **tokeniser** splits text into tokens and maps each to an integer ID from a fixed **vocabulary**:

- Word-level: "the farmers sell maize" → ["the", "farmers", "sell", "maize"]. Simple, but unknown words become `<unk>`.
- **Subword** (BPE, WordPiece, SentencePiece), used by modern models: rare words are split into pieces, such as "unhappiness" → ["un", "happi", "ness"]. Any text can be represented, in any language, with a vocabulary of about 30,000–250,000 tokens.

Sequences in a batch are **padded** to the same length with a padding ID, and an **attention mask** marks which positions are real.

## Embeddings

An ID is just a label; ID 512 isn't "bigger" than ID 7. An **embedding layer** is a learned lookup table: each token ID maps to a vector of, say, 256 numbers.

```python
import torch
from torch import nn
emb = nn.Embedding(num_embeddings=30_000, embedding_dim=256, padding_idx=0)
ids = torch.tensor([[12, 845, 3, 0, 0]])       # one sentence, padded to length 5
print(emb(ids).shape)                          # torch.Size([1, 5, 256])
```

During training, tokens used in similar contexts get similar vectors. Similarity is measured with **cosine similarity** (the cosine of the angle between vectors: 1 means same direction, 0 unrelated). A toy example with hand-made 3-dimensional vectors:

```python
import numpy as np

vec = {"maize":  np.array([0.9, 0.1, 0.0]),
       "wheat":  np.array([0.8, 0.2, 0.1]),
       "laptop": np.array([0.0, 0.1, 0.9])}

def cosine(a, b):
    return a @ b / (np.linalg.norm(a) * np.linalg.norm(b))

for w1, w2 in [("maize", "wheat"), ("maize", "laptop")]:
    print(f"{w1:>6} vs {w2:<7} {cosine(vec[w1], vec[w2]):.2f}")
```

```text
 maize vs wheat   0.98
 maize vs laptop  0.01
```

Embeddings of whole sentences or documents (from pretrained models) power semantic search, recommendation and clustering, and they're how retrieval-augmented generation (RAG) systems find relevant passages.

## Recurrent neural networks

A **recurrent neural network (RNN)** reads a sequence one step at a time, keeping a **hidden state** that summarises what it has seen: h_t = tanh(W·x_t + U·h_(t−1) + b). The same weights are used at every step.

Plain RNNs struggle with long sequences because gradients vanish as they flow back through many steps. **LSTMs** and **GRUs** add gates that control what to keep, forget and output, so they remember information over longer spans. They were the standard for text, speech and time series until about 2018.

```python
class TextClassifier(nn.Module):
    def __init__(self, vocab_size, num_classes, dim=128):
        super().__init__()
        self.emb = nn.Embedding(vocab_size, dim, padding_idx=0)
        self.lstm = nn.LSTM(dim, dim, batch_first=True, bidirectional=True)
        self.head = nn.Linear(2 * dim, num_classes)

    def forward(self, ids):                       # ids: (batch, seq_len)
        out, (h, c) = self.lstm(self.emb(ids))    # h: (2, batch, dim) for the two directions
        return self.head(torch.cat([h[0], h[1]], dim=1))
```

A simpler, surprisingly strong baseline: average the embeddings of all (non-padding) tokens and put a linear layer on top.

Limits of RNNs: they process tokens **one after another**, so they can't use the GPU's parallelism along the sequence, and distant tokens still interact only through many steps. Attention fixes both.

## Common mistakes

- **Treating token IDs as numeric features** instead of using embeddings.
- **Including padding in averages or losses**; use the mask or `padding_idx`.
- **Building your own vocabulary** when a pretrained tokeniser and model are available (lesson 5.3).
- **Using a tokeniser that doesn't match the pretrained model.**

## Try it

1. Why would cosine similarity between the embeddings of "doctor" and "nurse" be high after training?
2. A word-level vocabulary was built from news articles. What happens to the Pashto or Swahili words in a user's message, and how do subword tokenisers help?

Possible answers: 1. They appear in similar contexts (hospital, patient, treatment), and training pushes tokens with similar contexts to similar vectors. 2. Unseen words become `<unk>` and their meaning is lost. Subword tokenisers (especially multilingual ones trained on many languages) split any word into known pieces, so nothing is lost, though poorly covered languages may need many tokens per word.

## Summary

- Tokenisers turn text into IDs (modern ones use subwords); batches are padded with masks.
- Embedding layers map IDs to learned vectors; similar meanings end up close (cosine similarity).
- RNNs, LSTMs and GRUs process sequences step by step with a hidden state, but are slow and struggle with long-range links.

## Key terms

- **Token / vocabulary:** A unit of text / the fixed set of tokens a model knows.
- **Embedding:** A learned vector representing a token or item.
- **Cosine similarity:** A measure of how closely two vectors point in the same direction.
- **RNN / LSTM / GRU:** Networks that process sequences step by step with a hidden state.
- **Attention mask:** Marks which positions are real tokens rather than padding.
