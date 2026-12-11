---
title: Write a blameless postmortem
kind: homework
submit: text
points: 20
minutes: 60
---

## Task

Here are the notes from a real-looking (but fictional) incident at an online bookshop. They were written in a hurry and contain blame. Turn them into a proper **blameless postmortem**.

```text
Wed 17 June 2026, times Moscow
09:05 Timur ran the database cleanup script on PRODUCTION instead of TEST (he
      had both terminals open, they look the same). Deleted all reviews older
      than 2025.
09:40 Customer emails: "where did reviews go?" Support asked in #general, nobody
      answered for a while.
10:15 Aisha noticed the message, checked DB, found ~48,000 reviews missing.
10:20 Aisha told the team lead. Decided to restore from backup.
10:30 Found last night's backup. Restore takes long because nobody had done it
      before, had to read the docs.
12:50 Restore done, reviews back. Reviews written 00:00–09:05 today (~120) lost
      because they weren't in the backup.
Notes: Timur should be more careful. Monitoring didn't catch it. Lucky that
the backup existed at all; backups were only set up last month.
```

1. Write the postmortem with these sections: summary; impact (with numbers); timeline; root causes and trigger; detection and resolution; lessons learned (what went well, what went wrong, where we got lucky); action items.
2. It must be **blameless**: describe causes in terms of systems and processes. You may mention people's names in the timeline as participants, but never as the cause.
3. Write at least **four action items**, each specific, with an owner (invent names) and a ticket number or due date. At least one must address detection, and one the restore process.
4. Write a short **customer message** (60–100 words) for the shop's website explaining what happened to the reviews.

## What to hand in

The postmortem and the customer message, as text.

## How it's graded

| Criterion | Points |
| --- | --- |
| All sections present; summary and impact are clear, with numbers | 4 |
| Accurate, readable timeline | 3 |
| Blameless: causes are systems and processes, not people | 4 |
| Lessons learned include where the team got lucky | 2 |
| At least four specific, owned, trackable action items covering detection and restore | 4 |
| Customer message is plain, honest and doesn't blame anyone | 3 |
