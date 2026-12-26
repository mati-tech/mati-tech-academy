---
title: What artificial intelligence is
module: 1
position: 1
minutes: 25
preview: true
objectives:
  - Define AI and its main approaches
  - Trace the history of AI
  - Distinguish narrow AI from general claims
skills: [ai-search-reasoning, ai-learning-methods]
sources:
  - title: "Russell and Norvig: Artificial Intelligence, A Modern Approach (4th edition)"
    url: https://aima.cs.berkeley.edu/
  - title: "McCarthy et al.: A proposal for the Dartmouth summer research project on artificial intelligence (1955)"
    url: https://jmc.stanford.edu/articles/dartmouth/dartmouth.pdf
  - title: "Turing: Computing machinery and intelligence (Mind, 1950)"
    url: https://doi.org/10.1093/mind/LIX.236.433
---

## Why this matters

"AI" is used for everything from route planners and spam filters to chatbots and self-driving cars, and it's surrounded by both hype and fear. To build, buy or judge AI systems you need a clear picture: what AI actually is, which approaches exist, what each is good at, and where today's systems stop. This course gives you that foundation, with working code for every major idea.

## Definitions

Russell and Norvig define AI as the study of **agents** that perceive their environment and act to achieve goals as well as possible: **rational agents**. Other definitions focus on thinking or acting like humans (the **Turing test**, proposed by Alan Turing in 1950 as the "imitation game"). In practice, AI is a toolbox of techniques for problems that seem to need intelligence: perception, reasoning, planning, learning, language and decision-making.

## The main approaches

- **Search and planning**: explore possible actions to reach goals (route planning, puzzles, games, scheduling).
- **Knowledge and reasoning (symbolic AI)**: represent facts and rules, then infer conclusions (expert systems, knowledge graphs, theorem provers).
- **Probabilistic reasoning**: reason under uncertainty with probability (diagnosis, tracking, spam filters).
- **Machine learning**: learn patterns from data rather than hand-writing rules (classification, prediction, recommendation).
- **Deep learning**: neural networks with many layers, learning representations from raw data (images, speech, language).
- **Reinforcement learning**: learn behaviour from rewards by trial and error (games, robotics, control).

Modern systems combine them: a robot vacuum uses probabilistic mapping, search for paths and learned object detection; a chatbot uses a learned language model plus search tools and rules.

## Rules versus learning

The example solves the same small task (flagging suspicious messages) two ways: hand-written rules, and a naive Bayes classifier learned from labelled examples. Both are AI techniques with different strengths:

```python
from sklearn.feature_extraction.text import CountVectorizer
from sklearn.naive_bayes import MultinomialNB
train = [("win a free prize now", 1), ("claim your free reward today", 1), ("urgent verify your account password", 1),
         ("cheap loans approved instantly", 1), ("you have been selected for a cash bonus", 1),
         ("lunch at noon tomorrow?", 0), ("here are the meeting notes", 0), ("can you review my pull request", 0),
         ("the invoice for march is attached", 0), ("happy birthday, see you saturday", 0)]
test = [("free cash bonus waiting, claim now", 1), ("please verify the figures in the report", 0),
        ("your account has been selected for a reward", 1), ("notes from today's lunch meeting", 0),
        ("exclusive offer: instant approval", 1)]
def rules(msg):
    return int(any(w in msg for w in ("free", "prize", "verify your account", "cash")))
vec = CountVectorizer(); X = vec.fit_transform([m for m, _ in train])
model = MultinomialNB().fit(X, [y for _, y in train])
for msg, truth in test:
    p = model.predict_proba(vec.transform([msg]))[0, 1]
    print(f"{msg:45} truth {truth}  rules {rules(msg)}  learned {int(p > 0.5)} (p={p:.2f})")
print("rules correct:", sum(rules(m) == y for m, y in test), "/ 5;  learned correct:", sum(int(model.predict(vec.transform([m]))[0]) == y for m, y in test), "/ 5")
```

```text
free cash bonus waiting, claim now            truth 1  rules 1  learned 1 (p=0.98)
please verify the figures in the report       truth 0  rules 0  learned 0 (p=0.19)
your account has been selected for a reward   truth 1  rules 0  learned 1 (p=0.98)
notes from today's lunch meeting              truth 0  rules 0  learned 0 (p=0.21)
exclusive offer: instant approval             truth 1  rules 0  learned 0 (p=0.50)
rules correct: 3 / 5;  learned correct: 4 / 5
```

The rules are transparent and need no data, but miss anything their author didn't anticipate. The learned model generalises from word statistics (it recognises "selected" and "reward" as suspicious because they appeared in spam examples), but it's only as good as its training data, and with ten examples it's fragile: neither approach gets everything right here, and a word like "instant" that appeared only in a different form ("instantly") can be missed. Real spam filters use millions of examples plus rules and reputation signals.

## A short history

- **1950**: Turing's "Computing machinery and intelligence".
- **1956**: the Dartmouth workshop names the field "artificial intelligence".
- **1960s–1980s**: search, logic, expert systems; two "AI winters" when promises outran results and funding fell.
- **1990s–2000s**: probabilistic methods and machine learning; Deep Blue beats Kasparov at chess (1997).
- **2012 onwards**: deep learning breakthroughs in vision (ImageNet) and speech; AlphaGo beats Lee Sedol at Go (2016).
- **2017 onwards**: the transformer architecture; large language models and generative AI from about 2020, ChatGPT's public release in November 2022.

## Narrow and general

Today's AI systems are powerful but **narrow** in important ways: they excel at the tasks and data distributions they were built or trained for, and can fail in surprising ways outside them. Claims about "artificial general intelligence" are debated among researchers. A practical stance: judge each system by careful evaluation on the task you care about (lesson 5.2), not by its marketing.

## Common mistakes

- **Treating "AI" as one technology** rather than a family of techniques.
- **Assuming learning is always better than rules** (or the reverse).
- **Judging systems by demos** instead of evaluation.
- **Anthropomorphising** systems that pattern-match.
- **Ignoring data quality** behind learned systems.

## Try it

A city wants "AI" to reduce traffic jams. List three different AI techniques that could help, and what each would do.

Possible answer: machine learning to predict traffic volumes from historical data, weather and events; search and optimisation (or reinforcement learning) to choose traffic-light timings that minimise waiting across junctions; computer vision (deep learning) on camera feeds to count vehicles and detect incidents; plus route-planning search in navigation apps to spread traffic. Each needs evaluation against current performance before deployment.

## Summary

- AI studies agents that act rationally; in practice it's a toolbox of search, reasoning, probability, learning and more.
- Rules are transparent but brittle; learned models generalise from data but depend on it; real systems combine techniques.
- AI's history alternates breakthroughs and over-promises; judge systems by evaluation, not hype.

## Key terms

- **Rational agent:** An agent acting to achieve the best expected outcome.
- **Symbolic AI:** AI based on explicit symbols, rules and logic.
- **Machine learning:** Algorithms that improve with data.
- **Turing test:** A test of whether a machine's conversation is indistinguishable from a human's.
- **AI winter:** A period of reduced funding and interest after unmet expectations.
