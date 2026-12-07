# Course content format (for authors and AI models)

This guide explains exactly how to write lessons, quizzes and homework for **mati-tech Academy** so they can be imported automatically. It's written for people and for AI models (DeepSeek, ChatGPT, Claude, Gemini). The finished **Computer Fundamentals** course in `curriculum/content/computer-fundamentals/` follows it and is the reference example.

Contents:
1. How it works
2. Folder layout
3. Lesson file
4. Quiz file
5. Practice task and capstone
6. Skills
7. Content rules
8. Checking your files
9. Prompts for AI models

---

## 1. How it works

1. Each course has an **outline** in `curriculum/courses/<course-slug>.json`. It lists the modules and, for each lesson, its title, objectives and minutes. The outline is the plan; the content files fill it in.
2. You write the content files in `curriculum/content/<course-slug>/`.
3. `python -m app.curriculum validate` checks every file and lists every problem.
4. When the app starts (or you run `python -m app.curriculum import`), the files are loaded into the Academy:
   - each lesson becomes blocks: objectives, text, callouts, code, videos, key-term flashcards, sources, the quiz and the homework;
   - **lessons always arrive as unpublished drafts**: students can't see them;
   - the course owner reviews them in the app and publishes them.
5. Re-importing is safe. A course is only rebuilt while it's still "Planned" or "Outline", has no students and hasn't been edited in the app since the last import.

---

## 2. Folder layout

```text
curriculum/
  courses/<course-slug>.json              the outline (already exists for the 8 starter courses)
  skills.json                             every skill, defined once (section 6)
  content/<course-slug>/
    skills.json                           list of skill slugs this course teaches
    lessons/MM-LL-<lesson-slug>.md        one file per lesson
    quizzes/MM-LL-<lesson-slug>.json      the lesson's quiz (same name as the lesson)
    practice/MM-LL-<lesson-slug>.md       the lesson's homework or lab (optional)
    capstone.md                           the final project (optional, recommended)
```

File names:
- `MM` is the module number and `LL` the lesson's position in that module, both **two digits**, counted from 01 in outline order.
- `<lesson-slug>` is the lesson title in lowercase, with words joined by hyphens: "Counting in binary" → `counting-in-binary`.
- Example: module 2, lesson 2 → `lessons/02-02-counting-in-binary.md`, `quizzes/02-02-counting-in-binary.json`, `practice/02-02-counting-in-binary.md`.

---

## 3. Lesson file

A lesson is a Markdown file that starts with a YAML header between two `---` lines.

### Header

```yaml
---
title: Counting in binary            # required, up to 150 characters
module: 2                            # required, must match MM in the file name
position: 2                          # required, must match LL in the file name
minutes: 20                          # estimated time, 1–600
preview: false                       # true = visitors can read it without enrolling (use for lesson 1)
objectives:                          # required, at least one; start each with a verb
  - Convert small numbers from binary to decimal
  - Convert small numbers from decimal to binary
skills: [data-representation]        # skill slugs from curriculum/skills.json
sources:                             # required, at least one, every URL starts with https://
  - title: "CS50x 2026, Lecture 0 notes"
    url: https://cs50.harvard.edu/x/notes/0/
---
```

Put any header value that contains a colon (`:`) in quotation marks, including titles and objectives: `title: "Inside the box: CPU, memory, storage"`.

### Body

Use these sections, in this order. Headings start with `##` (never `#`; the page already has the title).

```markdown
## Why this matters
One or two short paragraphs: why a beginner should care, linked to something they know.

## <The main idea, named for the topic>
The explanation. Use ## and ### headings, short paragraphs, lists, tables and examples.

## Example
A worked, concrete example from start to finish.

## Try it
A small task the learner can do now, with the expected result or answers.

## Summary
- Three to five bullet points.

## Key terms
- **Term:** One-line definition.
- **Another term:** One-line definition.
```

### What you can use in the body

| You write | It becomes |
| --- | --- |
| Paragraphs, `**bold**`, `*italic*`, `` `code` ``, `[link](https://…)` | Text |
| `## Heading`, `### Subheading` | Headings |
| `- item` or `1. item` | Lists |
| `\| a \| b \|` tables with a `\| --- \| --- \|` line under the header row | Tables |
| A fenced code block with a language: ```` ```python ```` … ```` ``` ```` | A code block students can copy |
| `> [!NOTE]`, `> [!TIP]` or `> [!WARNING]` on its own line, followed by `> ` lines | A note, tip or warning box |
| A YouTube, Vimeo or RuTube link alone on its own line | An embedded video |
| The `## Key terms` list in the form `- **Term:** definition` | Flashcards |

Callout example:

```markdown
> [!WARNING]
> Files deleted from the command line usually skip the Recycle Bin.
```

Not allowed: raw HTML tags (`<div>`, `<br>`, `<script>`…), images embedded in the text, and `#` level-one headings. The validator rejects raw HTML.

The importer adds the objectives at the top of the lesson and the sources at the bottom automatically. Don't repeat them in the body.

---

## 4. Quiz file

`quizzes/MM-LL-<lesson-slug>.json`. 5–8 questions for a normal lesson, 10–15 for a final check (minimum 3, maximum 40).

```json
{
  "title": "Check yourself: binary",
  "pass_mark": 70,
  "max_attempts": 0,
  "questions": [
    {"type": "single", "prompt": "What is decimal 9 in binary?",
     "options": ["1001", "1010", "111", "1100"], "correct": 0,
     "explanation": "8 fits (1 left), 4 no, 2 no, 1 yes: 1001."},

    {"type": "multiple", "prompt": "Which of these use lossy compression?",
     "options": ["JPEG photo", "ZIP archive", "MP3 song", "PNG image"], "correct": [0, 2],
     "explanation": "JPEG and MP3 discard details to save space. ZIP and PNG are lossless."},

    {"type": "truefalse", "prompt": "In binary, each place is worth twice the place to its right.",
     "correct": true,
     "explanation": "Binary place values are 1, 2, 4, 8, 16…"},

    {"type": "short", "prompt": "What is binary 101 in decimal?",
     "correct": ["5", "five"],
     "explanation": "4 + 0 + 1 = 5."}
  ]
}
```

| Field | Rule |
| --- | --- |
| `type` | Only `single`, `multiple`, `truefalse` or `short` |
| `options` | 2–12 options for `single` and `multiple`; **leave it out** for `truefalse` and `short` |
| `correct` | `single`: the index of the right option, **counting from 0**. `multiple`: a list of indexes. `truefalse`: `true` or `false`. `short`: a list of accepted answers (matching ignores upper/lower case and extra spaces) |
| `prompt` | The question. Markdown works, including code blocks; in JSON write each line break as `\n` |
| `explanation` | Required for every question: why the answer is right |
| `points` | Optional, default 1 |
| `pass_mark` | Percentage needed to pass, default 70 |
| `max_attempts` | 0 = unlimited (default) |

Good questions test the lesson's **objectives**, not trivia. Wrong options must be believable. No "all of the above" or "none of the above".

---

## 5. Practice task and capstone

`practice/MM-LL-<lesson-slug>.md` becomes homework at the end of that lesson. `capstone.md` becomes a final project lesson at the end of the course.

```markdown
---
title: Inspect your own computer
kind: homework          # homework | lab | exercise | capstone
submit: text            # text | file | link, or a list such as [text, file]
points: 10              # 1–100; a capstone is usually 100
minutes: 20
---

## Task
Numbered steps the learner can follow alone.

## What to hand in
Exactly what to submit.

## How it's graded

| Criterion | Points |
| --- | --- |
| Processor, RAM, storage and operating system are all listed | 4 |
| The explanation is correct | 4 |
| The explanation is in your own words | 2 |

## Hints
Optional.
```

The points in the grading table must add up to `points`. Labs must work on a normal laptop with free tools; name the tool. Never ask learners to send passwords or personal data.

---

## 6. Skills

`curriculum/skills.json` defines every skill once:

```json
[
  {"slug": "data-representation", "name": "How data is represented", "school": "digital-computer-foundations",
   "description": "Explains bits and bytes, converts units and small binary numbers, and describes how media becomes numbers.",
   "evidence": "Converts numbers between decimal and binary and estimates the size of an image or a sound file."}
]
```

- `slug`: lowercase words joined by hyphens, unique.
- `school`: one of the 50 school slugs in `curriculum/divisions.json` (for example `programming-languages`, `web-engineering`, `operating-systems`, `networking-telecommunications`, `database-systems`, `cybersecurity`, `software-delivery-engineering-tools`).
- `content/<course>/skills.json` is a list of the slugs the course teaches: `["data-representation", "file-management"]`.
- A lesson's `skills:` may only use slugs defined in `curriculum/skills.json`.
- Students earn a skill by completing every published lesson tagged with it in one course, so tag lessons honestly: only the skills the lesson really practises.
- Learning paths (`curriculum/paths.json`) are described in the README under "Learning paths, skills and prerequisites".

---

## 7. Content rules

1. **Original writing.** Never copy text from books, courses, articles or PDFs. A short quote (under 25 words) is fine if it's in quotation marks and credited.
2. **Every lesson has sources.** Prefer official documentation (python.org, MDN, Microsoft Learn, Apple Support, the PostgreSQL docs, git-scm.com, IETF RFCs, NIST, CISA, OWASP), then well-known open material (CS50, Wikipedia for general background).
3. **Only real links.** Cite only pages you have actually opened, or know for certain exist. If you're not sure of an exact page, cite the documentation's main page and write `TODO-VERIFY: <what to check>` in the text. The validator reports every TODO-VERIFY.
4. **Current information.** Use current versions (Python 3.12+, Windows 11, current macOS, current Git). No deprecated commands or advice.
5. **Nothing invented.** No made-up statistics, quotes, companies, prices or salaries.
6. **Beginner-friendly.** Short sentences, define every term the first time, one concrete example per idea, instructions for Windows, macOS and Linux where they differ.
7. **Code that runs.** Every code example must run exactly as written. Say which language and version it's for.
8. **Safety.** Security exercises only on the learner's own machine, a local virtual machine or a legal practice target. Never ask for real passwords, card numbers or personal data. Example scam messages use fictional companies and `.example` addresses.
9. **English**, simple enough to translate into Russian later.

---

## 8. Checking your files

From the repository folder:

```bash
python -m app.curriculum validate
```

Good output:

```text
OK: 50 divisions, 1409 topics, 8 course records
  computer-fundamentals: 15 lessons, 15 quizzes, 7 practice tasks, capstone
```

Problems are listed with the file name and the exact field, for example:

```text
content/web-foundations/quizzes/01-02-html-basics.json: questions.3: 'correct' must be the index of one option (0 = first)
content/web-foundations/lessons/02-01-css-selectors.md: raw HTML is not allowed (<br>); use Markdown
```

Warnings (like "no quiz" or "has TODO-VERIFY notes") don't stop the import, but should be fixed before publishing.

To test the whole import on your computer: `python run.py --demo`, log in as the admin, open the course from Explore, and read the lessons.

### Updating a course that is already published

Once a course has been published or edited in the app, the import leaves it alone, so nobody's work in the app is overwritten. To load new files into such a course **once**, while **nobody is enrolled** in it:

```bash
python -m app.curriculum hash git-development-workflow
```

Put the printed hash in `curriculum/reimport.json`, for example `{"git-development-workflow": "fc374cc9bf9fece1"}`, commit and deploy. On the next start, that course alone is rebuilt from the files: it keeps its status, and its lessons arrive as drafts to review and publish in Teach. The request only matches that exact version of the files, so it does nothing on later deploys; remove the entry whenever convenient. Courses with enrolled learners are never rebuilt.

---

## 9. Prompts for AI models

Work **one lesson per message**. Long requests ("write the whole course") produce shallow, inconsistent lessons and broken formats.

### Step 1: start the chat

Paste this once at the beginning of a new chat, then paste or attach **this whole guide** and **one finished example lesson** (for example `lessons/02-02-counting-in-binary.md` with its quiz and practice files) and the **course outline JSON**:

```text
You are writing course content for mati-tech Academy, an online school that teaches technology from scratch to complete beginners.

I am giving you:
1. CONTENT_FORMAT.md, the exact file format and rules. Follow it strictly; the files are imported automatically and anything that breaks the format is rejected.
2. One finished example lesson with its quiz and practice task. Match its depth, tone and structure.
3. The course outline JSON. Each lesson's title, objectives and minutes come from it.

Rules that matter most:
- Write original explanations. Don't copy from any source.
- Only cite URLs you are certain exist. If unsure, cite the official documentation's main page and add "TODO-VERIFY: <what to check>" in the text.
- No invented facts, numbers or quotes.
- Code must run as written.
- If you can browse the web, open every page before you cite it. If you can't, write "TODO-VERIFY" next to any fact or link you aren't sure about.
- Output each file in its own code block, with the file path as a heading above it, and nothing else.
- At the end, everything will be returned as one zip in the layout described in "What to send back" (section 9).

Reply "Ready" and wait for my first lesson request.
```

### Step 2: one lesson at a time

```text
Write lesson MM-LL of the course <course-slug>:
- Title: <copy from the outline>
- Module <M>, position <L>, <minutes> minutes
- Objectives: <copy from the outline>
- Skills: <skill slugs>
- Previous lesson covered: <one line>, next lesson will cover: <one line>

Produce three files:
1. lessons/MM-LL-<lesson-slug>.md
2. quizzes/MM-LL-<lesson-slug>.json  (6 questions, mixed types, each with an explanation)
3. practice/MM-LL-<lesson-slug>.md  (only if the lesson has a hands-on skill to practise)

Check before answering: every objective is covered; header fields match the file name; quiz "correct" indexes count from 0; grading points add up to "points"; no raw HTML.
```

### Step 3: the final check and the capstone

```text
Write the final lesson of <course-slug> ("<title>", module <M>, position <L>): a short review of every module, five key ideas to remember, and a final quiz of 12–15 questions covering all modules.

Then write capstone.md: a real, small project that uses most of the course outcomes (copy the outcomes from the outline), kind: capstone, points: 100, with a grading table that adds up to 100 and clear "What to hand in" instructions.
```

### Step 4: skills

```text
List the skills this course teaches, as JSON entries for curriculum/skills.json (slug, name, school, description, evidence) and the course's own skills.json (a list of slugs). 6–10 skills. The school must be one of: <paste the school slugs you need>.
```

### Step 5: fix validation errors

```text
The validator reported these problems. Fix only what's listed and output the corrected files in full:
<paste the validator output>
```

### What to send back

Return **one zip file** named after the course, with exactly this layout:

```text
<course-slug>.zip
  <course-slug>/
    lessons/MM-LL-<lesson-slug>.md       every lesson in the outline
    quizzes/MM-LL-<lesson-slug>.json     one quiz per lesson
    practice/MM-LL-<lesson-slug>.md      homework, labs and exercises
    capstone.md                          the final project
    skills.json                          list of the skill slugs this course teaches
    new-skills.json                      definitions of skills that aren't in skills.json yet (section 6 format)
    NOTES.md                             every TODO-VERIFY with its file name, changes to the outline, open questions
```

### Before you hand the files over

- Read every lesson yourself. The AI's draft is a draft.
- Open every source link and replace any that don't work.
- If you can, run `python -m app.curriculum validate` until it says OK.
- Send the zip to Claude to check and import, or put the folder in `curriculum/content/<course-slug>/` yourself (and add the new skills to `curriculum/skills.json`).
