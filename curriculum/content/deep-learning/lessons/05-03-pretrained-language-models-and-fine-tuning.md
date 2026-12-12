---
title: Pretrained language models and fine-tuning
module: 5
position: 3
minutes: 35
objectives:
  - Use Hugging Face pipelines and models for common text tasks
  - Fine-tune a pretrained transformer for text classification
  - Choose between prompting an LLM, fine-tuning and parameter-efficient methods
  - Use sentence embeddings for semantic search
skills: [sequence-models-transformers, pytorch-training]
sources:
  - title: "Hugging Face LLM Course"
    url: https://huggingface.co/learn/llm-course/chapter1/1
  - title: "Hugging Face Transformers documentation: Fine-tuning"
    url: https://huggingface.co/docs/transformers/training
  - title: "Hu et al. (2021): LoRA, Low-Rank Adaptation of Large Language Models"
    url: https://arxiv.org/abs/2106.09685
---

## Why this matters

Almost nobody trains language models from scratch: it costs millions. Instead you take a pretrained model from the Hugging Face Hub and use it directly, fine-tune it on your data, or prompt a large model through an API. Knowing which to choose, and how, is a core skill for any ML engineer today.

## Using pretrained models directly

```python
from transformers import pipeline

classifier = pipeline("sentiment-analysis")           # downloads a default English model
print(classifier("The delivery was late again and nobody answered my calls."))
# a list like [{'label': 'NEGATIVE', 'score': 0.99...}]

zero_shot = pipeline("zero-shot-classification", model="facebook/bart-large-mnli")
print(zero_shot("My card was charged twice for one order",
                candidate_labels=["billing", "delivery", "account access"]))
```

Pipelines exist for translation, summarisation, named-entity recognition, question answering, speech recognition and more. Always choose the model deliberately (language, size, licence) rather than relying on the default, and pin its name.

## Fine-tuning for classification

When you have labelled examples (a few hundred to tens of thousands), fine-tuning an encoder usually gives the best accuracy per unit of cost:

```python
from datasets import load_dataset
from transformers import (AutoTokenizer, AutoModelForSequenceClassification,
                          TrainingArguments, Trainer)
import numpy as np

name = "distilbert-base-uncased"          # for many languages, try "xlm-roberta-base"
data = load_dataset("csv", data_files={"train": "train.csv", "validation": "val.csv"})  # columns: text, label
tok = AutoTokenizer.from_pretrained(name)
data = data.map(lambda b: tok(b["text"], truncation=True, max_length=256), batched=True)

model = AutoModelForSequenceClassification.from_pretrained(name, num_labels=5)

def accuracy(eval_pred):
    logits, labels = eval_pred
    return {"accuracy": (np.argmax(logits, axis=1) == labels).mean()}

args = TrainingArguments(
    output_dir="out", learning_rate=2e-5, num_train_epochs=3,
    per_device_train_batch_size=16, weight_decay=0.01, warmup_ratio=0.1,
    eval_strategy="epoch", save_strategy="epoch", load_best_model_at_end=True,
)
trainer = Trainer(model=model, args=args, train_dataset=data["train"],
                  eval_dataset=data["validation"], processing_class=tok, compute_metrics=accuracy)
trainer.train()
```

Everything from earlier lessons applies: a small learning rate (2e-5), warm-up, weight decay, choosing the best checkpoint on validation, and a separate test set. `Trainer` handles the loop, batching with padding, and GPUs. Argument names change between library versions, so check the documentation for the version you install.

## Large language models: prompt, fine-tune or adapt?

| Approach | When | Cost |
| --- | --- | --- |
| **Prompting** an LLM (zero- or few-shot, through an API or an open model) | Little or no labelled data; varied tasks; fast prototype | No training; pay per request; data leaves your systems if using an API |
| **Retrieval-augmented generation (RAG)** | Answers must use your documents and stay current | Embedding search + prompting |
| **Fine-tuning a small encoder** | One well-defined classification or extraction task with labels | Cheap to train and run; very fast |
| **Parameter-efficient fine-tuning (LoRA, QLoRA)** of an open LLM | Need a specific style, format or domain behaviour | One GPU; trains small adapter matrices instead of all weights |

**LoRA** freezes the original weights and learns small low-rank update matrices (often less than 1% of the parameters), so a 7-billion-parameter model can be adapted on one GPU. QLoRA does the same on a 4-bit quantised model.

A sensible order: try prompting first to see what's possible, measure on a labelled test set, and fine-tune when you need better accuracy, lower cost per request, or to keep data in-house.

## Sentence embeddings and semantic search

```python
from sentence_transformers import SentenceTransformer, util

model = SentenceTransformer("sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2")
docs = ["How do I reset my password?", "Opening hours of the Kabul branch",
        "Refund for a cancelled order"]
doc_emb = model.encode(docs, normalize_embeddings=True)
query_emb = model.encode("I forgot my login", normalize_embeddings=True)
print(util.cos_sim(query_emb, doc_emb))     # the password document scores highest
```

This is the retrieval step of RAG: embed documents once, store the vectors (in a vector database or pgvector), embed each query and fetch the closest documents.

## Common mistakes

- **Large learning rates** when fine-tuning (use about 1e-5 to 5e-5).
- **An English-only model for multilingual users.** Check the model card's languages.
- **Truncating long documents silently** at 512 tokens and losing the key part.
- **Trusting LLM output without evaluation.** Build a labelled test set and measure.
- **Sending personal or confidential data to an external API** without permission and a data agreement.

## Try it

1. A bank has 20,000 labelled customer messages in Dari, Pashto and English for 8 categories. Prompt an LLM or fine-tune? Which model?
2. Why can LoRA fine-tune a large model on one GPU?

Possible answers: 1. Fine-tuning a multilingual encoder such as XLM-RoBERTa is a strong choice: plenty of labels, a fixed task, cheap and fast in production, and the data stays in-house. Compare against a prompted LLM on the same test set if possible. 2. It freezes the original weights and trains only small low-rank matrices, so the gradients and optimiser state are tiny; with QLoRA the frozen model is also stored in 4 bits.

## Summary

- Use pretrained models from the Hub through pipelines or Auto classes; choose them deliberately.
- Fine-tune encoders for classification with small learning rates and the usual validation discipline.
- Prompting, RAG, encoder fine-tuning and LoRA each fit different needs; measure on a test set.
- Sentence embeddings power semantic search and retrieval for RAG.

## Key terms

- **Pretrained model:** A model already trained on large data, ready to use or fine-tune.
- **Pipeline:** A Hugging Face helper that bundles tokenizer, model and post-processing.
- **Zero-shot / few-shot:** Solving a task from instructions alone / with a few examples in the prompt.
- **LoRA:** Fine-tuning by learning small low-rank updates while freezing the original weights.
- **RAG:** Retrieval-augmented generation: fetching relevant documents and giving them to an LLM.
