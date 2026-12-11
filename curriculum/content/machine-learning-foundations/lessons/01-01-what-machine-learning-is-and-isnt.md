---
title: What machine learning is, and isn't
module: 1
position: 1
minutes: 20
preview: true
objectives:
  - Explain how learning from examples differs from writing rules
  - "Name the parts of a machine learning system: data, model, training, prediction"
  - Decide when machine learning is a good fit, and when it isn't
  - Describe the steps of a typical machine learning project
skills: [ml-supervised-learning]
sources:
  - title: "Google Machine Learning Crash Course"
    url: https://developers.google.com/machine-learning/crash-course
  - title: "scikit-learn: Getting started"
    url: https://scikit-learn.org/stable/getting_started.html
---

## Why this matters

Machine learning (ML) sorts your email, recommends videos, recognises faces in photos, translates text, flags suspicious card payments and powers today's AI assistants. It's also surrounded by hype. To use it well, as a developer, analyst or decision-maker, you need a clear, honest picture of what it actually does, what it needs, and where it fails.

## Rules versus learning

A traditional program follows **rules a person wrote**. A spam filter might say: "if the subject contains 'free' or 'winner', it's spam."

```python
# A hand-written rule versus a rule learned from examples
def rule_based_spam(subject):
    return "free" in subject.lower() or "winner" in subject.lower()

print(rule_based_spam("FREE tickets for you"))
print(rule_based_spam("Fr3e iPhone, click now"))   # spammers change the spelling
```

```text
True
False
```

The rule works until spammers write "Fr3e". Someone has to keep adding rules forever, and for many tasks (recognising a cat in a photo, understanding a spoken word) nobody can even write the rules down.

**Machine learning** turns this around. Instead of writing rules, you give the computer many **examples** with the right answers (thousands of emails marked "spam" or "not spam"), and an algorithm **finds a rule** (a **model**) that fits them. Then the model makes predictions for new examples it has never seen.

| | Traditional programming | Machine learning |
| --- | --- | --- |
| Input | Rules + data | Examples (data + answers) |
| Output | Answers | A model (the learned rule) |
| Changes when | A person rewrites the rules | You retrain on new examples |

## The parts of an ML system

- **Data:** examples, usually a table where each row is one example (an email, a flat, a patient) and each column a **feature** (a measurable property: word counts, size, age).
- **Labels:** the right answers you want to predict (spam or not, the rent, the diagnosis).
- **Model:** a mathematical function with adjustable numbers (**parameters**). A straight line `rent = c + m × size` is a model with parameters c and m.
- **Training:** an algorithm adjusts the parameters so the model's outputs match the labels as closely as possible on the training examples.
- **Prediction (inference):** using the trained model on new data.
- **Evaluation:** measuring how well the model works on data it **didn't** train on. This step decides whether the model is any good, and it's where many projects go wrong (module 2).

## When machine learning is a good fit

ML tends to work well when:

- The rules are too complex or unknown to write by hand (images, speech, text).
- There's a clear pattern in the data, and **enough examples** with reliable labels.
- Predictions can be checked and some errors are acceptable or can be caught.
- The patterns change over time and the system needs to adapt (spam, fraud).

ML is often the **wrong** tool when:

- Simple rules work fine. A shop's delivery fee ("free over 3,000 rubles") should be an `if`, not a model.
- There's little data, or the labels are unreliable. A model can only learn what the data shows, including its mistakes.
- Every decision must be exactly explainable or exactly correct (calculating tax, controlling a dose).
- The past isn't a good guide to the future. A model learns patterns from historical data; if the world changes, those patterns can mislead.

## A model is not magic

A model learns **correlations in its training data**, not understanding. If most photos of wolves in the training set have snow in the background, a model may learn "snow means wolf". If past hiring decisions were unfair, a model trained on them can repeat the unfairness. Module 6 is about recognising and reducing these problems.

## The steps of an ML project

1. **Define the problem:** what exactly to predict, for whom, and how you'll know it's good enough.
2. **Collect and explore data.**
3. **Prepare data:** clean it, handle missing values, turn text categories into numbers.
4. **Choose and train models**, starting with a simple **baseline**.
5. **Evaluate honestly** on data the model hasn't seen.
6. **Improve:** better features, other models, tuning.
7. **Deploy and monitor:** use the model and keep checking it as data changes.

In practice, most time goes into steps 1–3 and 5. This course follows the same order.

## Common mistakes

- **Using ML where a rule would do.** Simpler is cheaper and more reliable.
- **Skipping the problem definition.** "Use AI on our data" isn't a problem.
- **Trusting results on the training data.** A model can memorise answers; only new data shows if it learned.
- **Ignoring where the data came from.** Biased or outdated data gives biased or outdated models.

## Try it

For each task, say whether ML is a good fit, and why:

1. Converting temperatures from Celsius to Fahrenheit.
2. Estimating the price of a used car from its make, year, mileage and condition, using 50,000 past sales.
3. Recognising handwritten digits on postal envelopes.
4. Deciding the annual tax for a company.

Possible answers: 1. No: there's an exact formula. 2. Yes: many examples, a complex but real pattern, and small errors are acceptable. 3. Yes: the rules are hard to write, but examples are easy to collect; this is a classic ML task. 4. No: tax follows exact legal rules that must be applied precisely and explainably.

## Summary

- Traditional programs follow rules people write; machine learning finds a rule (a model) from examples with answers.
- An ML system has data (features), labels, a model with parameters, training, prediction and evaluation.
- ML fits complex patterns with enough reliable data; it's the wrong tool when simple rules work, data is poor, or exactness is required.
- Models learn correlations in their data, including its biases.

## Key terms

- **Machine learning:** Building models that learn patterns from data instead of following hand-written rules.
- **Feature:** A measurable input property of an example.
- **Label:** The correct answer for an example, which a model learns to predict.
- **Model:** A function with parameters, adjusted during training.
- **Training:** Adjusting a model's parameters to fit example data.
- **Inference (prediction):** Using a trained model on new data.
