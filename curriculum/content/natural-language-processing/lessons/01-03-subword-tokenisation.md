---
title: Subword tokenisation
module: 1
position: 3
minutes: 40
objectives:
  - Explain why subwords are used
  - Build a byte-pair encoding tokeniser
  - Understand token counts and costs
skills: [nlp-text-processing]
sources:
  - title: "Sennrich, Haddow and Birch: Neural machine translation of rare words with subword units (2016)"
    url: https://arxiv.org/abs/1508.07909
  - title: "Hugging Face LLM course: Byte-pair encoding tokenization"
    url: https://huggingface.co/learn/llm-course/chapter6/5
  - title: "Kudo and Richardson: SentencePiece (2018)"
    url: https://arxiv.org/abs/1808.06226
---

## Why this matters

Word-level vocabularies have a problem: there are always new words (names, typos, "unfollowable", product codes), and any word not in the vocabulary becomes an unknown token the model can't understand. Character-level models avoid that but make sequences very long. **Subword tokenisation** splits text into frequent pieces: common words stay whole, rare words break into reusable parts (for example "unfollow" + "able"). Every modern language model uses it (BPE in GPT models, WordPiece in BERT, SentencePiece/Unigram in T5 and many multilingual models), and token counts determine context limits and API costs.

## Byte-pair encoding (BPE)

1. Start with each word as a sequence of characters (plus an end-of-word marker).
2. Count all adjacent symbol pairs across the corpus.
3. Merge the most frequent pair into a new symbol; record the merge.
4. Repeat until the vocabulary reaches the desired size.

To tokenise new text, apply the learned merges in order. Byte-level BPE (GPT-2 onwards) starts from bytes instead of characters, so any text, including emojis and any script, can be encoded without unknown tokens.

## BPE from scratch

```python
from collections import Counter
corpus = ("low lower lowest newer newest wider widest slow slower slowest "
          "follow followed following unfollow unfollowed").split() * 3
words = Counter(tuple(w) + ("</w>",) for w in corpus)
def pair_counts(words):
    c = Counter()
    for w, n in words.items():
        for a, b in zip(w, w[1:]): c[a, b] += n
    return c
def merge(words, pair):
    out = {}
    for w, n in words.items():
        new, i = [], 0
        while i < len(w):
            if i < len(w) - 1 and (w[i], w[i + 1]) == pair: new.append(w[i] + w[i + 1]); i += 2
            else: new.append(w[i]); i += 1
        out[tuple(new)] = n
    return out
merges = []
for step in range(30):
    pc = pair_counts(words)
    best = max(pc, key=lambda p: (pc[p], p))
    words = merge(words, best); merges.append(best)
print("first merges:", [a + b for a, b in merges[:10]])
def tokenise(word):
    w = list(word) + ["</w>"]
    for pair in merges:
        i = 0
        while i < len(w) - 1:
            if (w[i], w[i + 1]) == pair: w[i:i + 2] = [w[i] + w[i + 1]]
            else: i += 1
    return w
for w in ["lowest", "followers", "unfollowing", "widely", "xyz"]:
    print(f"{w:12} -> {tokenise(w)}")
```

```text
first merges: ['ow', 'low', 'lowe', 'ol', 'fol', 't</w>', 'st</w>', 'r</w>', 'low</w>', 'wi']
lowest       -> ['lowe', 'st</w>']
followers    -> ['fol', 'lowe', 'r', 's', '</w>']
unfollowing  -> ['unfol', 'low', 'i', 'ng', '</w>']
widely       -> ['wide', 'l', 'y', '</w>']
xyz          -> ['x', 'y', 'z', '</w>']
```

After only 30 merges, frequent pieces such as "low", "lowe", "fol", "wide" and the ending `st</w>` became single tokens (the merges follow raw frequency in this tiny corpus, not linguistic intuition, so "follow" is split as "fol" + "low"). New words like "followers" and "unfollowing", never seen in training, are still represented by known pieces, and even nonsense ("xyz") falls back to characters instead of an unknown token. Real tokenisers learn tens of thousands of merges (GPT-2: about 50,000; recent models 100,000–200,000) from huge corpora.

## Tokens, languages and cost

Because merges are learned mostly from the training corpus, languages well represented in it get efficient tokens, while others are split into many more pieces for the same meaning. A sentence in English may need fewer tokens than its translation in Amharic or Burmese, which means higher API costs, shorter effective context and sometimes worse quality for those languages. When building multilingual systems, measure tokens per word for each language.

## Common mistakes

- **Assuming one token equals one word.**
- **Using a model's tokenizer inconsistently** (a different version or settings than in training).
- **Ignoring token counts** when estimating context limits and costs.
- **Training a tokenizer on too little or unrepresentative data.**
- **Forgetting** that whitespace and capitalisation change tokenisation in many tokenizers.

## Try it

A chatbot has a context limit of 8,000 tokens. Users write in English and Uzbek. How would you check whether the limit is equally useful for both?

Possible answer: take parallel samples (the same messages in both languages), tokenise them with the model's actual tokenizer, and compare tokens per word or per character. If Uzbek needs, say, twice as many tokens, Uzbek users effectively get half the context and pay twice as much per message; mitigate with summarising older turns, choosing a model whose tokenizer covers Uzbek better, or budgeting context per language.

## Summary

- Subword tokenisation balances vocabulary size and sequence length, and avoids unknown words.
- BPE repeatedly merges the most frequent adjacent pairs; applying merges in order tokenises new text.
- Token counts drive context limits and costs and vary strongly between languages.

## Key terms

- **Subword:** A piece of a word used as a token.
- **Byte-pair encoding (BPE):** A tokeniser built by merging frequent symbol pairs.
- **WordPiece / SentencePiece:** Related subword algorithms used by BERT and many multilingual models.
- **Vocabulary:** The set of tokens a model knows.
- **Out-of-vocabulary (OOV):** A word not in the vocabulary.
