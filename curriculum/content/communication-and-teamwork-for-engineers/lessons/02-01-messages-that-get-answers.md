---
title: Messages that get answers
module: 2
position: 1
minutes: 25
objectives:
  - Write emails and chat messages that can be answered in one reply
  - Write a short, useful status update
  - Choose between asynchronous and live communication
skills: [clear-writing, meetings-remote-collaboration]
sources:
  - title: "GitLab Handbook: How to embrace asynchronous communication"
    url: https://handbook.gitlab.com/handbook/company/culture/all-remote/asynchronous/
  - title: "GitLab Handbook: Communicating effectively and responsibly through text"
    url: https://handbook.gitlab.com/handbook/company/culture/all-remote/effective-communication/
  - title: "Google Technical Writing One: Audience"
    url: https://developers.google.com/tech-writing/one/audience
---

## Why this matters

Most communication at work is short written messages: chat, email, comments on tickets. Each one either moves work forward or starts a chain of "what do you mean?" replies. When the people involved are in different time zones, every unclear message can cost a whole day. Learning to write messages that can be answered in **one reply** is one of the quickest ways to become someone people enjoy working with.

## The anatomy of a good message

A good work message usually has four parts, in this order:

1. **The point:** what you need or what's happened, in the first line.
2. **Context:** only what the reader needs to understand or act.
3. **The request:** exactly what you want the reader to do.
4. **Timing:** when you need it, and why, if it isn't obvious.

```text
Could you review my pull request #482 (the new password reset email) today?   <- point + request
It changes only the email template and one function; tests pass.             <- context
The release is tomorrow at 10:00, so a review by 18:00 would let me fix any    <- timing
comments tonight.
```

### Don't send a message that only says "Hi"

In chat, a message like "Hi, are you there?" followed by silence forces the other person to reply and then wait for your real question. Put greeting and question in **one** message: "Hi Dina, do you know which branch the payment fix is on? I need it to test the refund flow." The reader can answer immediately, even hours later.

### Make it easy to answer

- **Ask one clear question per message**, or number several: "1. … 2. …". Numbered questions get numbered answers, and none gets forgotten.
- **Offer options** when you can: "Should I (a) fix it now and delay the release by a day, or (b) release on time and fix it next week?"
- **Give a default:** "If I don't hear back by 15:00, I'll go with option (b)."

### Subject lines that work

For email, the subject line is a summary that people search for later:

| Weak | Strong |
| --- | --- |
| Question | Approval needed: €400 for load-testing tool by Friday |
| Update | Release 2.4 moved to Thursday 11 June |
| Problem | Staging database is full; deploys blocked |

### Tone

Text loses tone of voice, so short messages can sound colder than you meant. GitLab's handbook advice on communicating through text includes assuming positive intent when you read, and being explicit when you write. Two practical habits:

- Read your message once as if you were the receiver before sending.
- Add a few words of politeness and context; "Thanks!" costs nothing. But don't bury the request under paragraphs of apologies.

## Status updates

Teams and managers need to know where work stands without asking. A short, regular **status update** prevents interruptions. A common structure is **done / next / blocked**:

```text
Status: customer export feature (week 2 of 3)
Done:    CSV export works for up to 50,000 rows; code review finished.
Next:    Excel format; then test with real data from support (Thu–Fri).
Blocked: Need read access to the production replica. Asked IT on Monday (ticket #7731).
Risk:    If access doesn't arrive by Wednesday, the Friday date slips to next Tuesday.
```

The most valuable line is often the last one. Bad news delivered **early**, with its consequence and a date, gives people time to react. Bad news delivered late is a surprise, and surprises damage trust.

## Asynchronous or live?

**Asynchronous** (async) communication means people respond when they can: email, chat, comments, documents. **Synchronous** (sync) means live: calls and meetings.

| Prefer async (written) when… | Prefer a live conversation when… |
| --- | --- |
| The information is clear and the reader can act alone | Something is urgent, such as a production outage |
| People are in different time zones | A written thread has gone back and forth several times without agreement |
| You want a record people can find later | The topic is sensitive or emotional, such as difficult feedback |
| Readers need time to think or look things up | You need fast brainstorming or live debugging together |

This matches GitLab's guidance: work asynchronously by default, but use live conversation for urgent issues, live troubleshooting, brainstorming, relationship building and when a written discussion has stalled. After a live conversation, **write down the outcome** where everyone can see it, so the decision isn't lost.

> [!TIP]
> If a chat thread reaches about five replies without progress, suggest a ten-minute call, then post a two-line summary of what you agreed.

## Channels and urgency

Most teams use several channels, and each has an expected response time. A typical arrangement:

- **Phone or a dedicated alert channel:** emergencies only, such as a production outage.
- **Direct chat message:** quick questions; reply within hours.
- **Team channel:** questions others might also benefit from; answers become searchable.
- **Email or ticket:** formal requests, decisions, anything that needs a record.

Learn your team's rules and follow them. Marking everything as urgent means nothing is.

## Example

Before:

```text
hey
are you free?
the deploy failed
```

After:

```text
Hi Mark, today's 14:00 deploy to production failed at the database migration step
(log: ci.example.com/build/9912, error "column 'region' already exists").
Production is fine; it's still running yesterday's version.
Could you check whether your migration 0042 was already applied manually?
I'll hold further deploys until we know. No rush beyond today.
```

The reader knows the impact (production is safe), has the evidence (the log link and exact error), knows what to check, and knows how urgent it is.

## Try it

You're blocked: you need the API key for the payment provider's test environment, and only Elena, an administrator in another time zone, can give it to you. Write the message so that she can act without replying first.

One possible answer:

```text
Hi Elena, could you share the API key for the payment provider's **test** environment
(not production)? I need it to finish the refund feature (ticket PAY-218).
Please send it through the password manager rather than chat.
I'm blocked on testing until then, so any time today works. Thanks!
```

## Summary

- Structure messages as point, context, request, timing; put greeting and question in the same message.
- Number multiple questions, offer options and give a default to make answering easy.
- Write subject lines that summarise; read your message as the receiver before sending.
- Send regular done / next / blocked status updates and raise risks early.
- Default to async, switch to live for urgent, stalled or sensitive topics, then write down the outcome.

## Key terms

- **Asynchronous (async) communication:** Communication where people reply when they can, such as chat, email and documents.
- **Synchronous (sync) communication:** Live communication, such as calls and meetings.
- **Status update:** A short report of what's done, what's next and what's blocked.
- **Blocker:** Something that stops you from continuing your work until it's resolved.
- **Default:** What you'll do if nobody answers by a stated time.
