---
title: Presentations and demos
module: 4
position: 2
minutes: 25
objectives:
  - Structure a short technical presentation around one message
  - Design slides that support what you say instead of repeating it
  - Prepare a demo that still works when something goes wrong
  - Handle questions, including ones you can't answer
skills: [stakeholder-communication]
sources:
  - title: "The Scrum Guide (2020): Sprint Review"
    url: https://scrumguides.org/scrum-guide.html
  - title: "Zach Holman: speaking.io"
    url: https://speaking.io/
  - title: "Google Technical Writing One: Audience"
    url: https://developers.google.com/tech-writing/one/audience
---

## Why this matters

Engineers present more often than they expect: showing a finished feature at the end of a sprint, explaining a proposal to the team, defending a project at university, or giving a five-minute demo in a job interview. A good presentation gets your work understood, used and funded. A confusing one can make good work look weak.

The good news: technical presentations aren't about charisma. They're about preparation and structure, and both can be learned.

## Start with one message

Before you open any slide software, finish this sentence:

> After my talk, the audience will know / believe / do **________**.

For example: "...will agree to move the login service to the new database" or "...will know how to use the new export feature". Everything in the talk should support that one message. Anything that doesn't (the interesting bug you fixed on the way, the history of the library) is cut, or saved for questions.

Then think about the audience, as you did in lesson 4.1. Who are they, what do they already know, and what do they care about? A demo for your own team can show code. The same feature shown to sales should show what customers will see.

## A simple structure

For a short technical talk (5–15 minutes), this structure works almost every time:

1. **The problem** (why should they care?): "Support spends about 6 hours a week exporting reports by hand."
2. **What you did** (the solution, at the right level of detail): "We added a one-click export to the reports page."
3. **Proof** (the demo, the numbers, the results): "Here it is working. In testing, an export takes 4 seconds."
4. **What's next, and what you need** (decision, feedback, help): "We'd like to release it on Monday. Any objections from support?"

Notice that the problem comes first. If people don't understand why something matters, they won't pay attention to how it works.

### Timing

Plan about **one to two minutes per slide**, so a 10-minute talk has roughly 5–10 slides, not 30. Rehearse with a timer: almost everyone runs longer than they expect. If you have 10 minutes, plan for 8, so there's time for questions and for things going wrong.

## Slides that help

Your slides support what you say; they're not your script. If the audience is reading long text on a slide, they aren't listening to you.

- **One idea per slide**, with a title that states the point: "Exports now take 4 seconds, not 20 minutes" says more than "Results".
- **Few words.** Short phrases, not paragraphs. Put details in a document you share afterwards.
- **Large text.** Code and text must be readable from the back of the room and in a small video window. For code, show only the few lines that matter and make them big.
- **Simple charts.** One message per chart, with labelled axes and units. Highlight the number you want people to remember.
- **High contrast.** Dark text on a light background (or the reverse). Projectors and shared screens wash out pale colours.

## Demos that survive failure

A live demo is the most convincing thing you can show, and the most likely to go wrong. Network problems, an expired login, a test server that someone restarted, a notification popping up with a private message: experienced presenters plan for all of these.

Before the demo:

- **Write a script.** Know every click and every piece of input in advance. Don't improvise.
- **Prepare the data.** Use a test account with realistic, fictional data that is already in the right state. Never demo with real customer data.
- **Rehearse on the same setup**: the same laptop, the same network, the same screen-sharing tool.
- **Clean your screen.** Close other apps and tabs, turn on "do not disturb", and hide bookmarks, passwords and private files.
- **Make things readable.** Zoom the browser or increase the terminal font size until it looks too big. It probably isn't.
- **Have a backup.** Record a video or take screenshots of the demo working. If the live version fails, say "Let me show you the recording I made this morning" and carry on.

During the demo, **say what you're doing and why**: "I'll export last month's report... and here's the file, with all 1,240 rows." Silence while you type is hard to watch, and the audience may not know where to look.

If something breaks, stay calm and be honest: "That's not what should happen. I'll note it and switch to the recording." Don't spend five minutes debugging in front of everyone. A calm recovery often makes a better impression than a perfect demo.

## Questions

Questions show that people are interested. Some practical habits:

- **Repeat or rephrase the question** before answering, so everyone hears it (especially online) and you check you understood it.
- **Answer briefly**, then check: "Does that answer it?"
- **If you don't know, say so**, and offer to find out: "I don't know the exact figure. I'll check and send it to everyone today." Then actually do it. Guessing and being wrong does far more damage than "I don't know".
- **If a question is off-topic or very detailed**, offer to take it afterwards: "That's a good question about the database schema. Can we go through it after the meeting?"

## The sprint review: a common demo

Many teams that use Scrum demo their work at the **Sprint Review**. The Scrum Guide says its purpose is to inspect the outcome of the sprint and decide what to adapt next. In other words, it's a working session to get feedback, not a performance. Show working software, not slides about it; be honest about what isn't finished; and invite the people who will use it to try it and comment.

## Online presentations

Many presentations now happen over video calls. A few extra points:

- Share **one window**, not your whole screen, so private notifications stay hidden.
- Look at the camera when making your main points, and keep your face visible if you can.
- You can't see confused faces, so **pause and ask** more often: "Any questions so far?" Then wait a few seconds; people need time to unmute.
- Send the slides or a link to the recording afterwards, for people in other time zones (lesson 3.3).

## Try it

Your team has built a feature that sends customers an SMS when their order is shipped. You have 5 minutes at the sprint review. Write the one-sentence message and a four-part outline (problem, what you did, proof, what's next).

A possible answer:

- **Message:** After the demo, the team agrees the shipping SMS is ready to release on Thursday.
- **Problem:** About 30% of support calls are "Where is my order?"
- **What we did:** Customers now get an SMS with a tracking link when their order ships.
- **Proof:** Live demo with a test order: mark it shipped, the SMS arrives on my phone in a few seconds, and the link opens the tracking page. Backup: a screen recording.
- **What's next:** Release on Thursday; we'll compare the number of "Where is my order?" calls before and after for two weeks. Do we need support to update their scripts first?

## Summary

- Decide on one message and build the talk around it; know your audience.
- Use the structure problem, what you did, proof, what's next; plan one to two minutes per slide, and leave time spare.
- Slides support you: one idea each, a title that states the point, few words, large text, simple charts.
- Script, rehearse and back up demos; use test data; clean your screen; narrate what you do; recover calmly.
- Repeat questions, answer briefly, and say "I don't know, I'll find out" when it's true.

## Key terms

- **Key message:** The one thing the audience should know, believe or do after your talk.
- **Demo:** A live or recorded showing of working software.
- **Sprint Review:** The Scrum event where the team shows the sprint's results and gets feedback.
- **Backup recording:** A video of the demo working, used if the live demo fails.
- **Speaker notes:** Notes visible only to the presenter, so slides can stay short.
