---
title: Communicating at scale
module: 5
position: 3
minutes: 30
objectives:
  - Write clear technical documents
  - Present to different audiences
  - Use asynchronous communication well
skills: [technical-direction, engineering-delivery-leadership]
sources:
  - title: "Google Technical Writing courses"
    url: https://developers.google.com/tech-writing
  - title: "Barbara Minto: The Pyramid Principle"
    url: https://www.barbaraminto.com/
  - title: "GitLab Handbook: communication and asynchronous work"
    url: https://handbook.gitlab.com/handbook/communication/
---

## Why this matters

As your scope grows, you can't be in every conversation. Your influence travels through what you write and present: RFCs, strategy documents, incident updates, announcements, talks. A clear one-page document can align fifty people; a confusing one can waste hundreds of hours. Communication is a core technical leadership skill, not a soft extra.

## Writing that gets read

- **Lead with the point** (the Pyramid Principle): start with the conclusion or request, then the supporting arguments, then detail. "Recommendation: migrate to managed PostgreSQL in Q2. Reasons: … Details: …"
- **Know the audience and purpose**: what do they need to know, decide or do?
- **Short sentences, plain words**, active voice, defined terms; one idea per paragraph.
- **Structure for scanning**: headings, short lists, tables for comparisons, a summary at the top.
- **Show, don't assert**: data, examples, diagrams.
- **Edit ruthlessly**: cut a third of the first draft; ask someone else to read it.
- For non-native readers and translation tools (common in international teams), simple sentence structure helps everyone.

## Presenting

- **One message** per talk, stated at the start and the end.
- **Tailor depth**: executives want the decision, impact and risks in five minutes; engineers want the design and trade-offs; mixed audiences need a summary with optional detail.
- **Use visuals** that support the message (one diagram, one chart) rather than walls of text.
- **Prepare for questions**: list the five hardest and answer them in advance.
- **Practise** with a colleague; time it.

## Asynchronous communication

Distributed and busy teams depend on written, asynchronous work:

- Prefer **documents and threads** over meetings for information sharing and early feedback; use meetings for discussion, decisions that need real-time interaction, and relationships.
- Write **status updates** in a consistent format (lesson 4.3) that people can read in two minutes.
- Make **decisions visible** in a shared place (ADRs, decision logs).
- **Default to open channels** over private messages for team topics, so knowledge is shared and searchable.
- Respect time zones and focus time: no expectation of instant replies; agree response time norms (for example same working day for normal requests; on-call for emergencies).

## Common mistakes

- **Burying the point** at the end of a long document.
- **One document for every audience.**
- **Meetings that could have been a document**, and documents that needed a conversation.
- **Decisions in private chats.**
- **Slides full of text** read aloud.

## Try it

Rewrite this opening of an email to engineering leadership: "As you may know, over the past few months we have been experiencing some issues with our build system which have been impacting teams in various ways, and after looking into a number of options…"

Possible answer: "Request: approve 2 engineer-months in Q1 to move CI to the shared build platform. Why: build times average 45 minutes and fail randomly 20% of the time, costing an estimated 300 engineer-hours a month across 6 teams; the platform reduced build time to 12 minutes in the pilot team. Risk: two weeks of migration disruption per team, scheduled outside release weeks. Details and alternatives are in the attached RFC."

## Summary

- Write with the point first, for a specific audience and purpose, in plain, structured, evidence-based, well-edited prose.
- Present one clear message tailored to the audience, with supporting visuals, prepared answers and practice.
- Use asynchronous communication deliberately: documents, consistent updates, visible decisions, open channels and respectful response norms.

## Key terms

- **Pyramid Principle:** Lead with the conclusion, then supporting points.
- **Audience analysis:** Identifying what readers need to know, decide or do.
- **Asynchronous communication:** Communication not requiring simultaneous presence.
- **Decision log:** A shared record of decisions.
- **Status update:** A brief regular report of progress, risks and needs.
