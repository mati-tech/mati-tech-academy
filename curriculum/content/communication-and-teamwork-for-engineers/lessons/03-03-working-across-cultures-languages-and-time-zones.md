---
title: Working across cultures, languages and time zones
module: 3
position: 3
minutes: 25
objectives:
  - Write and speak so that colleagues with different first languages understand you
  - Notice differences in communication style without stereotyping people
  - Hand over work clearly across time zones
  - Write dates, times and numbers so they can't be misread
skills: [meetings-remote-collaboration, clear-writing]
sources:
  - title: "Microsoft Style Guide: Writing tips for a global audience"
    url: https://learn.microsoft.com/en-us/style-guide/global-communications/writing-tips
  - title: "GitLab Handbook: How to embrace asynchronous communication"
    url: https://handbook.gitlab.com/handbook/company/culture/all-remote/asynchronous/
  - title: "GitLab Handbook: Communicating effectively and responsibly through text"
    url: https://handbook.gitlab.com/handbook/company/culture/all-remote/effective-communication/
  - title: "ISO 8601: Date and time format"
    url: https://www.iso.org/iso-8601-date-and-time-format.html
---

## Why this matters

Tech is one of the most international industries. A team might have a lead in Moscow, developers in Tashkent, Dushanbe and Kabul, a designer in Berlin and a client in Dubai, each with a different first language, working hours and habits. That mix is a strength: different backgrounds catch different problems. But it also creates misunderstandings that have nothing to do with skill: a message that sounded rude, a deadline read in the wrong time zone, a "yes" that meant "I heard you" rather than "I agree".

## Language: be easy to understand

In most international tech teams, English is the shared language and most people are speaking a second or third language. The goal isn't perfect English; it's **English that can't be misunderstood**.

### In writing

Lesson 1.3 covered the main rules. For global teams, Microsoft's style guide adds tips that also help machine translation:

- Short sentences with a clear subject–verb–object order.
- Keep small words like "the", "that" and "who"; they show how a sentence fits together.
- Avoid idioms, slang, sports and culture-specific references ("it's a slam dunk", "we're in the red zone").
- Use the same word for the same thing every time.

### In conversation

- **Speak a little slower** and pause between ideas, especially in calls with poor audio.
- **Check understanding without testing people.** Instead of "Do you understand?", which many people will answer "yes" to out of politeness, ask: "What do you think the first step should be?" or summarise: "So we agree that Aziz starts with the API. Is that right?"
- **Follow up in writing.** A short written summary after a call helps everyone, especially those who found the spoken English hard to follow.
- **Learn names properly.** Ask how to pronounce a colleague's name, and use the name they prefer.

> [!NOTE]
> If English isn't your first language, you're in good company. Say so when it helps: "Sorry, could you repeat the last part more slowly?" is a normal, professional request. Most colleagues will be glad you asked rather than guessed.

## Communication styles differ: notice, don't assume

People differ in how they communicate at work, and their culture is one influence among many, along with personality, company and profession. Some common differences:

| Dimension | One end | The other end |
| --- | --- | --- |
| Directness | "This design won't work because…" | "Have we considered whether this design might have some issues…?" |
| Feedback | Criticism given openly, even in groups | Criticism given privately and gently |
| Hierarchy | Junior staff challenge the lead freely | People wait for the most senior person's view |
| Disagreement | "I disagree" is normal debate | Open disagreement feels like conflict |
| Silence | Silence means agreement | Silence means doubt or discomfort |

Two important cautions:

1. **Don't stereotype.** Knowing that styles differ helps you interpret behaviour, but individuals vary enormously. Never assume what a person thinks because of where they're from.
2. **Make the implicit explicit.** The safest approach is to **agree how the team works**: how to give feedback, how fast to reply, what "urgent" means, how decisions are made. Many teams write this down as a short **working agreement**.

In practice: if a colleague's message seems rude, assume positive intent first (GitLab's handbook makes the same point about written communication) and ask a clarifying question. And when nobody objects in a meeting, don't assume agreement: ask people directly, or invite comments in writing afterwards.

## Time zones: hand over clearly

When colleagues are spread across time zones, the working day may only partly overlap, or not at all. That changes how you work.

- **Know the overlap.** Use shared hours for live discussion and keep the rest for focused work.
- **Write handover notes.** When you finish your day, leave a short note for the next person: what's done, what's in progress, what they need to know, and what you need from them.

```text
Handover – payment refunds – end of my day (18:00 Moscow time)
Done: refund API endpoint merged; tests pass on staging.
In progress: email notification. Template done; sending not wired up (branch refunds-email).
Watch out: staging payment provider is slow today; tests may time out once, rerun them.
Need from you: please review PR #514 when you start; I'll answer comments tomorrow morning.
```

- **Don't expect instant replies** outside someone's working hours. Schedule messages if your tool allows it, so you don't wake people with notifications.
- **Rotate inconvenient meeting times** so the same people aren't always on calls late at night.
- **Know your colleagues' public holidays and important periods.** Calendars differ: for example, Nowruz is celebrated in March in several countries, and Ramadan changes date every year. A shared team calendar avoids surprises.

## Dates, times and numbers that can't be misread

| Ambiguous | Clear |
| --- | --- |
| 03/04/2026 (3 April or 4 March?) | 2026-04-03, or 3 April 2026 |
| "The call is at 3 o'clock" | "The call is at 15:00 Moscow time (12:00 UTC)" |
| "End of day" | "By 18:00 Tashkent time on Friday 5 June" |
| 1,500 vs 1.500 vs 1 500 | Say the unit and context: "1,500 rubles" in English text |

- **ISO 8601**, the international standard for dates, writes dates as year-month-day: `2026-04-03`. It sorts correctly and isn't read differently in different countries.
- **Always give a time zone**, or both people's local times. UTC (Coordinated Universal Time) is a neutral reference many teams use.
- **Use the 24-hour clock** in international messages to avoid am/pm confusion.
- **Number formats differ.** English uses a comma for thousands and a point for decimals (1,500.75); Russian uses a space and a comma (1 500,75). In code, logs and data files, follow the format the system expects.

## Example

A Moscow-based team lead writes to a developer in Kabul (Afghanistan is 1.5 hours ahead of Moscow):

```text
Ambiguous: Can you send the build by EOD? Call tomorrow at 10 to discuss.

Clear:     Could you send the build by 18:00 your time (16:30 Moscow) today?
           Then let's talk tomorrow, Wednesday 10 June, at 10:00 Moscow time
           (11:30 your time). If that's inconvenient, suggest another time.
```

## Try it

1. Rewrite: "Let's circle back on this next Tuesday at 4, it's a no-brainer anyway." for a team in Moscow and Dushanbe (Dushanbe is 2 hours ahead of Moscow).
2. A colleague never disagrees in meetings, then raises concerns later in private. Suggest two things the team could change.
3. Write the date 7 November 2026 in ISO 8601 format.

Possible answers:

1. "Let's discuss this again on Tuesday 16 June at 16:00 Moscow time (18:00 Dushanbe time). I think the decision is simple, but I'd like everyone's view." (Choose real dates.)
2. Invite comments in writing before the decision; ask each person directly for their view in the meeting; agree in the team's working agreement that disagreeing with ideas is welcome.
3. `2026-11-07`

## Summary

- Use simple, literal English; check understanding by asking for a summary, not "Do you understand?"; follow calls up in writing.
- Communication styles differ in directness, feedback, hierarchy and the meaning of silence; notice differences, but don't stereotype individuals.
- Agree how the team works in an explicit working agreement.
- Across time zones, use the overlap for live talk, write handover notes and don't expect instant replies.
- Write dates in ISO 8601 (YYYY-MM-DD), always give the time zone, use the 24-hour clock and state units.

## Key terms

- **Working agreement:** A team's written agreement about how it communicates and works together.
- **Handover note:** A summary left for the next person: done, in progress, things to know and requests.
- **Time zone overlap:** The hours when colleagues in different time zones are all working.
- **UTC:** Coordinated Universal Time, the standard reference time zone.
- **ISO 8601:** The international standard date format, year-month-day (for example 2026-11-07).
