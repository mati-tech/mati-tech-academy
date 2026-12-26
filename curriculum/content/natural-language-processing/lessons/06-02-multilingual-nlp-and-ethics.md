---
title: Multilingual NLP and ethics
module: 6
position: 2
minutes: 40
objectives:
  - Handle multilingual text
  - Recognise bias in language models
  - Use NLP responsibly
skills: [nlp-text-processing, nlp-applications]
sources:
  - title: "Bolukbasi et al.: Man is to computer programmer as woman is to homemaker? (2016)"
    url: https://arxiv.org/abs/1607.06520
  - title: "Joshi et al.: The state and fate of linguistic diversity and inclusion in the NLP world (2020)"
    url: https://aclanthology.org/2020.acl-main.560/
  - title: "Bender et al.: On the dangers of stochastic parrots (2021)"
    url: https://dl.acm.org/doi/10.1145/3442188.3445922
---

## Why this matters

Most of the world doesn't speak English, yet most NLP data, benchmarks and tools are English-first. Systems that work well for English can fail quietly for Uzbek, Tajik, Pashto or Kazakh users: worse accuracy, more tokens per message (lesson 1.3), mistranslated names. Language technology also learns social biases from its training text and can amplify them in hiring, moderation or search, and it can be misused for disinformation or surveillance. Building NLP responsibly means measuring these problems, not assuming them away.

## Multilingual NLP in practice

- **Detect the language** first (fastText language ID, CLD3) and route or tag accordingly; handle code-switching (mixed languages in one message) and different scripts (Uzbek in Latin and Cyrillic).
- **Multilingual models** (XLM-R, multilingual BERT, multilingual E5, LaBSE, large LLMs) share one model across languages, with **cross-lingual transfer**: training on one language helps others. Quality is still usually best for high-resource languages.
- **Translation pipelines** (translate to English, process, translate back) are simple but lose nuance and add errors.
- **Evaluate per language**: separate test sets and metrics for each language you serve, with native speakers reviewing errors.
- **Script and normalisation issues**: transliteration, diacritics, different apostrophe characters (Uzbek oʻ and gʻ).

## Measuring bias

The example builds word vectors from a synthetic corpus that, like much real text, mentions some occupations more often with "he" and others with "she", then measures each occupation's association with "he" versus "she" (Bolukbasi et al. measured the same kind of association along a gender direction in real word2vec embeddings):

```python
import numpy as np, random
random.seed(9)
occupations = {"engineer": 0.8, "doctor": 0.65, "nurse": 0.15, "teacher": 0.35, "pilot": 0.85, "secretary": 0.1}   # share of 'he' contexts
sents = []
for _ in range(20000):
    occ, p_he = random.choice(list(occupations.items()))
    pron = "he" if random.random() < p_he else "she"
    sents.append(random.choice(["{p} works as a {o}", "{p} is a {o}", "the {o} said {p} was busy", "{p} became a {o} last year"]).format(p=pron, o=occ).split())
vocab = sorted({w for s in sents for w in s}); idx = {w: i for i, w in enumerate(vocab)}
C = np.zeros((len(vocab), len(vocab)))
for s in sents:
    for i, w in enumerate(s):
        for j in range(len(s)):
            if i != j: C[idx[w], idx[s[j]]] += 1
P = C / C.sum(); ppmi = np.maximum(np.log(np.where(P > 0, P / (P.sum(1, keepdims=True) * P.sum(0, keepdims=True)), 1)), 0)
E = ppmi / np.linalg.norm(ppmi, axis=1, keepdims=True)                     # count-based word vectors (lesson 3.1)
def assoc(w): return float(E[idx[w], idx["he"]] - E[idx[w], idx["she"]])  # leaning towards "he" (+) or "she" (-)
print("association with 'he' minus 'she':")
for occ in sorted(occupations, key=lambda o: -assoc(o)):
    print(f"  {occ:10} {assoc(occ):+.3f}   (share of 'he' in the corpus {occupations[occ]:.0%})")
```

```text
association with 'he' minus 'she':
  pilot      +0.696   (share of 'he' in the corpus 85%)
  engineer   +0.683   (share of 'he' in the corpus 80%)
  doctor     +0.560   (share of 'he' in the corpus 65%)
  teacher    -0.478   (share of 'he' in the corpus 35%)
  nurse      -0.683   (share of 'he' in the corpus 15%)
  secretary  -0.709   (share of 'he' in the corpus 10%)
```

The vectors reproduce the corpus statistics in the same order: occupations mentioned mostly with "he" lean towards "he", others towards "she". Nothing in the method is biased; the data is, and the model faithfully learns it. In a CV-screening or job-recommendation system, such associations could disadvantage people. Mitigations include balanced or counterfactually augmented training data, debiasing methods, removing proxies, and, above all, measuring outcomes by group (lesson 5.3 of MLOps: Deploying Machine Learning covers fairness metrics), since debiasing embeddings alone often hides rather than removes bias.

## Responsible use

- **Purpose and harm**: who could be harmed by errors or misuse? Moderation errors silence some dialects more than others; automated hiring tools can discriminate.
- **Data**: consent and copyright for training text; personal data in logs and prompts; data residency.
- **Transparency**: tell users when they're dealing with automated systems and how to reach a human.
- **Misuse**: generation can produce spam, phishing and disinformation at scale; add safeguards, rate limits and monitoring.
- **Environmental and economic costs** of training and running large models.
- **Under-served languages**: involve native speakers and local communities; contribute data and evaluations where you can.

## Common mistakes

- **Evaluating only on English** or on aggregate metrics across languages.
- **Assuming translation solves multilingual support.**
- **Treating bias as a data-science-only problem**, without affected users and domain experts.
- **Debiasing representations** without measuring outcomes.
- **Ignoring script variants** and normalisation.

## Try it

A content moderation model flags 3% of English posts but 9% of posts written in a regional dialect, with similar real rates of abusive content. What would you investigate and change?

Possible answer: measure precision and recall per language and dialect on a labelled sample reviewed by native speakers; likely the training data had few dialect examples and the model treats unfamiliar words or spellings as suspicious (false positives). Collect and label dialect data, add it to training and evaluation, set per-language thresholds if needed, route borderline dialect posts to human moderators who speak it, and monitor flag rates and appeals by language over time.

## Summary

- Multilingual NLP needs language detection, multilingual models, per-language evaluation and care with scripts and normalisation.
- Models learn and can amplify social biases present in text; measuring associations and outcomes by group reveals them.
- Responsible NLP considers harm, data rights, transparency, misuse, costs and under-served languages from the start.

## Key terms

- **Cross-lingual transfer:** Training in one language improving performance in others.
- **Code-switching:** Mixing languages within one text.
- **Low-resource language:** A language with little digital training data.
- **Bias direction:** A vector in embedding space associated with an attribute such as gender.
- **Counterfactual augmentation:** Adding examples with swapped attributes to balance data.
