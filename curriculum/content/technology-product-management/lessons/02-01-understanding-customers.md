---
title: Understanding customers
module: 2
position: 1
minutes: 40
objectives:
  - Run customer interviews that avoid bias
  - Use jobs to be done
  - Synthesise research into insights
skills: [product-discovery]
sources:
  - title: "Rob Fitzpatrick: The Mom Test"
    url: https://www.momtestbook.com/
  - title: "Clayton Christensen et al.: Know Your Customers' 'Jobs to Be Done' (HBR)"
    url: https://hbr.org/2016/09/know-your-customers-jobs-to-be-done
  - title: "Nielsen Norman Group: User interviews 101"
    url: https://www.nngroup.com/articles/user-interviews/
---

## Why this matters

Customers are bad at predicting what they'll do and polite enough to say your idea is great. Ask "Would you use an app that does X?" and most say yes; few ever download it. The skill of product discovery is learning what people **actually do and struggle with** today, through interviews and data, so you can find problems worth solving before writing code.

## Interviews that produce truth

Rob Fitzpatrick's **Mom Test** rules: talk about their life, not your idea; ask about specifics in the past, not hypotheticals about the future; talk less, listen more.

| Weak question | Better question |
|---|---|
| Would you use an app to plan meals? | Tell me about the last time you planned meals for the week. What did you do? |
| How much would you pay for this? | What do you use for this today? What does it cost you, in money or time? |
| Do you think this is a good idea? | What's the hardest part of doing this now? Why? |
| Would a dashboard help? | Walk me through how you prepared last month's report. |

Good practice: recruit people who match the target segment (and some who don't fit your assumptions), interview weekly rather than in big batches, bring the designer and an engineer, record with consent, take notes on **facts, quotes and emotions**, and ask "why?" and "tell me more" often. End with "Is there anything I should have asked?".

## Jobs to be done

Customers "hire" products to make progress in a situation. A **job statement**: *When [situation], I want to [motivation], so I can [expected outcome]*. For example: "When I'm closing the month as a shop owner, I want to see which products made money, so I can decide what to reorder." Jobs reveal **competition** you might miss (spreadsheets, an accountant, doing nothing) and what matters to customers (speed, confidence, looking competent to the boss), beyond features.

## Synthesising research

After a batch of interviews, turn notes into insights: tag observations, cluster them (affinity mapping), and count how often each problem appears and how strongly. A small example:

```python
from collections import Counter, defaultdict

notes = [  # (interview, tag, intensity 1-3 from emotion and workaround effort)
    ("I1", "reorder decisions guessed", 3), ("I1", "export to Excel every week", 2), ("I1", "price changes hard", 1),
    ("I2", "reorder decisions guessed", 2), ("I2", "can't see profit per product", 3),
    ("I3", "export to Excel every week", 3), ("I3", "can't see profit per product", 2), ("I3", "staff access sharing passwords", 2),
    ("I4", "reorder decisions guessed", 3), ("I4", "can't see profit per product", 3),
    ("I5", "price changes hard", 2), ("I5", "export to Excel every week", 2),
    ("I6", "can't see profit per product", 2), ("I6", "reorder decisions guessed", 2), ("I6", "staff access sharing passwords", 3),
]
people, strength = defaultdict(set), Counter()
for who, tag, intensity in notes:
    people[tag].add(who); strength[tag] += intensity
n = len({w for w, _, _ in notes})
print(f"{n} interviews\n")
for tag in sorted(people, key=lambda t: (-len(people[t]), -strength[t])):
    print(f"{len(people[tag])}/{n} people, intensity {strength[tag]:2}  {tag}")
```

```text
6 interviews

4/6 people, intensity 10  reorder decisions guessed
4/6 people, intensity 10  can't see profit per product
3/6 people, intensity  7  export to Excel every week
2/6 people, intensity  5  staff access sharing passwords
2/6 people, intensity  3  price changes hard
```

Counts from six interviews aren't statistics, but they show patterns: profit visibility and reorder guessing come up for most people and with strong emotion; both point to the same underlying job (knowing what to reorder). Combine interviews with **quantitative data** (product analytics, support tickets, surveys) to check how widespread a problem is.

## Common mistakes

- **Pitching instead of listening.**
- **Hypothetical questions** ("would you…?").
- **Only talking to friendly or existing customers.**
- **Research in rare big projects** instead of a continuous habit.
- **Cherry-picking quotes** that support what you already wanted to build.

## Try it

Write five interview questions for the owners of small cafés, to learn about how they manage staff schedules.

Possible answer: (1) "Tell me about the last time you made the weekly schedule. Walk me through it." (2) "What happened the last time someone couldn't come to a shift?" (3) "What tools do you use for this now: paper, a spreadsheet, a messenger group? What do you like and dislike about them?" (4) "How long does scheduling take you each week, and when do you do it?" (5) "What's the most stressful part of managing staff hours?" Plus follow-ups: "Why?", "Can you show me?", "What did you do then?"

## Summary

- Interview about past behaviour and specifics, not opinions about your idea; listen more than you talk; interview continuously with the trio.
- Jobs to be done describe the progress customers want in a situation and reveal real competition and motivations.
- Synthesise notes by tagging and clustering, look at breadth and intensity, and check with quantitative data.

## Key terms

- **Customer interview:** A conversation to learn about customers' behaviour and problems.
- **The Mom Test:** Rules for questions that produce honest answers.
- **Jobs to be done:** The progress customers try to make in a situation.
- **Affinity mapping:** Grouping research observations into themes.
- **Insight:** A meaningful finding about customers that informs decisions.
