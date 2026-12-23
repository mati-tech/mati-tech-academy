---
title: Mentoring and coaching
module: 3
position: 1
minutes: 30
objectives:
  - Distinguish mentoring, coaching and sponsoring
  - Run effective mentoring sessions
  - Delegate to grow others
skills: [team-leadership-mentoring]
sources:
  - title: "John Whitmore: Coaching for Performance (GROW model)"
    url: https://en.wikipedia.org/wiki/GROW_model
  - title: "Harvard Business Review: The Real Benefit of Finding a Sponsor"
    url: https://hbr.org/2011/01/the-real-benefit-of-finding-a-sponsor
  - title: "Lara Hogan: Manager voltron (different people for different support needs)"
    url: https://larahogan.me/blog/manager-voltron/
---

## Why this matters

A technical leader's impact multiplies through other people. Helping a junior engineer become independent, or a senior engineer grow into a lead, creates more value than any feature you could write yourself, and it's one of the main things senior engineers are evaluated on. But "helping" can mean very different things, and the wrong kind (always giving answers, taking over hard tasks) keeps people dependent.

## Three different things

| | Mentoring | Coaching | Sponsoring |
|---|---|---|---|
| What | Sharing your experience and advice | Asking questions that help someone find their own answers | Using your influence to create opportunities for someone |
| Best when | The person lacks knowledge or context | The person has the knowledge but is stuck, or needs to grow judgement | The person is ready for bigger challenges but lacks visibility |
| Sounds like | "When I faced this, I…" | "What options do you see? What's stopping you?" | "I recommended you to lead the migration." |

Good leaders switch between them deliberately. Sponsorship is especially important for people from under-represented groups, who are often mentored but less often sponsored.

## Coaching with GROW

A simple structure for a coaching conversation:

- **Goal**: "What would you like to achieve by the end of this conversation / this quarter?"
- **Reality**: "What's happening now? What have you tried? What's getting in the way?"
- **Options**: "What could you do? What else? What would you do if you weren't afraid of failing?"
- **Will / way forward**: "What will you do, by when? How will you know it worked? What support do you need?"

Resist the urge to solve the problem for them; ask, listen, and offer advice only when it clearly helps ("Would it help if I shared what I'd do?").

## Effective mentoring

- **Agree the purpose**: what does the mentee want to grow in (system design, communication, debugging, career)?
- **Regular rhythm**: for example 30–45 minutes every two weeks, with the mentee driving the agenda.
- **Concrete practice**: pair on a design, review their RFC, let them lead a meeting and debrief afterwards.
- **Share failures**, not only successes; they're usually more instructive.
- **End when it's done**, or change mentors as needs change.

## Delegation that grows people

Delegate **outcomes**, not just tasks, with the level of autonomy matched to experience:

1. "Do exactly this" (for very new tasks).
2. "Look into it and report back; I'll decide."
3. "Recommend an approach; we'll decide together."
4. "Decide and let me know."
5. "Decide; no need to tell me."

Make the level explicit, give context (why it matters, constraints), agree check-ins, and accept that people will do things differently from you. Stretch assignments slightly beyond current ability, with support, are the fastest way people grow.

## Common mistakes

- **Always giving the answer**, so people never build judgement.
- **Delegating only boring tasks** and keeping interesting ones.
- **Taking work back** at the first difficulty.
- **Mentoring without a goal.**
- **Only sponsoring people like yourself.**

## Try it

A mid-level engineer asks you how to design a new notification service. Show how you'd respond with coaching rather than giving a design.

Possible answer: "Great, what's the goal of the service, and who uses it?" (Goal) "What do we have today for notifications, and what problems does it cause?" (Reality) "What design options can you think of? What would each mean for reliability if the SMS provider is down?" (Options) "Which would you choose and why? How about writing a one-page RFC by Thursday, and we'll review it together with someone from the platform team?" (Way forward). Offer a pointer ("look at how the outbox pattern handles this") only if they're stuck, and debrief after the review.

## Summary

- Mentoring shares experience, coaching draws out the person's own thinking, sponsoring creates opportunities; use each deliberately.
- Use GROW for coaching conversations, and give mentoring a goal, a rhythm and concrete practice.
- Delegate outcomes with explicit autonomy levels and stretch assignments, and don't take work back too quickly.

## Key terms

- **Mentoring:** Guidance based on the mentor's experience.
- **Coaching:** Helping someone find their own answers through questions.
- **Sponsorship:** Actively advocating for someone's opportunities.
- **GROW model:** Goal, Reality, Options, Will.
- **Stretch assignment:** Work slightly beyond someone's current ability.
- **Delegation level:** How much decision authority is handed over.
