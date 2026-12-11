---
title: Estimates, saying no and managing expectations
module: 5
position: 3
minutes: 25
objectives:
  - Explain why software estimates are uncertain, and why people underestimate
  - Give honest estimates as ranges with assumptions
  - Say no or not yet while offering options
  - Report delays early and keep people's expectations realistic
skills: [stakeholder-communication, difficult-conversations]
sources:
  - title: "Construx: The Cone of Uncertainty"
    url: https://www.construx.com/blog/the-cone-of-uncertainty/
  - title: "Buehler, Griffin and Ross (1994): Exploring the \"planning fallacy\". Journal of Personality and Social Psychology 67(3), 366–381"
    url: https://doi.org/10.1037/0022-3514.67.3.366
  - title: "GitLab Handbook: Asynchronous communication"
    url: https://handbook.gitlab.com/handbook/company/culture/all-remote/asynchronous/
---

## Why this matters

"How long will it take?" may be the question engineers hear most often, and the one that causes the most trouble. Managers plan launches, budgets and promises to customers around your answer. If it's too optimistic, everyone downstream suffers: weekends lost, customers disappointed, trust damaged. Closely related is the hardest word in many workplaces: **no**. Agreeing to everything feels helpful at the moment you say it, and causes the same damage later.

This lesson is about giving honest answers to both questions in a way that helps people plan.

## Why estimates are hard

### Uncertainty shrinks as you learn

At the start of a project, many decisions haven't been made: exactly what the feature does, how the design will look, which edge cases matter. The **cone of uncertainty**, popularised by Steve McConnell and his company Construx, shows how big this effect is: at the very first idea stage, even a skilled estimate can be off by a factor of four in either direction, from a quarter of the real effort to four times it. The range narrows as decisions are made: requirements agreed, design done.

Two points matter for communication:

- **The cone narrows only when decisions are made**, not just because time passes. If requirements stay vague, the uncertainty stays.
- **A precise early estimate is misleading.** Saying "23 days" at the idea stage suggests an accuracy you don't have.

### People are optimistic about their own tasks

Psychologists call our tendency to underestimate how long our own tasks will take the **planning fallacy**. In a well-known study (Buehler, Griffin and Ross, 1994), psychology students predicted on average that their thesis would take about 34 days; it actually took about 56, and fewer than a third finished by the time they predicted. We imagine the task going smoothly and forget the interruptions, the problems we can't foresee and the other work that will compete for our time.

Engineers do the same. We estimate the time to write the code, and forget testing, code review, fixing review comments, deployment, documentation and meetings.

## Giving better estimates

### Give a range, with assumptions

A single number sounds like a promise. A range with the main uncertainty is honest and more useful:

```text
Weak:   Two weeks.
Better: Two to four weeks. The main unknown is the old billing code: if it's as
        clean as the parts I've seen, two weeks; if it needs rewriting, closer to
        four. I'll know which after I spend Monday and Tuesday reading it, and
        I'll update you on Wednesday.
```

This gives the listener three things: a range to plan with, the reason for it, and when they'll get a better answer.

### Break the work down

Large tasks are estimated worse than small ones. List the parts, including the ones people forget:

```text
Export to PDF
- Generate the PDF from the report data     2–3 days
- Layout for long tables (page breaks)       1–2 days
- Tests                                       1 day
- Code review and fixes                       1 day
- Release and check in production           0.5 day
Total                                       5.5–7.5 days of work
```

Then remember that **days of work aren't calendar days**. If you spend half your time on support and meetings, 6 days of work takes 12 working days: more than two calendar weeks.

### Use past data

The best predictor of how long something will take is how long similar things took before. "The last two integrations with a payment provider took 8 and 11 days" is better evidence than any feeling. Keep a simple record of your estimates and actual times; you'll learn how optimistic you are.

### Don't let pressure change the estimate

Sometimes the reply is: "That's too long. Can't you do it in a week?" An estimate is a prediction, not a negotiation. Pressure changes the number someone says, not the work involved. The honest response is to keep the estimate and change something else:

> "I can't do all of it in a week. In a week, I could do the PDF export without the special table layout, so long reports would look rough. Or I could do it all in two weeks if Oleg takes my support duty. Which works better?"

## Scope, time, people: choose

When someone wants more than fits, there are only a few levers: **reduce the scope**, **move the date**, or **change the resources** (more people, or fewer other duties), and adding people late often slows things down at first, because they need time to learn the project. Quality is not a lever: cutting testing just moves the time to later, when customers find the bugs.

Making these trade-offs visible lets the decision-maker choose, which is their job.

## Saying no (or not yet)

You'll often be asked to take on work you don't have time for, or that you think is a bad idea. Saying yes to everything means doing several things badly, or quietly failing on something you promised.

A good "no" is about **priorities**, not about you being unhelpful:

```text
Weak:   I'm too busy.
Weak:   Sure! (and then it never happens)

Better: I'd like to help, but I'm on the payment release until Thursday, and
        it's our top priority. Options: I can look at it on Friday; or, if
        this is more urgent than the release, could you check with Lena which
        should come first? Or Amir knows this area too, and might have time now.
```

Patterns that help:

- **Acknowledge the request** so the person feels heard.
- **Explain the conflict** in terms of priorities they understand.
- **Offer options**: later, smaller, someone else, or "let's ask the person who sets priorities".
- **Let the right person decide.** If two people both say their request is urgent, it's not your job to secretly choose; ask your lead to decide.

When you think something is a bad idea, say so clearly, with reasons, before you start (lesson 5.1). If the decision is made anyway, commit to it.

## Report problems early

Estimates will sometimes be wrong; that's normal. What damages trust is **hiding it**. Delays told early can be managed: the manager can move the launch, cut scope or tell the customer. Delays revealed on the due date are a crisis.

```text
Update on PDF export: it'll be late. I estimated 5.5–7.5 days; I'm now at day 6
with about 4 days left. The page-break layout for long tables was much harder
than expected. Options: (A) release on Monday without the special table layout,
and add it the following week; (B) release everything on Thursday. I'd suggest A,
because support needs the basic export most. Let me know which you prefer.
```

This follows everything from lesson 4.1: the news first, the reason in plain words, options with a recommendation, and no excuses or drama. It's also written so it can be read and acted on without a meeting: the asynchronous style from lesson 2.1, which GitLab's handbook describes for teams spread across time zones.

A good habit: when you're about halfway through a task, compare where you are with your estimate. That's the moment to warn people, not the day before the deadline.

## Try it

Your manager asks: "Can you add Google login to our app by Friday?" It's Monday. You've never set up Google login, and you're also fixing a bug due Wednesday. Write your reply.

A possible answer:

```text
I can start on Wednesday after the bug fix is done. I haven't set up Google
login before, so my estimate is wide: 2 to 4 days of work, depending on how our
current login code is structured. That means Friday is possible but unlikely;
next Tuesday or Wednesday is more realistic. If Friday really matters, we could
ask Dina, who has done it before, to pair with me on Wednesday. I'll give you a
firmer date on Wednesday evening, once I've looked at the code.
```

## Summary

- Early estimates are very uncertain (the cone of uncertainty), and people underestimate their own tasks (the planning fallacy).
- Give ranges with the main assumption and a date for a better estimate; break work down, include the forgotten parts, and use past data.
- Days of work aren't calendar days; pressure doesn't change the work, so trade scope, date or resources, never quality.
- Say no or not yet by acknowledging, explaining priorities and offering options; let the right person decide between competing requests.
- Report delays as soon as you know, with options and a recommendation.

## Key terms

- **Estimate:** A prediction of effort or duration, best given as a range with assumptions.
- **Cone of uncertainty:** The idea that estimates are very uncertain early in a project and become more accurate as decisions are made.
- **Planning fallacy:** The tendency to underestimate how long our own tasks will take.
- **Scope:** What is included in a piece of work.
- **Commitment:** A promise to deliver by a date, which should be made only when the estimate is reliable enough.
