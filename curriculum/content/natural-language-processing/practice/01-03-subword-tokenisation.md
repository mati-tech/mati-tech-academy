---
title: Build and compare tokenisers
kind: homework
submit: [link, text]
points: 15
minutes: 180
---

## Task

1. Collect a few thousand sentences of text in two languages you know (for example Russian and English, or Uzbek and English) from openly licensed sources.
2. Write a normaliser and a word tokeniser, and implement BPE training and tokenisation from scratch.
3. Train BPE vocabularies of 500 and 2,000 merges; compare tokens per word for each language, and show how new words are split.
4. If possible, compare with an existing tokenizer (for example a Hugging Face model's) and discuss the cost implications for each language.

## What to hand in

A link to your code, and a text answer with your comparison tables and discussion.

## How it's graded

| Criterion | Points |
| --- | --- |
| Correct normalisation and tokenisation | 4 |
| Working BPE implementation | 5 |
| Clear language comparison | 3 |
| Discussion of costs and fairness | 3 |
