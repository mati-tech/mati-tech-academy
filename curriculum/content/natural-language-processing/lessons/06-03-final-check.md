---
title: Final check
module: 6
position: 3
minutes: 40
objectives:
  - Review the main ideas of the whole course
  - Plan an NLP project
  - Show the course outcomes in a final quiz
skills: [nlp-text-processing, nlp-models, nlp-applications]
sources:
  - title: "Jurafsky and Martin: Speech and Language Processing (3rd ed. draft)"
    url: https://web.stanford.edu/~jurafsky/slp3/
  - title: "Hugging Face LLM course"
    url: https://huggingface.co/learn/llm-course/chapter1/1
  - title: "Vaswani et al.: Attention is all you need (2017)"
    url: https://arxiv.org/abs/1706.03762
---

## Why this matters

You've built up NLP from the ground: cleaning and tokenising text, subwords, TF-IDF, classifiers, n-gram language models, embeddings, entity recognition, search, neural networks, attention, pretrained models, LLMs, RAG, evaluation, a realistic case study, and multilingual and ethical concerns. This lesson pulls it together into a project plan and ends with the final quiz.

## The course in one page

| Module | Key ideas |
|---|---|
| 1. Foundations | NLP tasks; ambiguity and variation; Unicode normalisation; tokenisation; BPE subwords and token costs |
| 2. Classic | Bag of words, TF-IDF and cosine similarity; classifiers with honest splits and per-class metrics; n-grams, smoothing, perplexity |
| 3. Meaning | Distributional embeddings; BIO tagging and entity-level F1; inverted indexes, BM25 and vocabulary mismatch |
| 4. Neural | Order matters; RNNs and their limits; self-attention, masks and positions; pretraining and fine-tuning |
| 5. LLMs | Decoding settings and prompts; RAG with retrieval thresholds and citations; BLEU/ROUGE limits, kappa, human and LLM judges |
| 6. Practice | Business constraints and confidence thresholds; per-language evaluation; bias measurement and responsible use |

## Worked example: a project plan

**Situation:** a city council wants residents to ask questions about services (waste collection, permits, taxes) in Russian, Tatar and English, through a website assistant.

1. **Scope and risk**: informational answers only, no decisions about individuals; clear notice that it's automated, with a link to a human.
2. **Data**: official service pages and FAQs, chunked with headings and update dates; ownership by each department.
3. **Approach**: RAG: hybrid retrieval (BM25 + multilingual embeddings) over the documents, a retrieval threshold for "I don't know", an LLM instructed to answer only from extracts with citations, in the resident's language.
4. **Language handling**: language detection; Tatar evaluated separately with native speakers; normalisation of scripts and apostrophes.
5. **Evaluation**: 300 real questions per language with reference answers; retrieval hit rate, faithfulness and correctness rated by staff (kappa checked), LLM-as-judge validated against staff ratings; regression suite including prompt injection attempts.
6. **Deployment**: pilot on one service area, monitoring of unanswered questions, feedback buttons and escalations; monthly document refresh.
7. **Ethics and privacy**: no storage of personal data beyond what's needed; equal quality across languages tracked; accessibility of the interface.

## Common mistakes

- **Starting from a model** rather than the problem.
- **No per-language or per-class evaluation.**
- **Skipping strong simple baselines.**
- **No "don't know" path** for questions outside the data.
- **Ignoring privacy, bias and misuse.**

## Try it

Plan, in six lines, a system that extracts invoice number, date, supplier and total from scanned supplier invoices in two languages.

Possible answer: (1) OCR the scans (Tesseract or a cloud OCR service) and keep layout coordinates; (2) define fields and annotate 300 invoices with two annotators, checking agreement; (3) start with rules and regexes for well-formatted fields (dates, totals near "Total"/"Итого") as a baseline; (4) fine-tune a layout-aware model or prompt an LLM with the OCR text and a JSON schema for the rest; (5) evaluate field-level precision and recall per language and supplier, with validation rules (totals add up, dates plausible); (6) route low-confidence extractions to accounts staff, and use their corrections as new training data.

## Where to go next

- Courses here: Building Applications with Large Language Models (production LLM apps), Deep Learning, MLOps: Deploying Machine Learning, Machine Learning Foundations, Statistics for Data Analysis.
- Practice: Hugging Face courses and model hub; Kaggle NLP competitions; build a tokeniser, a BM25 search engine and a small RAG system over documents you care about; contribute datasets or evaluations for an under-served language.
- Reading: Jurafsky and Martin's *Speech and Language Processing* (free draft), *Natural Language Processing with Transformers* (Tunstall, von Werra, Wolf).

## Summary

- NLP combines text processing, representations, models from n-grams to transformers, and applications such as classification, extraction, search and RAG.
- Simple methods remain strong baselines; pretrained transformers and LLMs add context and flexibility at higher cost.
- Good NLP work is evaluated carefully, per language and class, and built responsibly.

## Key terms

- **Baseline:** A simple system to compare more complex ones against.
- **Hybrid retrieval:** Combining lexical and embedding search.
- **Field-level evaluation:** Measuring extraction accuracy per field.
- **OCR:** Optical character recognition, turning images of text into text.
- **Regression suite:** Fixed hard cases run on every change.
