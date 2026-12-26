---
title: Text classification
module: 2
position: 2
minutes: 40
objectives:
  - Train text classifiers
  - Evaluate them properly
  - Interpret what they learn
skills: [nlp-models]
sources:
  - title: "scikit-learn: Working with text data tutorial"
    url: https://scikit-learn.org/stable/tutorial/text_analytics/working_with_text_data.html
  - title: "Jurafsky and Martin: SLP3, chapter 4 (Naive Bayes and sentiment)"
    url: https://web.stanford.edu/~jurafsky/slp3/4.pdf
  - title: "Google: Machine learning guide to text classification"
    url: https://developers.google.com/machine-learning/guides/text-classification
---

## Why this matters

Text classification is the workhorse of applied NLP: spam detection, sentiment, topic tagging, routing emails and tickets, content moderation, intent detection in chatbots. A well-built TF-IDF classifier trains in seconds, runs on any server, and is often within a few points of much larger models. Doing it properly (clean splits, the right metrics, error analysis) matters more than the algorithm.

## Models

- **Naive Bayes**: counts how often words appear per class; fast and strong with little data.
- **Logistic regression / linear SVM** on TF-IDF: usually the best classic baseline.
- **Gradient boosting** on engineered features: sometimes, for mixed text and metadata.
- **Fine-tuned transformers** (lesson 4.3) or **LLM prompting** (lesson 5.1): best on hard, context-heavy tasks, at higher cost.

## Training and evaluating a ticket router

The example generates a synthetic set of support tickets in four categories (built from templates with typos and varied phrasing), trains two classifiers, and evaluates them with per-class metrics:

```python
import random, numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.naive_bayes import ComplementNB
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.model_selection import train_test_split, GroupShuffleSplit
from sklearn.metrics import classification_report, confusion_matrix
random.seed(3)
T = {"billing": ["I was charged {x} for my {o}", "refund the {x} payment please", "invoice shows the wrong amount", "why was my card billed {x}", "cancel the subscription charge"],
     "delivery": ["my {o} has not arrived", "tracking stuck for {d} days", "courier left the {o} at the wrong address", "delivery is late again", "where is my {o}"],
     "technical": ["the app crashes when I open {s}", "error {e} on checkout page", "page will not load on my phone", "{s} button does nothing", "login screen freezes"],
     "account": ["reset my password", "change the email on my account", "delete my account and data", "two factor code never arrives", "I cannot sign in to my profile"]}
F = {"x": ["twice", "two times", "extra", "double"], "o": ["order", "parcel", "bag", "package"], "d": ["3", "five", "10"],
     "s": ["settings", "the cart", "my orders"], "e": ["500", "403", "timeout"]}
def noisy(s):
    s = s.format(**{k: random.choice(v) for k, v in F.items()})
    if random.random() < 0.3: i = random.randrange(len(s) - 1); s = s[:i] + s[i + 1] + s[i] + s[i + 2:]   # a typo
    return random.choice(["", "hi, ", "hello team, ", "urgent: "]) + s + random.choice(["", " thanks", "!!", " asap"])
texts, labels, groups = [], [], []
for label, temps in T.items():
    for _ in range(300):
        k = random.randrange(len(temps)); texts.append(noisy(temps[k])); labels.append(label); groups.append(f"{label}-{k}")
texts, labels, groups = np.array(texts), np.array(labels), np.array(groups)
make = lambda clf: make_pipeline(TfidfVectorizer(ngram_range=(1, 2), min_df=2), clf)
X_tr, X_te, y_tr, y_te = train_test_split(texts, labels, test_size=0.25, random_state=0, stratify=labels)
for name, clf in [("Naive Bayes", ComplementNB()), ("Logistic regression", LogisticRegression(max_iter=1000))]:
    print(f"{name:20} random split accuracy {(make(clf).fit(X_tr, y_tr).predict(X_te) == y_te).mean():.3f}")
tr, te = next(GroupShuffleSplit(n_splits=1, test_size=0.25, random_state=1).split(texts, labels, groups))   # hold out whole templates
pipe = make(LogisticRegression(max_iter=1000)).fit(texts[tr], labels[tr])
print("held-out phrasings, logistic regression:")
print(classification_report(labels[te], pipe.predict(texts[te]), digits=2, zero_division=0))
lr = pipe.named_steps["logisticregression"]; vocab = pipe.named_steps["tfidfvectorizer"].get_feature_names_out()
for i, c in enumerate(lr.classes_): print(f"{c:10} top words:", [vocab[j] for j in lr.coef_[i].argsort()[::-1][:5]])
for t in ["my bag never came and I want a refund", "the app shows error 500 when paying"]:
    probs = pipe.predict_proba([t])[0]; top = probs.argsort()[::-1][:2]
    print(f"{t!r} -> {lr.classes_[top[0]]} ({probs[top[0]]:.2f}), runner-up {lr.classes_[top[1]]} ({probs[top[1]]:.2f})")
```

```text
Naive Bayes          random split accuracy 1.000
Logistic regression  random split accuracy 1.000
held-out phrasings, logistic regression:
              precision    recall  f1-score   support

     account       0.97      0.49      0.65       116
     billing       0.51      0.97      0.67        68
    delivery       0.85      0.28      0.42        60
   technical       0.58      0.96      0.73        55

    accuracy                           0.65       299
   macro avg       0.73      0.68      0.62       299
weighted avg       0.77      0.65      0.62       299

account    top words: ['reset', 'reset my', 'password', 'my password', 'my']
billing    top words: ['was', 'charged', 'cancel', 'was charged', 'for my']
delivery   top words: ['is', 'is my', 'where', 'days', 'again']
technical  top words: ['freezes', 'login', 'nothing', 'does', 'screen']
'my bag never came and I want a refund' -> billing (0.38), runner-up delivery (0.33)
'the app shows error 500 when paying' -> technical (0.67), runner-up billing (0.20)
```

A perfect score on a random split should make you suspicious, not happy: the test set contains near-copies of training messages built from the same templates, so the models only had to recognise phrasings they'd already seen. Holding out **whole phrasings** (here, entire templates, with `GroupShuffleSplit`) gives a far more honest estimate of how the model handles new ways of saying things, and the per-class report shows where it struggles: accuracy falls to 65%, with delivery recall only 28%. Real tickets behave like this second case, which is why real labelled examples, in varied wording, matter more than the choice of algorithm. The top words reveal weak spots too: "was", "is" and "for my" are among the strongest signals for billing and delivery, artefacts of the templates rather than meaningful vocabulary. And the first new message, about a bag that never came and a refund, splits almost evenly between billing (0.38) and delivery (0.33): a mixed ticket that a routing system should send to a human because the top probability is low.

## Evaluating properly

- **Stratified splits**, and for time-based data, train on the past and test on the future.
- **Per-class precision, recall and F1**, not just accuracy, especially with imbalanced classes.
- **Confusion matrix** and **error analysis**: read misclassified examples to find label noise, ambiguous categories or missing training data.
- **Calibration and thresholds**: route low-confidence predictions to humans.
- Watch for **duplicates** between train and test (common with templated or copied messages), which inflate scores.

## Common mistakes

- **Reporting only accuracy** on imbalanced data.
- **Random splits** when messages are time-dependent or duplicated.
- **Never reading the errors.**
- **Overlapping categories** that even humans can't agree on.
- **No confidence threshold** for automated decisions.

## Try it

Your ticket classifier reaches 96% accuracy, but the "account deletion" class (1% of tickets, legally important under GDPR) has 40% recall. What do you do?

Possible answer: accuracy hides the problem because the class is rare. Collect more examples of deletion requests (search historical tickets for phrases like "delete my data", "erase my account", in all supported languages), use class weights, consider a dedicated high-recall rule or binary classifier for deletion requests, set a lower threshold for that class, and evaluate on per-class recall with a business requirement (for example ≥ 95% recall, accepting more false positives reviewed by humans).

## Summary

- TF-IDF with Naive Bayes or logistic regression is a fast, strong baseline for text classification.
- Evaluate with stratified or time-based splits, per-class metrics, confusion matrices and error analysis.
- Inspect top features and confidence; route uncertain cases to humans.

## Key terms

- **Text classification:** Assigning labels to text.
- **Naive Bayes:** A probabilistic classifier assuming word independence.
- **Precision / recall:** Correct share of predicted positives / found share of actual positives.
- **Confusion matrix:** Counts of predicted versus true classes.
- **Error analysis:** Studying misclassified examples to improve a system.
