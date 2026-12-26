---
title: Large language models and generative AI
module: 5
position: 1
minutes: 45
objectives:
  - Explain tokens, transformers and next-token prediction
  - Describe training and alignment
  - Recognise strengths and limits
skills: [ai-learning-methods, ai-evaluation-responsible-use]
sources:
  - title: "Vaswani et al.: Attention is all you need (2017)"
    url: https://arxiv.org/abs/1706.03762
  - title: "Ouyang et al.: Training language models to follow instructions with human feedback (2022)"
    url: https://arxiv.org/abs/2203.02155
  - title: "Bommasani et al.: On the opportunities and risks of foundation models (2021)"
    url: https://arxiv.org/abs/2108.07258
---

## Why this matters

Large language models (LLMs) such as ChatGPT, Claude and Gemini write, summarise, translate, answer questions and generate code, and generative models produce images, audio and video. They've changed how people work in a few years. To use them well (and to avoid misusing them) you need to know what they actually do: predict the next token, using patterns learned from enormous amounts of text, shaped afterwards to follow instructions. That explains both their remarkable abilities and their characteristic failures, such as confidently stated falsehoods.

## How an LLM works

1. **Tokens**: text is split into tokens (word pieces) and each is mapped to a vector (an **embedding**).
2. **Transformer layers**: **self-attention** lets each token gather information from all previous tokens, weighted by relevance; feed-forward layers transform the result. Dozens of layers, billions of parameters.
3. **Next-token prediction**: the output is a probability distribution over the vocabulary for the next token. Generating text means sampling a token, appending it and repeating.
4. **Pre-training**: self-supervised next-token prediction on trillions of tokens of text and code.
5. **Post-training**: supervised fine-tuning on demonstrations, then **reinforcement learning from human feedback** (RLHF) or related methods to make the model helpful, honest and harmless; many models are also trained to use tools and reason step by step.

## Next-token prediction and attention in miniature

The example builds the two core ideas at toy scale: a word-level model that predicts the next word from counts in a tiny corpus (real LLMs learn far richer patterns with neural networks), generation with different **temperatures**, and one step of scaled dot-product attention:

```python
import numpy as np
from collections import Counter, defaultdict
corpus = ("the robot picks the box . the robot moves the box to the shelf . the human checks the shelf . "
          "the robot charges . the human picks the box . the robot moves to the dock .").split()
nxt = defaultdict(Counter)
for a, b in zip(corpus, corpus[1:]): nxt[a][b] += 1
def dist(word): c = nxt[word]; total = sum(c.values()); return {w: n / total for w, n in c.most_common()}
print("P(next | 'the') =", {w: round(p, 2) for w, p in dist("the").items()})
print("P(next | 'robot') =", {w: round(p, 2) for w, p in dist("robot").items()})
rng = np.random.default_rng(3)
def generate(start, temperature, n=8):
    out = [start]
    for _ in range(n):
        d = dist(out[-1]); words = list(d); logp = np.log(list(d.values()))
        if temperature == 0: w = words[int(np.argmax(logp))]
        else:
            p = np.exp(logp / temperature); p /= p.sum(); w = words[rng.choice(len(words), p=p)]
        out.append(w)
        if w == ".": break
    return " ".join(out)
for t in (0, 0.7, 1.5):
    print(f"temperature {t}: {generate('the', t)}")
tokens = ["the", "robot", "picks", "it"]                  # which earlier token should 'it' attend to?
E = {"the": [0.1, 0.0, 0.2], "robot": [0.9, 0.1, 0.0], "picks": [0.0, 0.8, 0.1], "it": [0.7, 0.2, 0.1]}
X = np.array([E[t] for t in tokens]); d = X.shape[1]
Wq, Wk = np.eye(d) * 2, np.eye(d) * 2                     # toy projections; real models learn these
scores = (X[-1] @ Wq) @ (X @ Wk).T / np.sqrt(d)
weights = np.exp(scores) / np.exp(scores).sum()
print("attention of 'it' over the context:", {t: round(float(w), 2) for t, w in zip(tokens, weights)})
```

```text
P(next | 'the') = {'robot': 0.33, 'box': 0.25, 'shelf': 0.17, 'human': 0.17, 'dock': 0.08}
P(next | 'robot') = {'moves': 0.5, 'picks': 0.25, 'charges': 0.25}
temperature 0: the robot moves the robot moves the robot moves
temperature 0.7: the robot moves to the robot moves the robot
temperature 1.5: the human checks the box .
attention of 'it' over the context: {'the': 0.12, 'robot': 0.42, 'picks': 0.14, 'it': 0.33}
```

The toy model has learned that "the" is usually followed by "robot" or "box", and generation at temperature 0 always takes the most likely word, producing repetitive text; higher temperatures sample less likely words, adding variety (and, in real models, more risk of errors). The attention step shows how the token "it" puts the largest share of its weight (0.42) on "robot", the earlier token most similar to it in this toy embedding space: that's the mechanism transformers use to connect pronouns, facts and instructions across long contexts, learned rather than hand-set.

## Strengths and limits

Strengths: fluent language in many languages, summarisation, drafting, coding help, translation, flexible reasoning on familiar kinds of problems, following instructions, using tools (search, code execution) when connected to them.

Limits:

- **Hallucination**: plausible but false statements, invented citations; the model predicts likely text, not verified truth. Retrieval (RAG), tools and verification reduce it.
- **Knowledge cut-off** and no memory beyond the context unless given tools.
- **Sensitivity to prompts** and inconsistent answers.
- **Bias** from training data; **prompt injection** when processing untrusted text.
- **Cost and latency** at scale; **privacy** of data sent to providers.

## Common mistakes

- **Trusting outputs without verification**, especially facts, figures and citations.
- **Putting secrets or personal data** into prompts without checking the provider's terms.
- **Using an LLM for exact computation** without a tool.
- **No evaluation** of an LLM feature on your own tasks (lesson 5.2).
- **Ignoring prompt injection** in apps that read emails or web pages.

## Try it

A team wants an LLM chatbot to answer employees' questions about HR policy. What design choices reduce wrong answers?

Possible answer: use retrieval-augmented generation over the current, official policy documents, so answers are grounded in quoted passages with links; instruct the model to say when the documents don't answer the question and refer to HR; keep temperature low; evaluate on a set of real questions with known correct answers before launch and monitor afterwards; log and review flagged answers; restrict access to personal data; and make clear in the interface that the chatbot can make mistakes and that the policy documents are authoritative.

## Summary

- LLMs are transformers trained to predict the next token on huge text corpora, then post-trained to follow instructions.
- Attention connects information across the context; sampling temperature trades consistency for variety.
- They're powerful but can hallucinate, carry bias and be manipulated; ground them, verify outputs and evaluate on your own tasks.

## Key terms

- **Token:** A unit of text (often a word piece) processed by a language model.
- **Transformer:** A neural architecture built on self-attention.
- **Self-attention:** Each position weighting information from other positions.
- **Temperature:** A sampling setting controlling randomness.
- **Hallucination:** Fluent but false or unsupported model output.
