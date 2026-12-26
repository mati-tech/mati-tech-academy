---
title: Pretrained models and fine-tuning
module: 4
position: 3
minutes: 40
objectives:
  - Explain pretraining objectives
  - Fine-tune models for tasks
  - Choose between encoder and decoder models
skills: [nlp-models, nlp-applications]
sources:
  - title: "Devlin et al.: BERT, pre-training of deep bidirectional transformers (2018)"
    url: https://arxiv.org/abs/1810.04805
  - title: "Hugging Face: Fine-tuning a pretrained model"
    url: https://huggingface.co/docs/transformers/training
  - title: "Hu et al.: LoRA, low-rank adaptation of large language models (2021)"
    url: https://arxiv.org/abs/2106.09685
---

## Why this matters

Labelled data is expensive; unlabelled text is everywhere. **Pretraining** teaches a model general language knowledge from huge unlabelled corpora; **fine-tuning** then adapts it to a specific task with a modest labelled set. This transfer learning is why a few thousand labelled support tickets can produce a classifier that understands synonyms, typos and phrasing it never saw in training, and why almost nobody trains NLP models from scratch any more.

## Pretraining objectives

- **Masked language modelling** (BERT, RoBERTa): hide 15% of tokens and predict them from both sides; produces strong bidirectional encoders.
- **Next-token prediction** (GPT, LLaMA, Claude): predict each token from the previous ones; produces generative decoders.
- **Span corruption / denoising** (T5, BART): reconstruct removed spans; encoder–decoder models.
- **Contrastive objectives** (sentence-transformers, E5): pull similar sentences together and push others apart, producing embeddings for search.

## Transfer in miniature

The example "pretrains" word vectors on a large unlabelled corpus (with the PPMI + SVD method of lesson 3.1), then trains a topic classifier on **only 20 labelled sentences** that mention just a few food and transport words. The test sentences use other words the labelled set never contained:

```python
import random, numpy as np
from collections import Counter
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
random.seed(7)
food = ["pizza", "soup", "plov", "bread", "salad", "noodles"]; transport = ["bus", "car", "tram", "train", "bike", "taxi"]
ctx = {"food": ["i ate {} for lunch", "the {} was delicious", "she cooked {} tonight", "a plate of {}"],
       "transport": ["i took the {} to work", "the {} was late", "we waited for the {}", "the {} was crowded"]}
unlabelled = [random.choice(ctx[t]).format(random.choice(food if t == "food" else transport)).split()
              for t in random.choices(["food", "transport"], k=20000)]                    # step 1: lots of unlabelled text
vocab = sorted({w for s in unlabelled for w in s}); idx = {w: i for i, w in enumerate(vocab)}
C = np.zeros((len(vocab), len(vocab)))
for s in unlabelled:
    for i, w in enumerate(s):
        for j in range(max(0, i - 2), min(len(s), i + 3)):
            if i != j: C[idx[w], idx[s[j]]] += 1
P = C / C.sum(); ppmi = np.maximum(np.log(np.where(P > 0, P / (P.sum(1, keepdims=True) * P.sum(0, keepdims=True)), 1)), 0)
U, S, _ = np.linalg.svd(ppmi); E = U[:, :8] * S[:8]
def embed(text): return np.mean([E[idx[w]] for w in text.split() if w in idx], axis=0)

seen_food, seen_tr = ["pizza", "soup"], ["bus", "car"]                                     # step 2: tiny labelled set
labelled = [(f"my {w} is here", 0) for w in seen_food for _ in range(5)] + [(f"my {w} is here", 1) for w in seen_tr for _ in range(5)]
test = [(f"my {w} is here", 0) for w in ["plov", "bread", "salad", "noodles"]] + [(f"my {w} is here", 1) for w in ["tram", "train", "bike", "taxi"]]
Xl, yl = [t for t, _ in labelled], [l for _, l in labelled]; Xt, yt = [t for t, _ in test], [l for _, l in test]
tf = TfidfVectorizer().fit(Xl)
acc_tfidf = LogisticRegression().fit(tf.transform(Xl), yl).score(tf.transform(Xt), yt)
acc_emb = LogisticRegression().fit(np.array([embed(t) for t in Xl]), yl).score(np.array([embed(t) for t in Xt]), yt)
print(f"labelled examples: {len(labelled)}, test words never labelled: {[t.split()[1] for t in Xt]}")
print(f"TF-IDF trained on labels only:    accuracy {acc_tfidf:.2f}")
print(f"pretrained embeddings + labels:   accuracy {acc_emb:.2f}")
```

```text
labelled examples: 20, test words never labelled: ['plov', 'bread', 'salad', 'noodles', 'tram', 'train', 'bike', 'taxi']
TF-IDF trained on labels only:    accuracy 0.50
pretrained embeddings + labels:   accuracy 1.00
```

TF-IDF, which only knows the labelled words, can't tell "plov" from "tram" and scores at chance. The model built on pretrained vectors classifies the unseen words correctly, because pretraining already placed "plov" near "pizza" and "tram" near "bus". Fine-tuning BERT-style models works on the same principle at a vastly larger scale: the model brings knowledge of language; your labels only teach the task.

## Fine-tuning in practice

With Hugging Face Transformers, fine-tuning a classifier looks like this (not run here: it needs the library, model download and ideally a GPU):

```text
from datasets import load_dataset
from transformers import AutoTokenizer, AutoModelForSequenceClassification, TrainingArguments, Trainer
tok = AutoTokenizer.from_pretrained("distilbert-base-multilingual-cased")
model = AutoModelForSequenceClassification.from_pretrained("distilbert-base-multilingual-cased", num_labels=4)
ds = load_dataset("csv", data_files={"train": "tickets_train.csv", "test": "tickets_test.csv"})
ds = ds.map(lambda b: tok(b["text"], truncation=True, max_length=128), batched=True)
args = TrainingArguments("out", num_train_epochs=3, learning_rate=2e-5, per_device_train_batch_size=16, eval_strategy="epoch")
Trainer(model=model, args=args, train_dataset=ds["train"], eval_dataset=ds["test"], processing_class=tok).train()
```

Choices: **full fine-tuning** (update all weights; best quality, most memory), **parameter-efficient fine-tuning** such as **LoRA** (train small low-rank adapters; a fraction of the memory, easy to swap per task), or **no fine-tuning** at all: use embeddings with a simple classifier, or prompt an LLM with instructions and a few examples (lesson 5.1).

## Encoder or decoder?

| Need | Good choice |
|---|---|
| Classification, NER, embeddings, search at scale, low latency | Fine-tuned encoder (BERT, RoBERTa, multilingual variants, ModernBERT) |
| Generation, summarisation, open-ended answers, many tasks with few labels | Decoder LLM, prompted or fine-tuned |
| Translation, structured rewriting | Encoder–decoder (T5, NLLB) or LLM |

## Common mistakes

- **Training from scratch** when a pretrained model exists.
- **Learning rates too high**, destroying pretrained knowledge (catastrophic forgetting).
- **Mismatched tokenizer** and model.
- **A large LLM** for a high-volume classification task a small encoder handles cheaply.
- **Ignoring the pretraining language and domain** (an English model on Russian tickets).

## Try it

You have 3,000 labelled tickets in Russian and Uzbek, need 20 ms latency at 200 requests per second, and run on CPUs. What approach do you choose?

Possible answer: fine-tune a small multilingual encoder (for example a multilingual DistilBERT or MiniLM model) on the 3,000 tickets, export it to ONNX and quantise it for fast CPU inference; compare with a TF-IDF baseline and a multilingual sentence embedding + logistic regression model. Check per-language performance and latency under load. An LLM would likely be too slow and expensive for this volume.

## Summary

- Pretraining on unlabelled text (masked LM, next-token prediction, denoising, contrastive) gives models general language knowledge.
- Fine-tuning or adapters (LoRA) adapt them to tasks with small labelled sets; pretrained knowledge generalises to unseen words and phrasing.
- Choose encoders for fast understanding tasks and decoders for generation; match language, domain and cost.

## Key terms

- **Pretraining:** Training on large unlabelled data with a self-supervised objective.
- **Fine-tuning:** Further training a pretrained model on a specific task.
- **Masked language modelling:** Predicting hidden tokens from context.
- **LoRA:** Low-rank adapters for parameter-efficient fine-tuning.
- **Transfer learning:** Reusing knowledge learned on one task for another.
