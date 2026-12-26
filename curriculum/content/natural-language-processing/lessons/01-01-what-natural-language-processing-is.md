---
title: What natural language processing is
module: 1
position: 1
minutes: 25
preview: true
objectives:
  - Describe common NLP tasks
  - Explain why language is hard for computers
  - Trace the history from rules to transformers
skills: [nlp-text-processing]
sources:
  - title: "Jurafsky and Martin: Speech and Language Processing (3rd ed. draft)"
    url: https://web.stanford.edu/~jurafsky/slp3/
  - title: "Vaswani et al.: Attention is all you need (2017)"
    url: https://arxiv.org/abs/1706.03762
  - title: "Devlin et al.: BERT, pre-training of deep bidirectional transformers (2018)"
    url: https://arxiv.org/abs/1810.04805
---

## Why this matters

Language is how people store and share almost everything they know: emails, contracts, medical notes, reviews, laws, chats, code comments. **Natural language processing** (NLP) lets computers search, sort, translate, summarise and answer questions about that text. It powers search engines, spam filters, translation, voice assistants, customer support routing and today's large language models. Understanding how it works, from simple word counts to transformers, helps you choose the right tool and know when it will fail.

## Common tasks

| Task | Example |
|---|---|
| Text classification | Spam or not; route a ticket to billing; detect sentiment |
| Sequence labelling | Find names, places and dates (named entity recognition); part-of-speech tags |
| Search and retrieval | Rank documents for a query |
| Language modelling | Predict the next word; autocomplete |
| Generation | Summarise, translate, answer questions, write drafts |
| Information extraction | Turn invoices or reports into structured data |
| Speech | Speech recognition and synthesis (often combined with NLP) |

## Why language is hard

- **Ambiguity**: "I saw her duck" (a bird or a movement?); "bank" (river or money?).
- **Context and world knowledge**: "The trophy didn't fit in the suitcase because it was too big": what was too big?
- **Variation**: spelling mistakes, slang, emojis, dialects, code-switching between languages.
- **Many languages and scripts**, with different word boundaries (Chinese and Japanese don't use spaces) and rich morphology (Turkish, Finnish, Russian).
- **Long-range dependencies**: meaning can depend on something said paragraphs earlier.

## A first program: counting is already useful

Even simple counting reveals a lot. The example finds the most frequent words in a few customer reviews, before and after removing very common function words, and a crude sentiment score from small word lists:

```python
import re
from collections import Counter
reviews = ["The delivery was fast and the bag is beautiful. Great quality!",
           "Terrible service. The bag arrived damaged and the delivery was late.",
           "Good price, fast delivery, but the strap broke after a week.",
           "Beautiful colour and great quality. I would buy again."]
tokens = [t for r in reviews for t in re.findall(r"[a-z']+", r.lower())]
print("most common words:", Counter(tokens).most_common(6))
STOP = {"the", "and", "was", "a", "is", "i", "but", "after", "would", "again"}
print("without stop words:", Counter(t for t in tokens if t not in STOP).most_common(6))
POS, NEG = {"fast", "beautiful", "great", "good"}, {"terrible", "damaged", "late", "broke"}
for r in reviews:
    words = re.findall(r"[a-z']+", r.lower())
    score = sum(w in POS for w in words) - sum(w in NEG for w in words)
    print(f"{score:+d}  {r}")
```

```text
most common words: [('the', 5), ('delivery', 3), ('and', 3), ('was', 2), ('fast', 2), ('bag', 2)]
without stop words: [('delivery', 3), ('fast', 2), ('bag', 2), ('beautiful', 2), ('great', 2), ('quality', 2)]
+3  The delivery was fast and the bag is beautiful. Great quality!
-3  Terrible service. The bag arrived damaged and the delivery was late.
+1  Good price, fast delivery, but the strap broke after a week.
+2  Beautiful colour and great quality. I would buy again.
```

Counting shows what customers talk about (delivery, bags, quality) and a word-list score roughly separates happy from unhappy reviews. But it can't handle "not great", sarcasm or a new word like "flimsy". The rest of this course moves from such hand-made rules to models that learn from data and context.

## A short history

- **1950s–1980s, rules**: hand-written grammars and dictionaries (early machine translation, ELIZA).
- **1990s–2000s, statistics**: n-gram language models, Naive Bayes, hidden Markov models, statistical machine translation, learned from large text collections.
- **2013–2017, neural networks and embeddings**: word2vec, recurrent networks (LSTMs), sequence-to-sequence translation.
- **2017 onwards, transformers**: attention-based models ("Attention is all you need"), pretrained encoders such as BERT (2018) and generative models (GPT series), leading to today's large language models.

Older methods remain useful: they're fast, cheap, explainable and often good enough, and they explain what the newer models do.

## Common mistakes

- **Using a large model** for a problem a keyword rule or TF-IDF classifier solves well.
- **Ignoring language and domain differences** (models trained on news fail on medical notes).
- **Trusting word lists** that miss negation and context.
- **Forgetting evaluation** on realistic data.
- **Assuming English-only** methods work for all languages.

## Try it

For each problem, suggest a task type and a simple first approach: (a) flag emails asking for a refund; (b) find company names in news articles; (c) let staff search 10,000 internal policies.

Possible answer: (a) text classification, starting with TF-IDF and logistic regression trained on a few hundred labelled emails (lesson 2.2); (b) named entity recognition with a pretrained model such as spaCy's, checked on a sample (lesson 3.2); (c) search with an inverted index and BM25 (lesson 3.3), later adding embeddings or RAG for question answering (lesson 5.2).

## Summary

- NLP lets computers classify, label, search, model and generate language for countless applications.
- Language is hard because of ambiguity, context, variation, many languages and long-range dependencies.
- The field moved from rules to statistics, embeddings and transformers; simpler methods still matter.

## Key terms

- **Natural language processing (NLP):** Computing with human language.
- **Token:** A unit of text such as a word or subword.
- **Stop words:** Very common words often removed in simple methods.
- **Named entity recognition:** Finding names of people, places, organisations and similar.
- **Transformer:** A neural architecture based on attention.
