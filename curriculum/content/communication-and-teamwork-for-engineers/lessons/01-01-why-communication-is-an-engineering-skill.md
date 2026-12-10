---
title: Why communication is an engineering skill
module: 1
position: 1
minutes: 20
preview: true
objectives:
  - Explain how unclear communication causes real engineering problems
  - Identify the audience and purpose of a message before writing it
  - Describe the main kinds of communication in a technical team
skills: [clear-writing]
sources:
  - title: "Google Technical Writing One: Audience"
    url: https://developers.google.com/tech-writing/one/audience
  - title: "Google Engineering Practices: Writing good CL descriptions"
    url: https://google.github.io/eng-practices/review/developer/cl-descriptions.html
  - title: "GitLab Handbook: How to embrace asynchronous communication"
    url: https://handbook.gitlab.com/handbook/company/culture/all-remote/asynchronous/
---

## Why this matters

Many people choose engineering because they like working with computers more than with words. Then they start their first job and discover that a large part of the work is communication: reading tickets, asking questions, writing pull request descriptions, explaining a delay, reviewing a colleague's code, documenting how a system works.

Code is read by people as well as computers. A feature that works but that nobody understands, can't install or doesn't know exists is a feature that fails. And when a team misunderstands what it's building, no amount of good code fixes that. Communication isn't a soft extra on top of engineering. It's part of how engineering gets done.

## Where unclear communication costs real time

Here are typical situations from software teams. They're invented examples, but most engineers meet versions of them. None of them is a coding problem.

| What happened | What it cost |
| --- | --- |
| A ticket said "make the export faster" with no target | Two days of optimisation that nobody needed; the real problem was a timeout on large files |
| A message said "the server is down?" with no details | Six replies of back-and-forth before anyone could start helping |
| A pull request had no description | The reviewer guessed the purpose wrongly and asked for changes that broke the actual goal |
| An outage update said "we're looking into it" for three hours | Customers and managers kept interrupting the engineers to ask for news |
| A design decision was made in a call and never written down | Six months later the team repeated the same debate, because nobody remembered why |

Each of these is the same mistake: the writer knew something the reader didn't, and didn't pass it on.

## Two questions before you communicate

Before you write a message or a document, or start a meeting, answer two questions.

### 1. Who is the audience?

Your **audience** is the person or people who will read or hear what you say. Ask yourself:

- What do they already know? A teammate knows the codebase; a manager knows the project goals; a customer knows neither.
- What words will they understand? "The p95 latency regressed" is clear to an engineer and meaningless to most customers.
- How much time do they have? A busy manager may read only your first two sentences.

Google's technical writing course puts this as working out what your audience needs to learn, and writing for that, not for yourself. The same fact needs different words for different people.

### 2. What is the purpose?

What should the reader **know, decide or do** after reading? If you can't say it in one sentence, you're not ready to write yet. Typical purposes:

- **Inform:** "The release moved from Tuesday to Thursday."
- **Ask:** "Can you review my pull request by 15:00?"
- **Decide:** "We need to choose between PostgreSQL and MongoDB; I recommend PostgreSQL."
- **Record:** "Here's why we chose PostgreSQL, so future team members understand."

Once you know the purpose, put it at the top. Readers who stop early still get the point.

## The kinds of communication in a technical team

| Kind | Examples | Covered in |
| --- | --- | --- |
| Short messages | Chat, email, status updates, asking for help | Lessons 1.2, 2.1 |
| Work items | Bug reports, tickets, task descriptions | Lesson 2.2 |
| Documentation | READMEs, how-to guides, pull request descriptions | Lesson 2.3 |
| Feedback | Code review, design review | Lesson 3.1 |
| Live conversation | Meetings, stand-ups, pairing | Lesson 3.2 |
| Explaining and persuading | Explaining to non-technical people, presentations, design documents | Module 4 |
| Hard moments | Disagreements, incidents, saying no | Module 5 |

Many teams, especially those spread across time zones, lean on **written** communication by default. GitLab, a company that has worked fully remotely for years, describes documentation as central: people should be able to find answers without waiting for someone to wake up. Writing well is therefore one of the most useful skills you can build, and most of this course is about writing.

## Good communication is a habit, not a talent

You don't need to be outgoing or a native English speaker to communicate well at work. Clear technical communication follows learnable patterns: put the point first, give the context the reader is missing, be specific, and check you were understood. This course teaches those patterns one situation at a time, with templates you can reuse.

> [!TIP]
> Keep a file of messages and documents you admire: a pull request description that made reviewing easy, a clear incident update, a README that got you started in minutes. Copy their structure.

## Example

Here's the same request written twice.

First version:

```text
hey, the report thing isn't working, can someone look?
```

Second version:

```text
The monthly sales report (Reports > Sales > Export) fails for November.
Since this morning, clicking Export shows "Error 500" after about 30 seconds.
October still exports fine. I need the November file for the finance meeting at 14:00.
Could someone from the backend team take a look, or tell me a workaround?
```

The second version answers the questions a helper would otherwise have to ask: which report, what exactly happens, since when, what still works, how urgent it is, and who should act. It takes the writer one more minute and saves everyone else much more.

## Try it

Think of a message you received recently that confused you, or one you sent that needed several follow-up replies.

1. Who was the audience, and what did they already know?
2. What was the purpose: inform, ask, decide or record?
3. Rewrite the message's first sentence so that the purpose is clear straight away.

A possible answer for a message like "Did you see the email about the deadline?": the purpose was to tell you the deadline moved, so a better first sentence is "The project deadline moved from 10 to 17 March; details below."

## Summary

- Communication is part of engineering: unclear tickets, messages and decisions waste as much time as bugs.
- Before writing, decide who the **audience** is and what the **purpose** is: inform, ask, decide or record.
- Put the purpose first so busy readers get it.
- Technical teams communicate through messages, work items, documentation, feedback, meetings and presentations; written communication is especially important in distributed teams.
- Clear communication follows learnable patterns.

## Key terms

- **Audience:** The people who will read or hear your message.
- **Purpose:** What you want the audience to know, decide or do afterwards.
- **Asynchronous communication:** Communication where people reply when they can, such as email, tickets and documents.
- **Synchronous communication:** Communication that happens live, such as calls and meetings.
- **Pull request:** A request to merge code changes, with a description that reviewers read first.
