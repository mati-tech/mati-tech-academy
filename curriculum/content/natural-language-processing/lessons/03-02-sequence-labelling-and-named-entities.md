---
title: Sequence labelling and named entities
module: 3
position: 2
minutes: 40
objectives:
  - Tag tokens with BIO labels
  - Build a simple entity recogniser
  - Evaluate at entity level
skills: [nlp-models]
sources:
  - title: "Tjong Kim Sang and De Meulder: CoNLL-2003 shared task on named entity recognition"
    url: https://aclanthology.org/W03-0419/
  - title: "spaCy: Named entity recognition"
    url: https://spacy.io/usage/linguistic-features#named-entities
  - title: "seqeval: sequence labelling evaluation"
    url: https://github.com/chakki-works/seqeval
---

## Why this matters

Much useful information sits in specific spans of text: names of people and companies in news, drugs and doses in medical notes, amounts and dates in invoices, product codes in support tickets. **Sequence labelling** assigns a label to every token so these spans can be extracted. **Named entity recognition** (NER) is the best-known example, used in search, compliance (finding personal data to redact), knowledge graphs and analytics.

## BIO tagging

Each token gets a tag: **B-TYPE** (beginning of an entity), **I-TYPE** (inside), or **O** (outside):

```text
Ana      B-PER
Petrova  I-PER
joined   O
Yandex   B-ORG
in       O
Kazan    B-LOC
```

Models predict tags token by token, using the word and its context. Classic approaches: hidden Markov models, conditional random fields (CRFs) with features (capitalisation, word shape, suffixes, neighbouring words); modern ones: BiLSTM-CRFs and fine-tuned transformers (lesson 4.3). Pretrained NER is available in spaCy, Stanza and Hugging Face for many languages.

## A feature-based tagger

The example generates sentences with people, organisations and places, trains a logistic regression tagger on token features, and tests it on sentences containing **names never seen in training**, scored at entity level:

```python
import random
from sklearn.feature_extraction import DictVectorizer
from sklearn.linear_model import LogisticRegression
random.seed(5)
PER_TR = ["Ana Petrova", "Ivan Sokolov", "Leila Karimova", "Omar Aziz", "Maria Lopez"]; PER_TE = ["Timur Rakhimov", "Elena Volkova"]
ORG_TR = ["Yandex", "Sberbank", "Ozon", "Kaspi Bank"]; ORG_TE = ["Wildberries", "Tinkoff Bank"]
LOC_TR = ["Kazan", "Moscow", "Almaty", "Samara"]; LOC_TE = ["Tashkent", "Novosibirsk"]
TEMPL = ["{PER} joined {ORG} in {LOC} .", "{ORG} opened an office in {LOC} .", "yesterday {PER} met the head of {ORG} .",
         "{PER} moved from {LOC} to work at {ORG} .", "the report by {PER} was published in {LOC} ."]
def make(per, org, loc, n):
    data = []
    for _ in range(n):
        toks, tags = [], []
        for part in random.choice(TEMPL).split():
            if part.startswith("{"):
                typ = part[1:-1]; words = random.choice({"PER": per, "ORG": org, "LOC": loc}[typ]).split()
                toks += words; tags += [f"B-{typ}"] + [f"I-{typ}"] * (len(words) - 1)
            else: toks.append(part); tags.append("O")
        data.append((toks, tags))
    return data
def feats(toks, i):
    w = toks[i]
    return {"lower=" + w.lower(): 1, "is_title": w.istitle(), "suffix3=" + w[-3:]: 1, "prev=" + (toks[i - 1].lower() if i else "<s>"): 1,
            "next=" + (toks[i + 1].lower() if i + 1 < len(toks) else "</s>"): 1, "prev_title": i > 0 and toks[i - 1].istitle()}
train, test = make(PER_TR, ORG_TR, LOC_TR, 800), make(PER_TE, ORG_TE, LOC_TE, 200)
vec = DictVectorizer(); X = vec.fit_transform([feats(t, i) for t, _ in train for i in range(len(t))])
clf = LogisticRegression(max_iter=2000).fit(X, [tag for _, tags in train for tag in tags])
def spans(tags):
    out, cur = set(), None
    for i, t in enumerate(tags + ["O"]):
        if cur and not t.startswith("I-"): out.add(cur); cur = None
        if t.startswith("B-"): cur = (i, i, t[2:])
        elif t.startswith("I-") and cur: cur = (cur[0], i, cur[2])
    return out
tp = fp = fn = 0
for toks, gold in test:
    pred = list(clf.predict(vec.transform([feats(toks, i) for i in range(len(toks))])))
    g, p = spans(gold), spans(pred); tp += len(g & p); fp += len(p - g); fn += len(g - p)
prec, rec = tp / (tp + fp), tp / (tp + fn)
print(f"entity-level on unseen names: precision {prec:.2f}, recall {rec:.2f}, F1 {2 * prec * rec / (prec + rec):.2f}")
s = "Elena Volkova moved from Tashkent to work at Tinkoff Bank .".split()
print(" ".join(f"{w}/{t}" for w, t in zip(s, clf.predict(vec.transform([feats(s, i) for i in range(len(s))])))))
```

```text
entity-level on unseen names: precision 1.00, recall 1.00, F1 1.00
Elena/B-PER Volkova/I-PER moved/O from/O Tashkent/B-LOC to/O work/O at/O Tinkoff/B-ORG Bank/I-ORG ./O
```

The tagger never saw "Elena Volkova", "Tashkent" or "Tinkoff Bank" in training, yet tags them all correctly from features such as capitalisation, the surrounding words ("moved from", "work at") and whether the previous word was capitalised. Entity-level scoring counts a span as correct only if both its boundaries and its type match, which is stricter, and more meaningful, than per-token accuracy (where the many easy "O" tokens inflate the score). A perfect score here reflects the very regular synthetic sentences; real text is much harder: lowercase names, ambiguous words ("Apple" the company or the fruit), nested entities and new entity types.

## Common mistakes

- **Reporting token accuracy** dominated by "O" tags.
- **Testing on the same names** seen in training.
- **Inconsistent annotation guidelines** (is "Bank of Russia" ORG or LOC?).
- **Relying on capitalisation** that social media text lacks.
- **Ignoring personal data rules** when NER is used to find personal information.

## Try it

You must find medicine names and doses in clinical notes. Outline the steps.

Possible answer: define entity types and annotation guidelines with clinicians (DRUG, DOSE, FREQUENCY, ROUTE; examples of edge cases); annotate a representative sample with two annotators and measure agreement (lesson 5.3); start with a domain model (a clinical NER model or a transformer fine-tuned on biomedical text) and add dictionary features from a drug database; evaluate with entity-level precision and recall per type; handle privacy (de-identified notes, secure environment) and review errors with clinicians.

## Summary

- Sequence labelling assigns a tag to every token; BIO tags mark entity spans.
- Feature-based models use word shape, affixes and context; modern models fine-tune transformers.
- Evaluate at entity level on unseen entities, with clear annotation guidelines.

## Key terms

- **Sequence labelling:** Assigning a label to each token in a sequence.
- **Named entity recognition (NER):** Finding names of people, organisations, places and similar.
- **BIO tagging:** Begin, inside and outside labels for spans.
- **Conditional random field (CRF):** A model for structured sequence prediction.
- **Entity-level F1:** Precision and recall over whole spans.
