---
title: Evaluating NLP systems
module: 5
position: 3
minutes: 40
objectives:
  - Choose metrics for NLP tasks
  - Compute BLEU, ROUGE and agreement
  - Combine automatic and human evaluation
skills: [nlp-applications]
sources:
  - title: "Papineni et al.: BLEU, a method for automatic evaluation of machine translation (2002)"
    url: https://aclanthology.org/P02-1040/
  - title: "Lin: ROUGE, a package for automatic evaluation of summaries (2004)"
    url: https://aclanthology.org/W04-1013/
  - title: "Zheng et al.: Judging LLM-as-a-judge with MT-Bench and Chatbot Arena (2023)"
    url: https://arxiv.org/abs/2306.05685
---

## Why this matters

Without evaluation, NLP work is guesswork: you can't tell whether a new prompt, model or retrieval setting is better, or whether a system is good enough to launch. Evaluation is also harder for language than for many ML tasks, because there are many correct ways to say something. Good practice combines **task metrics**, **automatic text-overlap or model-based metrics** where appropriate, and **human judgement**, all measured on a fixed, representative test set.

## Metrics by task

| Task | Metrics |
|---|---|
| Classification | Precision, recall, F1 per class; macro averages; calibration (lesson 2.2) |
| Sequence labelling | Entity-level precision, recall, F1 (lesson 3.2) |
| Search / retrieval | Precision@k, recall@k, MRR, nDCG (lesson 3.3) |
| Translation | BLEU, chrF, COMET (learned metric) plus human ratings |
| Summarisation | ROUGE, plus human or model judgement of faithfulness and coverage |
| Open-ended generation, assistants | Human preference, rubric-based ratings, LLM-as-judge, task success rates |
| RAG | Retrieval hit rate, answer faithfulness to sources, correctness, citation accuracy |

## Overlap metrics and their blind spots

**BLEU** compares n-gram overlap between a system output and reference translations, with a brevity penalty. **ROUGE-L** measures the longest common subsequence, often for summaries. Both are cheap and useful for tracking progress on a fixed set, but they reward wording, not meaning. **Agreement** metrics such as **Cohen's kappa** measure how consistently humans label data, correcting for chance agreement; low agreement means the task or guidelines need work before models are judged.

```python
import math
from collections import Counter
def ngrams(t, n): return Counter(tuple(t[i:i + n]) for i in range(len(t) - n + 1))
def bleu(cand, ref, max_n=4):
    c, r = cand.lower().split(), ref.lower().split()
    logs = []
    for n in range(1, max_n + 1):
        cn, rn = ngrams(c, n), ngrams(r, n)
        match = sum(min(v, rn[g]) for g, v in cn.items())
        logs.append(math.log((match + 1) / (max(sum(cn.values()), 0) + 1)))          # add-one smoothing
    bp = 1 if len(c) > len(r) else math.exp(1 - len(r) / max(len(c), 1))
    return bp * math.exp(sum(logs) / max_n)
def rouge_l(cand, ref):
    a, b = cand.lower().split(), ref.lower().split()
    dp = [[0] * (len(b) + 1) for _ in range(len(a) + 1)]
    for i in range(len(a)):
        for j in range(len(b)): dp[i + 1][j + 1] = dp[i][j] + 1 if a[i] == b[j] else max(dp[i][j + 1], dp[i + 1][j])
    lcs = dp[-1][-1]; p, r = lcs / len(a), lcs / len(b)
    return 0 if lcs == 0 else 2 * p * r / (p + r)
ref = "the refund will be paid to your card within five days"
cands = {"near copy": "the refund will be paid to your card within five days",
         "good paraphrase": "you will get your money back on the card in under a week",
         "wrong but similar words": "the refund will not be paid to your card within five days"}
for name, c in cands.items(): print(f"{name:24} BLEU {bleu(c, ref):.2f}  ROUGE-L {rouge_l(c, ref):.2f}")

a = ["billing", "billing", "delivery", "technical", "account", "delivery", "billing", "technical", "delivery", "account"]
b = ["billing", "delivery", "delivery", "technical", "account", "delivery", "billing", "account", "delivery", "account"]
po = sum(x == y for x, y in zip(a, b)) / len(a)
pe = sum((a.count(k) / len(a)) * (b.count(k) / len(b)) for k in set(a) | set(b))
print(f"annotators agree on {po:.0%} of tickets; Cohen's kappa {(po - pe) / (1 - pe):.2f}")
```

```text
near copy                BLEU 1.00  ROUGE-L 1.00
good paraphrase          BLEU 0.12  ROUGE-L 0.25
wrong but similar words  BLEU 0.76  ROUGE-L 0.96
annotators agree on 80% of tickets; Cohen's kappa 0.73
```

The correct paraphrase scores far lower than a sentence with the opposite meaning, because the wrong answer shares almost all its words with the reference: overlap metrics can't see that "not" reverses the meaning. Use them to compare systems on the same set, never as proof that individual outputs are correct, and check meaning with human or model-based judgement. The two annotators agree on 80% of tickets, and kappa (about 0.73) corrects that for chance agreement; values above roughly 0.8 are usually considered strong.

## Human and model-based evaluation

- **Human evaluation**: rubrics (correctness, faithfulness, helpfulness, tone, safety), blind comparisons between systems, enough raters and examples, and agreement checks.
- **LLM-as-judge**: a strong model rates outputs or picks the better of two with a rubric; cheap and scalable, but can be biased (towards longer answers, its own style, the first option), so validate it against human judgements on a sample and randomise order.
- **Online metrics**: task completion, escalation to humans, user ratings, A/B tests.
- Keep a **regression suite** of tricky cases (negation, rare categories, other languages, prompt injection attempts) and run it on every change.

## Common mistakes

- **Treating BLEU or ROUGE as quality** for individual outputs.
- **Test sets that don't match real usage.**
- **Unvalidated LLM judges.**
- **Ignoring annotator disagreement.**
- **Changing the test set** between comparisons.

## Try it

You're comparing two summarisation prompts for customer calls. Design an evaluation that a manager would trust.

Possible answer: sample 100 real calls (anonymised) covering typical and difficult cases; generate summaries with both prompts; have two trained reviewers rate each summary blind (order randomised) with a rubric: faithful (no invented facts), covers the issue and the agreed next step, concise; measure inter-rater agreement; compute ROUGE against a few reference summaries only as a secondary signal; optionally validate an LLM judge against the human ratings and use it to scale to more calls; report win rates with confidence intervals and examples of failures.

## Summary

- Choose metrics that fit the task: classification and labelling metrics, retrieval metrics, overlap metrics for translation and summaries, human or model judgement for open-ended output.
- BLEU and ROUGE measure word overlap and can rank a wrong answer above a correct paraphrase; kappa measures annotator agreement.
- Combine automatic metrics, validated LLM judges and human evaluation on fixed, representative test sets with regression suites.

## Key terms

- **BLEU:** An n-gram precision metric with a brevity penalty, used for translation.
- **ROUGE-L:** A metric based on the longest common subsequence, used for summaries.
- **Cohen's kappa:** Agreement between two annotators corrected for chance.
- **LLM-as-judge:** Using a language model to evaluate outputs.
- **Regression suite:** A fixed set of test cases run on every change.
