---
title: N-gram language models
module: 2
position: 3
minutes: 40
objectives:
  - Estimate word probabilities from text
  - Handle unseen words with smoothing
  - Measure perplexity and generate text
skills: [nlp-models]
sources:
  - title: "Jurafsky and Martin: SLP3, chapter 3 (n-gram language models)"
    url: https://web.stanford.edu/~jurafsky/slp3/3.pdf
  - title: "Chen and Goodman: An empirical study of smoothing techniques for language modeling (1998)"
    url: https://dash.harvard.edu/handle/1/25104739
  - title: "Shannon: A mathematical theory of communication (1948)"
    url: https://people.math.harvard.edu/~ctm/home/text/others/shannon/entropy/entropy.pdf
---

## Why this matters

A **language model** assigns probabilities to sequences of words: how likely is "the parcel arrived" compared with "parcel the arrived"? That single ability underlies autocomplete, spelling correction, speech recognition, machine translation and, scaled up enormously, today's large language models, which are trained to predict the next token. N-gram models are the simplest language models, and they introduce ideas that still matter: conditional probability, sparsity, smoothing, perplexity and sampling.

## The idea

The probability of a sentence is the product of each word's probability given the previous ones. N-gram models approximate this by looking back only n − 1 words:

- **Bigram**: P(arrived | parcel) = count(parcel arrived) / count(parcel).
- **Trigram**: P(arrived | the parcel), more context but sparser counts.

Most possible n-grams never appear in training, so their count is zero and a single unseen pair would make a whole sentence impossible. **Smoothing** fixes this: add-k (pretend every pair was seen k times), interpolation (mix trigram, bigram and unigram estimates), and Kneser–Ney (the classic best method for n-grams).

**Perplexity** measures how surprised a model is by test text: the exponential of the average negative log probability per word. Lower is better; a perplexity of 50 means the model is, on average, as uncertain as choosing among 50 equally likely words.

## A bigram model with smoothing

```python
import math, random, re
from collections import Counter
train_text = """the parcel arrived late . the parcel arrived damaged . the courier called me . the courier left the parcel at the door .
my order arrived on time . my order was late . the order was cancelled . the courier was friendly . the parcel was missing .
i called the shop . the shop sent a new parcel . the new parcel arrived today . my refund arrived today . the refund was late ."""
test_sentences = ["the parcel was late .", "my parcel arrived on time .", "the courier sent a refund .", "late parcel the arrived ."]
tok = lambda s: ["<s>"] + s.split() + ["</s>"]
train = [tok(s.strip() + " .") for s in train_text.replace("\n", " ").split(" . ") if s.strip()]
uni = Counter(w for s in train for w in s); bi = Counter(p for s in train for p in zip(s, s[1:]))
V = len(uni)
def p_addk(w, prev, k): return (bi[prev, w] + k) / (uni[prev] + k * V)
def p_interp(w, prev, lam=0.7):
    total = sum(uni.values())
    return lam * (bi[prev, w] / uni[prev] if uni[prev] else 0) + (1 - lam) * (uni[w] + 1) / (total + V)
def perplexity(sentence, p):
    s = tok(sentence); logp = sum(math.log(p(w, prev)) for prev, w in zip(s, s[1:]))
    return math.exp(-logp / (len(s) - 1))
print(f"vocabulary {V} words, {len(bi)} distinct bigrams seen in training")
print(f"unsmoothed P(sent | courier) = {bi['courier', 'sent'] / uni['courier']:.2f} -> any sentence containing it gets probability 0")
for sent in test_sentences:
    print(f"{sent:30} perplexity add-1 {perplexity(sent, lambda w, p: p_addk(w, p, 1)):6.1f}   add-0.01 {perplexity(sent, lambda w, p: p_addk(w, p, 0.01)):6.1f}"
          f"   interpolated {perplexity(sent, p_interp):6.1f}")
random.seed(1)
def generate(max_len=12):
    out, prev = [], "<s>"
    for _ in range(max_len):
        cands = [w for w in uni if w != "<s>"]
        w = random.choices(cands, weights=[p_interp(c, prev) for c in cands])[0]
        if w == "</s>": break
        out.append(w); prev = w
    return " ".join(out)
for _ in range(3): print("generated:", generate())
```

```text
vocabulary 29 words, 53 distinct bigrams seen in training
unsmoothed P(sent | courier) = 0.00 -> any sentence containing it gets probability 0
the parcel was late .          perplexity add-1    7.3   add-0.01    2.1   interpolated    2.7
my parcel arrived on time .    perplexity add-1   11.9   add-0.01    4.4   interpolated    4.2
the courier sent a refund .    perplexity add-1   12.7   add-0.01   13.6   interpolated   11.2
late parcel the arrived .      perplexity add-1   24.2   add-0.01  247.0   interpolated   30.1
generated: the shop sent a new parcel left late . the shop .
generated: my the courier was late cancelled door the the courier was .
generated: the courier the parcel .
```

Without smoothing, "the courier sent a refund" is impossible because "courier sent" never appeared. Smoothing gives unseen pairs a little probability. Add-1 smoothing takes too much probability from seen pairs in a small corpus, so even familiar sentences look surprising. A tiny k fits familiar text very well but punishes unseen pairs harshly (13.6 for the courier sentence, 247 for the scrambled one); interpolation with unigram probabilities balances the two and gives the best score on the unfamiliar but sensible sentence. Under every model, the scrambled sentence is the most surprising: the models have learned word order. Generated text is locally plausible but wanders, because a bigram model remembers only one previous word. Neural language models (module 4) and LLMs keep far more context.

## Common mistakes

- **No smoothing**, so unseen n-grams give zero probability.
- **Comparing perplexity across different vocabularies or tokenisations** (not comparable).
- **Evaluating on training text.**
- **Very high n with little data** (almost everything unseen).
- **Forgetting sentence boundary tokens.**

## Try it

A spelling corrector must choose between "their parcel" and "there parcel" for a user who typed "thier parcel". How could a language model help?

Possible answer: generate candidate corrections for "thier" (words within a small edit distance: "their", "there", "thier"), then score each candidate sentence with the language model and combine it with an error model (how likely each typo is). P(parcel | their) is much higher than P(parcel | there) in real text, so "their parcel" wins. This noisy-channel approach is how classic spelling correction and speech recognition work.

## Summary

- Language models assign probabilities to word sequences; n-gram models condition on the previous n − 1 words.
- Sparsity makes smoothing essential: add-k, interpolation and Kneser–Ney spread probability to unseen n-grams.
- Perplexity measures prediction quality on held-out text; sampling from the model generates text.

## Key terms

- **Language model:** A model of the probability of word sequences.
- **N-gram:** A sequence of n words used as context.
- **Smoothing:** Adjusting counts so unseen events get non-zero probability.
- **Perplexity:** The exponentiated average negative log probability per token.
- **Interpolation:** Mixing estimates from models of different orders.
