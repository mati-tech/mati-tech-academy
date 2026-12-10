---
title: Review a pull request
kind: homework
submit: text
points: 15
minutes: 45
---

## Task

A teammate opened a pull request titled **"update"** with no description. It changes this Python function, which applies a discount code to an order total:

```python
def apply(t, c):
    if c == "SALE10":
        t = t - t * 0.1
    if c == "SALE20":
        t = t - t * 0.2
    if c == "FREESHIP":
        t = t - 300
    print("new total", t)
    return t
```

Context you know: totals are in rubles, shipping costs 300 rubles but only applies to orders under 3,000 rubles, the codes come from user input, and the shop has had bugs before with negative totals.

1. Write **at least five review comments** using the Conventional Comments format (`label (decoration): subject`, then a short explanation). Include at least one `issue (blocking)`, one `suggestion` or `nitpick`, one `question` and one `praise`. Every comment must explain why.
2. Write a **comment about the pull request itself** (title and description), asking for what a reviewer needs.
3. Now switch roles. Imagine a reviewer left you this comment on your own code: "This is bad, use a dictionary." Write a calm, professional **reply** that asks for or accepts the reasoning.

## What to hand in

Your review comments, the comment on the pull request description, and your reply, as text.

## How it's graded

| Criterion | Points |
| --- | --- |
| At least five comments with correct labels and decorations | 4 |
| Comments find real problems (for example negative totals, case-sensitive codes, the shipping rule, unclear names, the print) | 5 |
| Every comment explains why and is about the code, not the person | 3 |
| Useful request for a better title and description | 1 |
| Calm, constructive reply as the author | 2 |
