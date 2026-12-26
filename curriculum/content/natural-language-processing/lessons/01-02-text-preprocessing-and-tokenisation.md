---
title: Text preprocessing and tokenisation
module: 1
position: 2
minutes: 35
objectives:
  - Normalise and clean text
  - Tokenise words and sentences
  - Handle different scripts and languages
skills: [nlp-text-processing]
sources:
  - title: "Unicode Standard Annex #15: Unicode normalization forms"
    url: https://unicode.org/reports/tr15/
  - title: "Python documentation: unicodedata"
    url: https://docs.python.org/3/library/unicodedata.html
  - title: "Jurafsky and Martin: SLP3, chapter 2 (regular expressions, tokenisation)"
    url: https://web.stanford.edu/~jurafsky/slp3/2.pdf
---

## Why this matters

Raw text is messy: invisible characters, different encodings of the same letter, HTML leftovers, emojis, URLs, mixed scripts. Every NLP system starts by turning it into a clean sequence of **tokens**. Small choices here (lowercasing, how to split "don't" or "e-mail", what to do with accents) change what a model can learn and often explain mysterious bugs, such as two identical-looking words not matching.

## Normalisation

- **Unicode normalisation** (NFC/NFKC): "é" can be one code point or "e" plus a combining accent; NFKC also maps compatibility forms such as full-width letters and ligatures (ﬁ → fi).
- **Case folding**: `str.casefold()` handles cases like German "ß" better than `lower()`.
- **Cleaning**: strip HTML tags, replace URLs, emails and numbers with placeholders if they're not useful, collapse whitespace.
- **Optional**: remove accents (careful: it changes meaning in many languages), expand contractions, correct spelling.

## Tokenisation

Word tokenisers split on spaces and punctuation, with rules for contractions, hyphens, abbreviations ("Dr."), numbers ("3.5", "1,000") and URLs. Sentence splitting must not break at "e.g." or "Mr.". Languages without spaces (Chinese, Japanese, Thai) need dictionary or statistical segmenters; agglutinative languages (Turkish, Finnish) produce very long words better handled by subwords (lesson 1.3). Libraries: spaCy, NLTK, Stanza, and the tokenisers bundled with pretrained models.

## A small normaliser and tokeniser

The example cleans and tokenises text in several languages and shows a classic normalisation bug:

```python
import re, unicodedata
a, b = "caf\u00e9", "cafe\u0301"                                # 'é' as one character vs 'e' + combining accent
print(f"look identical: {a} {b}; equal? {a == b}; after NFC equal? {unicodedata.normalize('NFC', a) == unicodedata.normalize('NFC', b)}")
def normalise(text):
    text = unicodedata.normalize("NFKC", text)
    text = re.sub(r"<[^>]+>", " ", text)                           # strip HTML tags
    text = re.sub(r"https?://\S+", " <URL> ", text)
    text = re.sub(r"[\w.+-]+@[\w-]+\.[\w.]+", " <EMAIL> ", text)
    return re.sub(r"\s+", " ", text).strip()
TOKEN = re.compile(r"<URL>|<EMAIL>|\d+(?:[.,]\d+)*|\w+(?:['’\-]\w+)*|[^\w\s]", re.UNICODE)
def tokenise(text): return [t if t.startswith("<") else t.casefold() for t in TOKEN.findall(normalise(text))]
samples = ["<p>Order #1,234 shipped!</p> Track it: https://shop.example/t/88 or mail help@shop.example",
           "Don't use the e-mail form ﬁrst; it's broken since 3.5 days.",
           "Straße und STRASSE: gleich?", "Доставка опоздала на 2 дня 😞", "配送が遅れました"]
for s in samples: print(tokenise(s))
ABBREV = {"dr.", "mr.", "mrs.", "e.g.", "i.e.", "etc."}
def sentences(text):
    out = []
    for piece in re.split(r"(?<=[.!?])\s+", text):
        if out and out[-1].split()[-1].lower() in ABBREV: out[-1] += " " + piece   # don't split after an abbreviation
        else: out.append(piece)
    return out
print(sentences("Dr. Kim arrived at 9. She checked the logs, e.g. auth.log. Then she left!"))
```

```text
look identical: café café; equal? False; after NFC equal? True
['order', '#', '1,234', 'shipped', '!', 'track', 'it', ':', '<URL>', 'or', 'mail', '<EMAIL>']
["don't", 'use', 'the', 'e-mail', 'form', 'first', ';', "it's", 'broken', 'since', '3.5', 'days', '.']
['strasse', 'und', 'strasse', ':', 'gleich', '?']
['доставка', 'опоздала', 'на', '2', 'дня', '😞']
['配送が遅れました']
['Dr. Kim arrived at 9.', 'She checked the logs, e.g. auth.log.', 'Then she left!']
```

NFKC turned the "ﬁ" ligature into "fi", `casefold` matched "Straße" with "STRASSE", URLs and emails became placeholders, and the Russian text tokenised fine thanks to Unicode-aware `\w`. The Japanese sentence came out as one token because there are no spaces: a real segmenter (such as MeCab or SudachiPy) or a subword tokeniser is needed. The sentence splitter kept "Dr. Kim" and "e.g. auth.log" together; hand-written rules get fragile quickly, which is why trained sentence splitters exist.

## Common mistakes

- **No Unicode normalisation**, so identical-looking strings don't match.
- **Lowercasing everything** when case matters (names, "US" vs "us").
- **Removing accents or stop words by default**, losing meaning (negations like "not").
- **English-only regexes** (`[a-z]`) that drop other scripts.
- **Different preprocessing** in training and serving.

## Try it

A sentiment model treats "Not good" and "not good!!!" differently and fails on "NOT GOOD". Which preprocessing steps would you add, and which would you avoid?

Possible answer: add case folding and normalise repeated punctuation (or keep one "!" token, since it may carry intensity); keep "not" (don't remove stop words, since negation flips sentiment); possibly add bigrams so "not good" is a feature (lesson 2.1). Avoid stripping all punctuation and accents blindly. Apply the same function in training and serving.

## Summary

- Normalise Unicode (NFC/NFKC), case-fold, and clean HTML, URLs and whitespace deliberately.
- Tokenise with rules suited to the language and domain; languages without spaces need segmenters or subwords.
- Preprocessing choices change meaning and must be identical in training and serving.

## Key terms

- **Unicode normalisation:** Converting text to a canonical form.
- **Case folding:** Aggressive lowercasing for caseless matching.
- **Tokenisation:** Splitting text into tokens.
- **Sentence segmentation:** Splitting text into sentences.
- **Placeholder token:** A symbol replacing a class of strings such as URLs.
