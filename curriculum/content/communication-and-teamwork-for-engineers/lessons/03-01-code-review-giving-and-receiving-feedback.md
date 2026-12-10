---
title: "Code review: giving and receiving feedback"
module: 3
position: 1
minutes: 30
objectives:
  - Write review comments that are kind, specific and explain why
  - Label comments so authors know what must change and what is optional
  - Respond to feedback on your own work without defensiveness
  - Resolve disagreement in a review constructively
skills: [feedback-code-review, github-collaboration]
sources:
  - title: "Google Engineering Practices: How to write code review comments"
    url: https://google.github.io/eng-practices/review/reviewer/comments.html
  - title: "Google Engineering Practices: Handling pushback in code reviews"
    url: https://google.github.io/eng-practices/review/reviewer/pushback.html
  - title: "Google Engineering Practices: How to handle reviewer comments"
    url: https://google.github.io/eng-practices/review/developer/handling-comments.html
  - title: "Conventional Comments"
    url: https://conventionalcomments.org/
---

## Why this matters

In most software teams, no code reaches the main branch until another person has reviewed it. **Code review** catches bugs, spreads knowledge and keeps the code consistent. But it's also where many teams' worst conflicts happen: a careless comment can feel like a personal attack, and a defensive reply can turn a small suggestion into a week-long argument. The technical part of reviewing is learned with experience. The communication part can be learned now, and it matters from your first pull request.

## Giving feedback: the reviewer's side

Google publishes the guidelines its engineers use for code review. Their advice on writing comments boils down to a few rules.

### 1. Be kind, and comment on the code, not the person

```text
Bad:  Why did you do it this way? This is wrong.
Good: This loop calls the database once per order, which will be slow for large carts.
      Could we load all the orders in one query before the loop?
```

The first version is about the author and their decision. The second is about the code and its effect. Words like "you always", "obviously" and "just" ("just use a dictionary") make people feel stupid; leave them out.

### 2. Explain why

A comment that only says "change this" teaches nothing and invites argument. Explain the reason: a bug, a performance cost, a convention, readability. Google's guidance asks reviewers to share the reasoning or the best practice behind a comment.

### 3. Point out problems; let the author own the fix

Google's guidelines note that fixing the change is the author's responsibility, not the reviewer's. Pointing out the problem and letting the author choose a solution often leads to learning and sometimes to a better solution. Direct suggestions or example code are still fine when they genuinely help.

### 4. Label how important each comment is

Without labels, an author can't tell a serious bug from a matter of taste, and may spend an hour on something you didn't care about. Google's guidelines suggest prefixes such as:

- **Nit:** a minor point; good to fix, but not essential.
- **Optional** (or **Consider**): a suggestion the author may ignore.
- **FYI:** information for the future; no change expected now.

**Conventional Comments** is a popular format that makes this systematic. Each comment starts with a label and optional decorations:

```text
issue (blocking): this deletes the user's files even when the upload fails.
  Could we move the delete after the upload succeeds?

suggestion (non-blocking): a dictionary keyed by email would make this lookup easier to read.

question: what happens here if the API returns an empty list?

nitpick: typo in the variable name "recieve".

praise: really clear tests, the edge cases made this easy to review.
```

The labels it suggests include **praise**, **nitpick**, **suggestion**, **issue**, **todo**, **question**, **thought**, **chore** and **note**, with decorations such as **(blocking)** and **(non-blocking)**.

### 5. Ask real questions

If you don't understand something, ask; don't accuse. "Is there a reason this retries five times?" may reveal a good reason you didn't know. But if the code needed explaining, the explanation probably belongs in the code (clearer names or a comment), not only in the review thread. Google's guidance says the same.

### 6. Say what's good

Google's guidelines encourage reviewers to point out when the author did something well, and why. Praise isn't decoration: it tells the author what to keep doing, and it makes criticism easier to accept.

## Receiving feedback: the author's side

It's normal to feel a sting when someone criticises code you worked hard on. Professionals feel it too; the skill is not letting it drive your reply.

1. **Remember the review is about the code.** The reviewer is helping the code, the team and, over time, you.
2. **Assume good intent.** A blunt comment is usually a busy person writing fast, not an attack.
3. **Reply to every comment**, even with "Done" or "Good catch, fixed in the latest commit". Unanswered comments leave reviewers unsure.
4. **If you disagree, explain your reasoning once, calmly**, with facts: "I kept the loop because the cart is limited to 20 items, so it's at most 20 queries. Happy to change it if you think the limit might grow."
5. **If the reviewer didn't understand your code**, treat that as information: others won't understand it either. Make the code clearer rather than only explaining in the thread. Google's guidance for authors makes this point.
6. **Say thank you** when a review catches a real problem.

### Make your pull requests easy to review

The kindest thing you can do for your reviewer is a small, focused pull request with a clear description (lesson 2.3). Reviewing 50 changed lines carefully is easy; reviewing 2,000 lines carefully is almost impossible, so large reviews get rushed.

## When reviewer and author disagree

Google's guidance on pushback suggests the reviewer first consider whether the author is right: the author is often closer to the code. If the author's argument holds up, the reviewer should accept it. If not, the reviewer explains further, showing they've understood the author's point.

Practical steps when a thread gets stuck:

1. **Move from text to talk.** After two or three rounds, have a short call. Then write the outcome in the thread.
2. **Separate taste from substance.** If it's a style preference not covered by the team's style guide, the author usually decides. If it affects correctness, security or long-term maintenance, it deserves the discussion.
3. **Ask a third person** or follow the team's rules if you still can't agree. Escalating isn't a failure; endless arguments are.

## Example: one review, two styles

The same review, written two ways, for a function that saves user settings.

Harsh and unclear:

```text
This is messy. Use a transaction. Also naming is bad. And where are the tests??
```

Clear and kind:

```text
issue (blocking): if saving the second setting fails, the first one is already written,
  so the user ends up with half their settings saved. Wrapping both writes in a database
  transaction would keep them consistent.

suggestion (non-blocking): `data2` could be `notification_settings` so it's clear what it holds.

todo: could you add a test for the failure case? The happy path is well covered already.

praise: nice job validating the input before touching the database.
```

Both reviews ask for the same changes. The second tells the author what matters most, why, and what's already good, and it will get a faster, friendlier response.

## Try it

Rewrite these review comments to be kind, specific and labelled:

1. "Wrong."
2. "Why didn't you use the helper function?"
3. "This won't scale."

Possible answers:

1. "issue (blocking): this returns the price before the discount is applied; for a 10% discount on 1,000 ₽ it shows 1,000 instead of 900."
2. "suggestion (non-blocking): `format_price()` in utils.py already handles the currency symbol and rounding. Using it would keep prices consistent across pages."
3. "question: this loads every order into memory. How many orders do our largest customers have? If it's tens of thousands, paginating might be needed."

## Summary

- Review the code, not the person; be kind and explain why.
- Point out problems and let the author own the fix; offer code when it truly helps.
- Label comments (blocking issue, suggestion, nit, question, praise) so authors know what must change.
- As an author, assume good intent, reply to every comment, disagree once with reasons, and make unclear code clearer.
- Keep pull requests small; move stuck threads to a short call and write down the outcome.

## Key terms

- **Code review:** Another developer examining a change before it's merged.
- **Reviewer:** The person reviewing the change.
- **Author:** The person who wrote the change.
- **Nit (nitpick):** A minor, non-essential comment.
- **Blocking comment:** A comment that must be resolved before the change is accepted.
- **Conventional Comments:** A format that starts each review comment with a label such as issue, suggestion or praise.
