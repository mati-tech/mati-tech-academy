---
title: Disagreement and psychological safety
module: 5
position: 1
minutes: 30
objectives:
  - Disagree about ideas without attacking people
  - Explain what psychological safety is and why it helps teams learn
  - Help build a team where people speak up about problems and mistakes
  - Commit to a team decision you argued against
skills: [difficult-conversations]
sources:
  - title: "Amy Edmondson (1999): Psychological Safety and Learning Behavior in Work Teams. Administrative Science Quarterly 44(2), 350–383"
    url: https://doi.org/10.2307/2666999
  - title: "Google re:Work: Understand team effectiveness"
    url: https://rework.withgoogle.com/intl/en/guides/understand-team-effectiveness
  - title: "Amazon Leadership Principles: Have Backbone; Disagree and Commit"
    url: https://atoz.amazon/en-us/discover/leadership-principles
  - title: "Google Engineering Practices: The Standard of Code Review (resolving conflicts)"
    url: https://google.github.io/eng-practices/review/reviewer/standard.html
---

## Why this matters

Engineers disagree all the time: about designs, priorities, estimates, tools, whether code is ready. That's healthy. A team where nobody disagrees isn't a team in agreement; it's a team where people have stopped saying what they think. Problems that someone noticed but didn't mention become outages, security holes and failed projects.

The goal isn't to avoid disagreement. It's to disagree **well**: about ideas, with evidence, without damaging the relationship, and then to move forward together.

## Psychological safety

In 1999, Harvard researcher **Amy Edmondson** published a study of 51 work teams in a manufacturing company. She defined **team psychological safety** as "a shared belief held by members of a team that the team is safe for interpersonal risk taking". In plain words: people believe they won't be embarrassed, ignored or punished for asking a question, admitting a mistake, raising a concern or suggesting an idea.

Her study found that psychological safety was linked to **learning behaviour** (asking for feedback, discussing errors, trying new things), and learning behaviour was linked to better team performance. Teams that felt safe talked about problems openly, so they could fix them.

Google later studied 180 of its own teams in a project called **Project Aristotle**. Of the five factors it found in effective teams, psychological safety was the most important. The others were dependability, structure and clarity, meaning, and impact. The researchers concluded that **how** team members worked together mattered more than **who** was on the team.

### What it is not

Psychological safety is often misunderstood:

- It is **not** about being nice all the time or avoiding conflict. It's what makes honest disagreement possible.
- It is **not** low standards. A team can expect excellent work and still make it safe to say "I'm stuck" or "I broke it".
- It is **not** something only managers create. Every team member makes it a little stronger or weaker with how they react to others.

### What you can do, whatever your role

- **Respond well to bad news.** When someone admits a mistake, your first words matter. "Thanks for telling us quickly. What do we need to do?" builds safety. "How could you do that?" destroys it.
- **Admit your own mistakes and gaps.** "I was wrong about the cache; your approach is better." "I don't understand this part. Can you explain it?" When experienced people do this, everyone else feels safer doing it too.
- **Ask for input, especially from quiet people.** "Oleg, you know the billing system best. What risks do you see?"
- **Thank people for disagreeing with you**, even when you still don't agree.
- **Never mock a question.** No "Everyone knows that." No sighing.

## How to disagree well

### Separate the idea from the person

Talk about the proposal, the code or the data, not the person's ability or character.

| Attacks the person | About the idea |
| --- | --- |
| "You clearly don't understand caching." | "I think this cache could return stale prices. Here's the case I'm worried about." |
| "That's a stupid design." | "I see a problem with this design when two users edit at once." |
| "You always overcomplicate things." | "Could a simpler version meet the goals? For example..." |

### Understand before you argue

Many arguments are actually misunderstandings. Before disagreeing, check you understand their position (lesson 1.2):

> "Let me check I've got this right: you want to delay the release because the payment tests are flaky, not because you think the feature is broken?"

Often you'll find you agree on more than you thought, and the real disagreement is narrower.

### Bring evidence and say how sure you are

"I think" is weaker than "In last month's logs, this query took over 5 seconds 300 times." Data, examples and tests settle many arguments that opinions can't. And be honest about your confidence: "I'm fairly sure, but I haven't tested it" invites people to check, not to fight.

### Agree on what "better" means

Disagreements often come from different goals. One person optimises for speed of delivery, another for long-term maintenance, a third for cost. Name the criteria: "We're choosing between fast to build and cheap to run. Which matters more for this project?" Then the decision becomes easier, or at least clearer about what's being traded.

### Choose the right channel

Text strips out tone (lesson 2.1). If a written discussion goes back and forth more than two or three times, or feelings are starting to rise, move to a call: "This is getting long in comments. Can we talk for 15 minutes?" Afterwards, write down what was decided so everyone can see it. Google's code review guide gives the same advice for review disagreements that get stuck: meet face to face or on video, then record the result in the review.

Give critical feedback **in private** when it's about a person's behaviour. Disagreeing with an idea in a team discussion is normal; criticising someone's conduct in front of others is not.

## Disagree, then commit

Not every disagreement ends in agreement. Teams need to decide and move on. Amazon's leadership principles include "**Have Backbone; Disagree and Commit**": challenge decisions you disagree with, respectfully, even when it's uncomfortable, but once a decision is made, commit to it fully.

Committing means:

- You make the decision succeed. You don't build it half-heartedly to prove you were right.
- You don't reopen the argument every week, unless **new information** appears. "The load test results are in, and they show the problem I was worried about" is a good reason to revisit. "I still don't like it" is not.
- You don't complain about the decision to others behind the team's back.

If you've lost an argument on something that seriously worries you (safety, security, legal issues, users' data), it's right to record your concern in writing or to raise it with someone more senior. That's different from refusing to accept an ordinary technical decision.

## Example: a disagreement handled well

```text
Dina: I'd like to push back on releasing Friday. The new payment flow failed 3 of
      200 test runs yesterday, and I don't think we know why yet.

Amir: Thanks for flagging that. I saw the failures and assumed it was the test
      server. Do you think it's the code?

Dina: Not sure. Two of the three failed at the same step, which makes me think
      it's real. I could be wrong.

Amir: OK. Releasing Friday matters for the campaign, but a payment bug matters
      more. Proposal: you and I spend this afternoon on it. If we find the cause
      by tomorrow noon, we release Friday; if not, Monday, and I'll tell
      marketing today that Monday is possible. Does that work?

Dina: Works for me.
```

Dina raises the concern early, with evidence and an honest level of confidence. Amir thanks her, asks rather than defends, names the trade-off and proposes a decision with a clear condition.

## Try it

Rewrite each comment so it disagrees with the idea, not the person, and gives a reason or evidence:

1. "Your estimate is ridiculous."
2. "Why would anyone use a spreadsheet for this?"

Possible answers:

1. "Two days seems short to me: the last two integrations with this bank took about a week each because of their test environment. Could we plan for a week, or find out first whether their test system has improved?"
2. "I'm worried a spreadsheet will get hard to manage once several people edit it at once, and we'd lose the history of changes. Have we considered a small database, or is the data small enough that it won't matter?"

## Summary

- Psychological safety is a shared belief that the team is safe for interpersonal risk taking (Edmondson, 1999). It supports learning, and it was the top factor in Google's Project Aristotle.
- It isn't niceness or low standards; everyone builds or weakens it by how they react to questions, mistakes and bad news.
- Disagree about ideas, not people; understand first; bring evidence; agree on criteria; move heated text discussions to a call.
- Once decided, commit fully; reopen only with new information, and escalate only real safety, security or legal concerns.

## Key terms

- **Psychological safety:** A shared belief that it's safe to take interpersonal risks in the team, such as asking questions or admitting mistakes.
- **Learning behaviour:** Seeking feedback, discussing errors and experimenting, so the team improves.
- **Disagree and commit:** Arguing your view honestly, then fully supporting the decision once it's made.
- **Escalate:** Raise an issue with someone more senior when it can't be resolved at your level.
