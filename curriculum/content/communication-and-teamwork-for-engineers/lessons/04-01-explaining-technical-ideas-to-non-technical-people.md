---
title: Explaining technical ideas to non-technical people
module: 4
position: 1
minutes: 25
objectives:
  - Lead with what the listener needs to decide or do
  - Replace jargon with plain words and concrete examples
  - Present numbers, risks and uncertainty honestly and in context
  - Offer options with their trade-offs instead of a single technical answer
skills: [stakeholder-communication]
sources:
  - title: "Google Technical Writing One: Audience"
    url: https://developers.google.com/tech-writing/one/audience
  - title: "Google Technical Writing One: Documents"
    url: https://developers.google.com/tech-writing/one/documents
  - title: "GOV.UK: Use clear language"
    url: https://guidance.publishing.service.gov.uk/writing-to-gov-uk-standards/writing-guidelines/clear-language/
---

## Why this matters

Sooner or later, you'll need to explain technical work to someone who doesn't share your background: a manager deciding whether to fund a rewrite, a client asking why a feature takes three weeks, a customer affected by an outage, a doctor using your software. These people are often the ones making decisions about your work. If they don't understand you, they can't support you, or they decide without the information you have.

## Start from what they care about

Non-technical listeners rarely care **how** something works. They care what it means for them: money, time, risk, customers, their own work. Google's technical writing course describes working out what your audience needs to learn and writing for that. For most non-technical audiences, that means answering these questions first:

- What's happening, in one sentence?
- What does it mean for them (the impact)?
- What do you need from them: a decision, money, time, patience, nothing?

Put the answer to those at the start, and the technical detail later, or only if asked. This is sometimes called **bottom line up front**.

```text
Engineer's version:  Our ORM generates N+1 queries on the orders endpoint, and with the
                     increased load since the campaign the connection pool saturates.

Manager's version:   Since the marketing campaign, the orders page has become slow for
                     everyone (8 seconds instead of 1) at busy times. We can fix it in about
                     three days. I'd like to pause the new reports feature until then.
```

The second version contains no less truth. It's just organised around the listener's needs: impact, effort, and the decision being asked for.

## Translate jargon

Technical words feel normal to you because you use them every day. To others they're noise. For each technical term, choose one of three options:

1. **Drop it** if the listener doesn't need it: "the database" rather than "the PostgreSQL primary".
2. **Replace it** with plain words: "a copy of the data in a second location" rather than "replication".
3. **Explain it once** if they'll hear it again: "an API, the agreed way two programs talk to each other". GOV.UK's guidance takes the same approach: specialist terms are fine if you explain them the first time.

Watch out for abbreviations (API, SLA, CI, DNS) and for everyday words that mean something special in tech, such as "deploy", "branch", "cache" or "migration".

## Use concrete examples and careful analogies

Abstract explanations slide past people; concrete ones stick.

- **Show the effect on a real user:** "When Dina in accounting clicks Export at month-end, she waits two minutes and sometimes gets an error."
- **Use analogies**, but say where they stop working. "Technical debt is like a loan: shortcuts save time now, but we pay interest every time we change that code later. Unlike a loan, nobody sends us a statement, so it's easy to forget it's growing."

A bad analogy can mislead more than no analogy. Use one to give a first idea, then check it hasn't created a wrong belief.

## Numbers, risk and uncertainty

### Give numbers context

A number alone means little to a non-expert. Compare it with something they know.

| Without context | With context |
| --- | --- |
| Error rate is 2% | About 1 in 50 payments fails, roughly 40 customers a day |
| 300 ms latency | Pages respond in under a third of a second, three times faster than last month |
| 99.9% uptime | About 8–9 hours of downtime a year in total |

(That last figure is simple arithmetic: 0.1% of the 8,760 hours in a year is about 8.8 hours.)

### Be honest about uncertainty

Estimates and risks are uncertain, and non-technical people often hear a number as a promise. Say how sure you are and what it depends on:

```text
Weak:   It'll take two weeks.
Better: Probably two to three weeks. The main unknown is the bank's API: if their test
        system works as documented, it's two weeks; if not, it could be three or more.
        I'll know which by Wednesday.
```

Never hide bad news to look good. A problem reported early with options is something people can manage; a problem discovered late is a crisis. (Lesson 5.3 goes further on estimates.)

## Give options, not just answers

Decision-makers need choices they can weigh. Present **two or three options** with their costs and risks, and give your recommendation:

```text
The reporting system will run out of disk space in about six weeks. Options:

A. Add disk space now: 1 day of work, about 2,000 rubles more per month. Solves it for a year.
B. Delete reports older than 2 years: 3 days of work, no extra cost. Finance must approve,
   because some old reports may be needed for audits.
C. Do nothing now: in six weeks the reports stop working.

I recommend A now, and B later once finance confirms what they need to keep.
```

This respects the listener's role: they decide on business grounds, using technical information you've made understandable.

## Check that you were understood

After explaining, check, without making the listener feel tested:

- "Does that answer your question, or should I go into more detail on any part?"
- "Just so I know I explained it well: what will you tell your team?"

If their summary is wrong, the explanation was unclear, so try a different angle.

## Example: explaining an outage to customers

A short customer-facing update after an outage:

```text
Yesterday between 14:10 and 15:05 (Moscow time), customers couldn't place orders on our
website or app. No payment information was exposed, and no orders placed before 14:10 were
affected. The cause was a faulty update to our ordering system, which we reversed. We've
added a check so that updates like this are tested automatically before they go live.
We're sorry for the trouble this caused.
```

It says what happened, when, what wasn't affected (what customers worry about most), the cause in plain words, what's been done to prevent it happening again, and an apology. It doesn't say "a misconfigured Kubernetes ingress caused 502 errors", which is true but means nothing to customers.

## Try it

Explain each of these to a non-technical manager in two or three sentences, leading with the impact:

1. The app needs to move to a newer version of its framework because the current one stops receiving security updates in four months.
2. Automated tests would take two weeks to write, but would catch bugs before customers see them.

Possible answers:

1. "In four months, the software our app is built on stops receiving security fixes, which would leave us exposed to known attacks. Updating takes about three weeks. I suggest we start next month so we finish with time to spare."
2. "Right now, customers find some bugs before we do; last month, three releases had to be fixed in a hurry. Two weeks spent on automatic checks would catch most of these before release and make each future release faster to test. I'd recommend doing it before the next big feature."

## Summary

- Lead with what the listener cares about: what's happening, the impact on them and what you need from them.
- Drop, replace or explain jargon; watch for abbreviations and everyday words with technical meanings.
- Use concrete examples and analogies, and say where analogies stop working.
- Give numbers context, and be honest about uncertainty and bad news, early.
- Offer options with costs and risks, plus a recommendation; then check you were understood.

## Key terms

- **Stakeholder:** Anyone affected by or making decisions about a piece of work.
- **Bottom line up front:** Stating the conclusion or request first, details after.
- **Jargon:** Specialist vocabulary that outsiders don't understand.
- **Analogy:** A comparison with something familiar, used to explain something new.
- **Trade-off:** What you give up to gain something else, such as speed against cost.
