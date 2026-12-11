---
title: Incidents and blameless postmortems
module: 5
position: 2
minutes: 30
objectives:
  - Communicate clearly during an incident, with clear roles and regular updates
  - Write status updates for colleagues and for customers
  - Write a blameless postmortem with a timeline, causes and action items
  - Explain why blame makes systems less safe
skills: [incident-response, difficult-conversations]
sources:
  - title: "Google SRE book: Managing Incidents"
    url: https://sre.google/sre-book/managing-incidents/
  - title: "Google SRE book: Postmortem Culture: Learning from Failure"
    url: https://sre.google/sre-book/postmortem-culture/
  - title: "Google SRE book: Example Postmortem"
    url: https://sre.google/sre-book/example-postmortem/
---

## Why this matters

Every system fails sometimes: a bad release, a full disk, an expired certificate, a provider outage. When it happens, users are affected, managers want answers, and several engineers are trying to fix things at once. In that pressure, **communication often fails before the technology does**: two people make conflicting changes, nobody tells customers what's going on, the boss interrupts every five minutes for news.

After the incident, how the team talks about it decides whether the same failure happens again. This lesson covers both: communicating during an incident, and learning from it afterwards.

## During an incident

### Declare it early

An **incident** is an unplanned problem that needs an urgent, coordinated response. Google's SRE book suggests declaring an incident if any of these is true: a second team is needed to fix the problem; customers can see the outage; or the problem is still unsolved after an hour of focused work. It also advises declaring early: it's easier to stand down a small incident than to organise a response hours into a growing one.

Declaring an incident means saying clearly, in the agreed channel: "I'm declaring an incident: checkout is failing for some customers. I'm incident commander for now. Updates in #inc-checkout."

### Clear roles

Confusion about who does what is a major cause of slow recovery. The SRE book describes these roles:

| Role | Responsibility |
| --- | --- |
| **Incident commander** | Leads the response, keeps the overall picture, assigns tasks. Holds every role not yet given to someone else. Usually doesn't make the technical changes. |
| **Operations** | The people actually changing the system. Ideally only they change it during the incident, so changes don't conflict. |
| **Communication** | Sends regular updates to the responders, managers and, if needed, customers. |
| **Planning** | Handles longer-term needs: filing bugs, arranging handovers, recording temporary changes that must be undone later. |

In a small team, one person may hold several roles. What matters is that everyone knows who is leading. If the commander hands over (for example at the end of their working day), they say so explicitly and stay until the new commander confirms: "Dina, you're incident commander from now. Confirm?" "Confirmed, I have it."

### One shared document

The SRE book calls the **live incident document** the incident commander's most important responsibility: a shared document that several people can edit at once. Put the most important information at the top:

```text
INCIDENT: Checkout failing for some customers       Status: MITIGATING
Commander: Amir   Ops: Dina, Oleg   Comms: Lena     Started: 14:10 (Moscow time)

Current state: about 20% of checkout attempts fail with an error. Rolled back
the 13:55 release at 14:32; failure rate dropping.
Next update: 14:50

Timeline (Moscow time)
14:10  Alerts: checkout error rate above 5%. Amir declares incident.
14:18  Dina: errors started right after the 13:55 release.
14:25  Decision: roll back the 13:55 release.
14:32  Rollback finished. Error rate falling.
```

This document lets newcomers catch up without interrupting the people fixing things, and it becomes the basis for the postmortem.

### Status updates

Updates should be **regular and predictable**, even when there's nothing new. "Still investigating, no change, next update in 30 minutes" is useful; silence makes people anxious and causes interruptions. A good internal update answers:

- What's the impact right now?
- What are we doing about it?
- When is the next update?

```text
14:40 UPDATE: About 20% of checkouts were failing since 14:10. We rolled back
today's release at 14:32 and the failure rate is falling (now about 2%).
We're watching to confirm. Next update 14:50 or sooner if anything changes.
```

For customers, use plain language (lesson 4.1): what's affected, what isn't, what you're doing, and when they'll hear more. Never guess the cause publicly before you know it, and don't promise a fix time you aren't sure about.

```text
We're aware that some customers can't complete payment on our website. Orders
already placed aren't affected, and no payment data has been exposed. We've found
the likely cause and are fixing it. Next update by 15:15 Moscow time.
```

## After the incident: the blameless postmortem

A **postmortem** is a written record of an incident: what happened, its impact, what was done, the causes, and what will change to prevent it or reduce its impact next time. The SRE book lists common reasons to write one, including user-visible downtime beyond a threshold, any data loss, an engineer having to intervene manually (for example, a rollback), a long time to resolve, and a monitoring failure. Teams should agree these criteria **before** incidents happen.

### Why blameless?

A **blameless** postmortem looks for the causes of an incident in systems and processes, not in the faults of individuals. It assumes everyone acted with good intentions, based on the information they had at the time. As the SRE book puts it: "You can't 'fix' people, but you can fix systems and processes."

This isn't about being soft. It's practical:

- If people are blamed, they hide mistakes, and the team loses the information it needs to prevent the next incident (lesson 5.1).
- "Oleg ran the wrong command" is never the whole story. Why could a single command delete production data? Why did it look the same as the safe command? Why was there no confirmation, and no tested backup? Those questions lead to fixes; blaming Oleg leads nowhere.

Compare:

| Blaming | Blameless |
| --- | --- |
| "Oleg forgot to check the config." | "The release process had no automatic check of the config, so an invalid value reached production." |
| "The on-call engineer was too slow." | "The alert went to an email folder that isn't monitored at night, so it took 40 minutes to reach anyone." |

### What a postmortem contains

The SRE book's example postmortem uses sections like these:

- **Summary:** two or three sentences.
- **Impact:** who was affected, how, and for how long, in numbers.
- **Timeline:** what happened when, from the first sign to full recovery (copy it from the incident document).
- **Root causes and trigger:** the underlying conditions, and what set the incident off. Often there are several contributing causes.
- **Detection and resolution:** how you found out, and how you fixed it.
- **Lessons learned:** what went well, what went wrong, and where you got lucky.
- **Action items:** specific changes, each with an **owner** and a **due date** or ticket.

"Where we got lucky" is an important and often forgotten question: "The failure happened at 14:00, not 03:00, when nobody would have seen the alert" points to a real weakness.

### Good action items

Action items are where the learning becomes real. Make them specific, owned and trackable:

| Weak | Strong |
| --- | --- |
| "Be more careful with releases." | "Add an automatic config check to the release pipeline. Owner: Dina. Ticket OPS-412, due 30 June." |
| "Improve monitoring." | "Send checkout alerts to the on-call phone, not email. Owner: Oleg. OPS-413." |

"Be more careful" isn't an action item; it relies on people never making mistakes, which is the opposite of the blameless approach.

### Share and review it

The SRE book is blunt about this: a postmortem nobody reviews is about as useful as no postmortem at all. Have the postmortem reviewed by people outside the incident, share it widely, and follow up until the action items are done. Many teams discuss notable postmortems in a regular meeting, so that everyone learns from each failure.

## Try it

Rewrite these postmortem lines to be blameless and actionable:

1. "Root cause: Lena deployed on Friday evening without telling anyone."
2. "Action item: Developers should test better."

Possible answers:

1. "Root cause: releases could be started at any time without a second person's approval or an announcement, so a release went out on Friday evening when few people were available to respond." Action: "Require one approval and an automatic message in #releases for every production release. Owner: Lena. OPS-420."
2. "Action item: Add an automated end-to-end test of the checkout flow that runs before every release. Owner: Amir. QA-88, due 15 July."

## Summary

- Declare incidents early; use clear roles (incident commander, operations, communication, planning) and hand over explicitly.
- Keep one live incident document with the current state at the top and a timeline below.
- Send regular, predictable updates: impact, actions, next update time. For customers, use plain words and don't guess.
- A blameless postmortem looks for causes in systems and processes; blame makes people hide mistakes.
- Include summary, impact, timeline, causes, detection and resolution, lessons (including luck), and specific action items with owners. Get it reviewed and follow up.

## Key terms

- **Incident:** An unplanned problem that needs an urgent, coordinated response.
- **Incident commander:** The person who leads the response and keeps the overall picture.
- **Mitigation:** Reducing the impact quickly (for example by rolling back), before the full fix.
- **Postmortem:** A written analysis of an incident and the changes that will follow.
- **Blameless:** Focusing on systems and processes rather than on individuals' faults.
- **Action item:** A specific follow-up change with an owner and a due date.
