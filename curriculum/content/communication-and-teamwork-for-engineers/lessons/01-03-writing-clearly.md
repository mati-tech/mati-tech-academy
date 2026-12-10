---
title: Writing clearly
module: 1
position: 3
minutes: 30
objectives:
  - Put the main point first in messages, paragraphs and documents
  - Write short sentences in the active voice with specific words
  - Use one term per idea and define technical terms for the reader
  - Write plain English that readers with English as a second language understand
skills: [clear-writing]
sources:
  - title: "Google Technical Writing One: Active voice vs. passive voice"
    url: https://developers.google.com/tech-writing/one/active-voice
  - title: "Google Technical Writing One: Short sentences"
    url: https://developers.google.com/tech-writing/one/short-sentences
  - title: "Google Technical Writing One: Words"
    url: https://developers.google.com/tech-writing/one/words
  - title: "GOV.UK: Use clear language"
    url: https://guidance.publishing.service.gov.uk/writing-to-gov-uk-standards/writing-guidelines/clear-language/
  - title: "Microsoft Style Guide: Writing tips for a global audience"
    url: https://learn.microsoft.com/en-us/style-guide/global-communications/writing-tips
---

## Why this matters

Clear writing isn't about fancy vocabulary. In technical work it means one thing: the reader understands what you meant, quickly, the first time. That matters even more when many readers, and often the writer too, use English as a second language. The good news is that clear writing follows a small set of rules that anyone can learn, and the same rules make your writing easier to translate.

## Rule 1: Put the main point first

Readers decide in the first sentence whether to keep reading. Start with the conclusion, the request or the decision, then give the details.

```text
Before: I've been looking at the payment service logs over the last few days and noticed
that some requests take longer than usual, especially in the evening, which could be
related to the database backups, so I think we might want to move them.

After:  I suggest moving the nightly database backup from 20:00 to 03:00. Payment requests
slow down from about 1 second to 6 seconds while it runs, and evening is our busiest time.
```

The same applies to paragraphs: Google's technical writing course recommends stating the paragraph's central point in its first sentence. A reader who reads only the first sentence of each paragraph should still get the message.

## Rule 2: Short sentences, one idea each

Long sentences make readers hold many ideas in their head at once. Aim for **one idea per sentence**. GOV.UK, which writes for the whole UK public, suggests splitting sentences over 25 words.

```text
Before (40 words): After you have installed the dependencies, which you can do by running the
install script that is located in the scripts folder, you should configure the environment
variables, otherwise the application will not be able to connect to the database.

After: Run scripts/install.sh to install the dependencies. Then set the environment variables.
Without them, the application can't connect to the database.
```

When a sentence contains a series of steps or items, turn it into a **list**: numbered when the order matters, bulleted when it doesn't.

## Rule 3: Use the active voice

In the **active voice**, the subject does the action: "The script deletes old logs." In the **passive voice**, the action is done to the subject, and often nobody is named: "Old logs are deleted." Google's course recommends active voice by default because it's shorter and says who does what.

| Passive | Active |
| --- | --- |
| The configuration file is read at start-up. | The server reads the configuration file at start-up. |
| A decision was made to delay the release. | We decided to delay the release. |
| The bug will be fixed. | Aziz will fix the bug by Thursday. |

The last row shows why it matters: the passive version hides **who** and **when**, which are exactly what the reader needs. Passive voice is fine when the actor is unknown or unimportant ("The data is encrypted at rest"), but choose it on purpose.

## Rule 4: Use specific words

Vague words force the reader to guess.

| Vague | Specific |
| --- | --- |
| The app is slow. | The search page takes 6 seconds to load. |
| Soon | By Friday 17:00 |
| Some users | About 40 users on Android 13 |
| Fix the issue with the thing | Fix the crash when uploading a photo larger than 10 MB |
| There is a problem with the server. | The API server returns error 503 for every request. |

Google's course also suggests replacing weak openings like "There is" and "There are" with a real subject and verb, as in the last row.

## Rule 5: One term per idea, defined once

If you call something "the dashboard" in one paragraph, "the admin panel" in the next and "the control page" later, readers will wonder whether these are three different things. Choose **one term** and keep it. Google's course recommends using terms consistently and defining new or unfamiliar terms.

Define technical terms and abbreviations the first time you use them, unless you're sure every reader knows them:

```text
The API gateway (the server that receives every request and forwards it to the right service)
checks the access token first.
```

GOV.UK makes the same point: specialist terms are acceptable if you explain what they mean the first time.

## Rule 6: Write for a global audience

Many of your readers, and possibly you, are reading in a second or third language. Machine translation is common too. Microsoft's style guide gives practical tips for global writing, including:

- **Keep sentences short and simple**, using subject, verb, object order.
- **Keep small words like "the", "that" and "who".** "Make sure **that** the file exists" is easier to parse than "Make sure the file exists" for some readers and translation tools.
- **Avoid idioms and culture-specific phrases.** "Ballpark figure", "hit the ground running" and "piece of cake" confuse non-native readers. Say "rough estimate", "start working immediately" and "easy".
- **Use one word for one concept**, every time.

```text
Before: Let's touch base EOD to circle back on the ballpark for the migration.
After:  Let's talk at 17:00 today about the rough time estimate for the migration.
```

> [!NOTE]
> Writing in English as a second language is an advantage here: native speakers often use idioms without noticing. Simple, literal English is exactly what international teams need.

## Example: a full rewrite

Original message to a team lead:

```text
Hi, so regarding the thing we talked about, I've been doing some investigation and it seems
like there are some issues with the way the images are being processed which might be causing
the uploads to fail sometimes, so it would probably be good if someone could maybe take a look
at it when there is time, I'm not sure how urgent it is but users have been complaining.
```

Rewritten:

```text
Photo uploads fail for about 1 in 10 users, and support has received 14 complaints this week.

Cause: the image resizer runs out of memory on photos larger than 10 MB.
Proposed fix: resize large photos in smaller pieces (about 1 day of work).

Can I start on this tomorrow, or should it wait until after the release?
```

What changed: the impact comes first with numbers, the cause and fix are short and active, and it ends with a clear question the lead can answer in one word.

## Try it

Rewrite each sentence using the rules from this lesson. Model answers follow.

1. "It has been decided by the team that the meeting will be moved to a later date."
2. "There are a number of issues that need to be looked at in the codebase."
3. "Please make sure to touch base with the client ASAP about the ballpark costs."

Model answers:

1. "The team moved the meeting to Thursday 10:00." (Active, and specific about when. If you don't know the new date, say so.)
2. "Three functions in orders.py have no tests, and two use a deprecated API." (Specific; replace "There are".)
3. "Please call the client today about the rough cost estimate." (No idioms or unexplained abbreviations; specific time.)

## Summary

- Put the main point first in every message and paragraph.
- Write short sentences with one idea each; split sentences over about 25 words; use lists for steps and items.
- Prefer the active voice so readers know who does what.
- Choose specific words and numbers over vague ones.
- Use one term per idea and define terms the first time.
- For a global audience, keep sentences simple, keep words like "the" and "that", and avoid idioms.

## Key terms

- **Plain English:** Clear, direct writing that the intended reader understands the first time.
- **Active voice:** A sentence where the subject performs the action ("The server reads the file").
- **Passive voice:** A sentence where the subject receives the action ("The file is read").
- **Idiom:** A phrase whose meaning isn't clear from its words, such as "piece of cake".
- **Jargon:** Specialist words the reader may not know; explain them or replace them.
