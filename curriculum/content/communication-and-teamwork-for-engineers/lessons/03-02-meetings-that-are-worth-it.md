---
title: Meetings that are worth it
module: 3
position: 2
minutes: 25
objectives:
  - Decide whether a meeting is needed, or whether writing would work better
  - Prepare and run a meeting with a goal, an agenda and a time limit
  - Record decisions and action items with owners and dates
  - Take part in stand-ups and online meetings effectively
skills: [meetings-remote-collaboration]
sources:
  - title: "GitLab Handbook: All-Remote Meetings"
    url: https://handbook.gitlab.com/handbook/company/culture/all-remote/meetings/
  - title: "Scrum.org: What is a Daily Scrum?"
    url: https://www.scrum.org/resources/what-is-a-daily-scrum
  - title: "GitLab Handbook: How to embrace asynchronous communication"
    url: https://handbook.gitlab.com/handbook/company/culture/all-remote/asynchronous/
---

## Why this matters

A one-hour meeting with eight people costs eight hours of work. Many engineers dread meetings because so many waste that time: no clear goal, the same three people talking, and nobody sure afterwards what was decided. Yet some things really are faster live: untangling a disagreement, planning together, or getting to know new colleagues. The skill is to hold fewer meetings, and to make the ones you hold count.

## Step 1: Is a meeting needed?

Before scheduling, ask what the meeting is for. GitLab, which works fully remotely across many time zones, asks people to check first whether the goal can be reached asynchronously.

| Goal | Better done as |
| --- | --- |
| Share information that needs no discussion | A written update or a short recorded video |
| Get feedback on a document | Comments on the document, with a deadline |
| Make a decision with clear options | A written proposal; meet only if comments don't settle it |
| Resolve a disagreement or a confusing problem | A meeting |
| Brainstorm, plan together, or build relationships | A meeting |

## Step 2: Prepare: goal, agenda, people

### A goal in one sentence

Write what the meeting must produce: "Choose the database for the reporting service" or "Agree the order of work for next sprint". If you can't write it, you're not ready to meet.

### An agenda, shared in advance

An **agenda** lists the topics, in order, with a rough time for each. GitLab's handbook is blunt about it: "No agenda, no attenda". It asks for a live document linked from the calendar invitation and shared well before the meeting, so people can prepare and add topics.

```text
Meeting: Choose a database for the reporting service    Thu 10:00–10:25
Goal: decide between PostgreSQL and ClickHouse, or agree what we still need to find out.

Before the meeting: read the 1-page comparison (link) and add questions as comments.

1. Questions on the comparison (10 min) – Dina
2. Decision or next steps (10 min) – all
3. Who does what (5 min) – Aziz
```

### The right people

Invite people who must **contribute or decide**. Everyone else can read the notes. Smaller meetings decide faster.

## Step 3: Run it

- **Start and end on time.** Don't restart for latecomers; the notes will catch them up. GitLab suggests 25- or 50-minute meetings, leaving a gap before the next call.
- **Have a facilitator** who keeps to the agenda and the clock, and a **note-taker**. These can rotate.
- **Keep to the goal.** When a new topic comes up, put it in a "parking lot" list for later.
- **Bring in quiet voices.** Ask people directly: "Elena, you've worked with ClickHouse; what's your view?" The best idea doesn't always come from the loudest person.
- **Finish by reading out the decisions and action items** so everyone hears them and can correct mistakes.

## Step 4: Notes, decisions and action items

Notes are what make a meeting useful for people who weren't there, and for everyone a month later. GitLab's handbook advises documenting everything live in the shared agenda document.

The most important parts are:

- **Decisions:** what was agreed, and briefly why.
- **Action items:** each with **one owner** and a **date**. "We should look into it" means nobody will. "Aziz: benchmark both databases with last month's data by Tuesday" will get done.
- **Open questions:** what still needs an answer, and who will find it.

```text
Notes – Database for reporting service – Thu 11 June
Present: Dina, Aziz, Elena, Mark (Rustam absent)

Decisions
- We'll use PostgreSQL for now; data volume is small enough for at least a year.
  Reason: the team knows it, and we already run it in production.

Action items
- Aziz: create the reporting database on staging – by Mon 15 June
- Elena: write down the volume at which we should reconsider ClickHouse – by Wed 17 June

Open questions
- Do we need reports in real time, or is daily enough? Mark will ask the sales team.
```

Post the notes where the team will find them, such as the team channel or the project's documentation, on the same day.

## Stand-ups

Many teams have a short daily meeting, often called a **stand-up**. In Scrum, it's the **Daily Scrum**: a 15-minute event for the developers to inspect progress toward the sprint goal and adjust their plan. Practical rules:

- Keep it short: focus on progress, plans and **blockers**.
- Don't solve problems in the stand-up. Agree who will meet afterwards ("Let's take that after, Aziz and Mark").
- Mention blockers early; that's the most useful thing a stand-up does.

A clear stand-up contribution takes under a minute:

```text
Yesterday I finished the CSV export; it's in review. Today I'm starting the Excel format.
I'm blocked on test data: I need access to the reporting replica. Rustam, can we talk after?
```

## Online meetings

- **Test your microphone and camera** before important calls; join a minute early.
- **Mute when you're not speaking** in larger calls; unmute to talk.
- **Share only the window you need**, and close chats and notifications that might show private information.
- **Use the chat** for links and questions without interrupting.
- **Record** when people in other time zones can't attend, if everyone agrees. GitLab adds recording links to the agenda document so others can catch up.

> [!TIP]
> Speaking up in a meeting in a second language is hard for many people. Preparing one or two sentences beforehand, and writing your point in the meeting chat or agenda document, makes it much easier, and it helps everyone else follow too.

## Example: rescuing a bad meeting

A "quick sync" invitation has no description and eight attendees. Instead of accepting, a good team member replies:

```text
Happy to join. Could you add the goal and a short agenda? If it's mainly an update,
I'd be glad to read a written summary instead and add questions in the document.
```

This is polite, helps the organiser, and often turns a 60-minute meeting into a 5-minute read.

## Try it

You need your team (5 people, two time zones) to decide whether to move releases from Thursday to Tuesday.

1. Should this start as a meeting or in writing? Why?
2. Write a meeting goal and a three-item agenda with times.
3. Write two example action items in the correct form.

Possible answers: 1. Start in writing: a one-page proposal with the reasons and options, open for comments for two days. Meet for 15 minutes only if the comments don't settle it. 2. Goal: "Decide the release day from July, or agree what data we need first." Agenda: questions on the proposal (5 min); decision (7 min); action items (3 min). 3. "Mark: update the release calendar by Fri 19 June." "Dina: tell the support team about the new day by Mon 22 June."

## Summary

- Meet only when live conversation adds value; share information and collect feedback in writing.
- Every meeting needs a one-sentence goal, an agenda shared in advance, and only the people who must contribute or decide.
- Start and end on time; have a facilitator and a note-taker; park off-topic items; bring in quiet voices.
- Notes record decisions, action items (one owner, one date each) and open questions, and are shared the same day.
- Stand-ups are short, focus on progress and blockers, and leave problem-solving for afterwards.

## Key terms

- **Agenda:** The list of topics for a meeting, with times and owners.
- **Facilitator:** The person who guides the meeting and keeps it on time and on topic.
- **Action item:** A task agreed in a meeting, with one owner and a due date.
- **Stand-up (Daily Scrum):** A short daily meeting about progress, plans and blockers.
- **Parking lot:** A list of off-topic items to deal with later.
