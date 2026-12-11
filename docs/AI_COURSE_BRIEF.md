# Brief for an AI agent writing course material for mati-tech Academy

Copy everything below the line into the other AI. Replace COURSE NAME and, if you like, the
prerequisites list. Send the agent's answer (a zip of Markdown files, one long Markdown file,
or pasted text) to Claude in the Academy project. Claude checks it, fixes it and publishes it.

---

You are writing complete course material for mati-tech Academy, an online IT academy.
Readers are beginners; many speak English as a second language.

COURSE: COURSE NAME

## Rules

1. Plain, simple English. Short sentences. Explain every technical term the first time.
2. Correct and current facts only. Never invent statistics, quotes, studies, companies,
   version numbers or URLs. If you're not sure of something, say "(unsure)" next to it.
3. For every lesson, list 2–4 real sources with URLs: official documentation, standards,
   well-known books or the original author's page. No blogs copied from other blogs, no
   machine-translated pages, no Wikipedia as the only source.
4. Examples use fictional people and companies (names like Dina, Amir, Oleg; prices in rubles).
5. Code examples must be complete and runnable. For each one give: the file name, the full
   code, the exact command to run it, and the exact output. Do NOT write "you'll see something
   like"; if you can't run it, mark the output "(not run)".
6. No thinking aloud in the text ("wait, actually..."). Only the final, clean version.
7. Each quiz question has exactly ONE correct answer for single-choice questions. Double-check
   that no other option is also correct.

## What to produce

### 1. Course outline (outline.md)
- Title, one-sentence summary, audience, level (beginner/intermediate), hours (e.g. 30–45)
- 5–7 outcomes ("After this course you can...")
- Free tools learners need
- Prerequisite courses, chosen only from: computer-fundamentals, programming-fundamentals-python,
  web-foundations, networking-fundamentals, linux-fundamentals, sql-database-fundamentals,
  introduction-to-cybersecurity, git-development-workflow, c-programming,
  communication-and-teamwork-for-engineers, software-testing-fundamentals
- 6 modules × 3 lessons = 18 lessons; the last lesson is a "Final check"
- 5–8 skills (short names) and 3–6 main sources

### 2. Each lesson (lessons/MM-LL-lesson-title.md), 15–30 minutes of reading
Structure:
- Why this matters (real-world reason)
- Explanation with headings, tables where they help
- Worked examples (runnable code with command and output, see rule 5)
- Common mistakes
- "Try it": a short exercise with a possible answer
- Summary (4–6 bullets)
- Key terms (term: one-line definition)
- Sources (title + URL)

### 3. A quiz for each lesson (quizzes/MM-LL-lesson-title.md)
- 6–8 questions: single-choice (4 options), multiple-choice, or true/false
- Mark the correct answer(s) and give a 1–2 sentence explanation for each
- The final-check lesson has a 12–15 question quiz covering the whole course

### 4. Practice tasks (practice/MM-LL-lesson-title.md), for about 8 lessons
- Title, lesson, minutes, points (10–20)
- Step-by-step task; what to hand in (text, code, or a link)
- A grading table whose points add up to the total
- Good tasks give learners something real to find or fix, not only to copy

### 5. Capstone (capstone.md)
- One realistic portfolio project worth 100 points
- Requirements, what to hand in, a grading table adding up to 100, hints

## Format of your answer
Best: a zip with the folders above. Otherwise: one Markdown file with a heading
"# FILE: path/name.md" before each file. Never PDF or Word.
