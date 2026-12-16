# mati-tech Academy

> **AI agents:** start with [`agent.md`](agent.md): the phase plan, progress, infrastructure, workflow and the work log you must update after every task.

The Academy's own learning platform. Teachers build courses from blocks; students learn, take quizzes, hand in homework and get feedback.

Every course is a metro line and every lesson a station. Students see how far along the line they are; each subject gets its own line color.

## Start it (2 minutes)

```bash
pip install -r requirements.txt
python run.py --demo
```

Open http://localhost:8000. The first start creates an admin account and prints its password in the terminal (or set `ADMIN_EMAIL` / `ADMIN_PASSWORD` in `.env`).

`--demo` adds sample courses plus two accounts so you can try both sides:

| Account | Password | What to try |
| --- | --- | --- |
| teacher@demo.local | demo-teacher-1 | Teach → Python from zero → edit a lesson |
| student@demo.local | demo-student-1 | My learning → continue the course, take the quiz |

Turn the demo accounts off on the Team page before you go live.

## Who can do what

| Role | Can |
| --- | --- |
| Admin (you) | Everything. Add people, make someone a teacher, manage subjects |
| Teacher | Create courses; edit lessons, quizzes and homework; grade |
| Assistant (per course) | Grade homework and answer questions, but not change lessons |
| Student | Enroll, learn, take quizzes, hand in homework, ask questions |

To hire a teacher: **Team → Add a person → Teacher**. Then, in the course, **Teachers → Add a teacher** with their email.

## How teaching works

1. **Teach → New course.** It starts as a draft with one section and one lesson.
2. **Lessons tab:** add sections and lessons, reorder them, move lessons between sections, duplicate or delete them. Click a lesson to edit it.
3. **Lesson editor:** click *Add a block* anywhere to insert text, a callout, code, a video, an image, a file, a link, flashcards, a quiz, homework or a divider. Move blocks up and down, delete them. Changes save by themselves.
4. **Quiz block → Edit questions:** one correct answer, several correct answers, true/false or short text. Set the pass mark, number of attempts, a time limit and whether to show the answers.
5. **Homework block:** write the instructions, set a due date and points, and choose whether students write an answer, attach files or add a link.
6. Publish each lesson (toggle), then **Publish course**. Mark a lesson as *Free preview* so visitors can try it before enrolling.
7. **Teach** shows the homework waiting for you. Grade it, or *Ask to revise* to send it back.
8. **Gradebook** shows every student's quiz scores and homework grades. **Announcements** appear on students' dashboards.

## Schools and the course catalogue

The Academy is organised into **50 schools** (divisions), from Digital & Computer Foundations to Professional Skills. Students browse them at **Explore** (search, filter by school, level and availability) and **Explore → Browse by school**.

Every course has a status:

| Status | Who sees it | Students can enrol |
| --- | --- | --- |
| Planned | Everyone, as "In preparation" | No |
| Outline | Everyone; the lesson titles are shown | No |
| Draft | Course staff only | No |
| Review | Course staff only | No |
| Published (Open) | Everyone | Yes |
| Retired | Hidden from the catalogue; enrolled students keep access | No |

Teachers set the status, school, level, language, estimated hours, outcomes, audience, tools and topics on the course's **Details** tab.

### The curriculum files

The catalogue lives in `curriculum/` as plain JSON, so it can be reviewed in pull requests:

```
curriculum/
  divisions.json            the 50 schools and their topics (built by tools/blueprint_to_divisions.py)
  division_summaries.json   one-line summary per school
  courses/<slug>.json       one course record: outcomes, audience, tools, prerequisites, sources, modules and lesson titles
  skills.json               every skill, defined once
  paths.json                learning paths: courses in order toward a goal (see below)
  content/<slug>/           the full course: lessons (Markdown), quizzes (JSON), homework, capstone
```

**Writing lessons:** `docs/CONTENT_FORMAT.md` is the exact format, with ready-to-paste prompts for AI models (DeepSeek, ChatGPT, Claude). `curriculum/content/computer-fundamentals/` is the finished example: 15 lessons, 15 quizzes, 7 homework tasks and a capstone. Imported lessons are always drafts; review them in the app, then use **Publish course** (it offers to publish the lessons too).

```bash
python -m app.curriculum validate          # check every file; lists all problems at once
python -m app.curriculum import            # load into the database (also runs on every start)
python -m app.curriculum import --force    # overwrite courses and schools a teacher edited
```

The import is safe to run any number of times:
- It matches schools and courses by slug and skips anything whose file hasn't changed.
- It can only create courses as **Planned** or **Outline**. Publishing is always a person's decision.
- Once a teacher edits a course or school in the app, the import leaves it alone unless you pass `--force`.
- Lessons are rebuilt only while a course is Planned/Outline, has no students and hasn't been edited in the app since the last import. Any edit by a teacher (lessons, blocks, quizzes, homework) protects the course.
- It never deletes anything.

A course without a `content/` folder is imported as an outline (lesson titles and objectives only).

Set `CATALOG_AUTO_IMPORT=false` to stop the import from running on start.

## Learning paths, skills and prerequisites

**Paths** (menu: **Paths**) put courses in order for a goal. There are 76: the 75 career paths from the blueprint (section 6), grouped into 12 areas with search, plus *Start in tech* for complete beginners. Each path is drawn as one metro line, and every course on it is a station. A step is either a course in the catalogue or a course that isn't built yet, shown as *Coming soon*. Students can **follow** a path: it then appears on **My learning** with its percentage and the next course to take. Progress comes from lesson completion; the only thing stored is which paths a student follows.

```json
{"slug": "data-analyst", "title": "Data analyst", "summary": "...", "level": "beginner",
 "roles": ["Junior data analyst"], "outcomes": ["Query and summarise data with SQL"],
 "steps": [
   {"course": "computer-fundamentals"},
   {"course": "sql-database-fundamentals"},
   {"course": "programming-fundamentals-python", "optional": true, "note": "Why this step matters."},
   {"title": "Data analysis with pandas", "division": "data-science-analytics", "note": "Coming soon."}
 ]}
```

Optional fields: `area` (group on the Paths page), `entry` (entry requirements), `related` (other path slugs), `featured` (shown on the home page), `audience`, `description`.

`validate` checks that every course exists, that each step is either a course or a title, that a course's prerequisites come before it in the path and that related paths exist. A path removed from the file is retired (hidden), never deleted. Planned courses use the same title in every path that needs them, so the "Coming soon" titles double as the list of courses to build next.

**Skills** are defined in `skills.json` and attached to courses (`content/<slug>/skills.json`) and lessons (the `skills:` line in each lesson header). A student **earns** a skill by completing every published lesson tagged with it in a course. Skills show on the course page (*Skills you'll build*), the path page and the student's dashboard. The import only adds skill links and never removes them.

**Prerequisites** are courses a student should finish first. They come from the course record (`prerequisites`) or the teacher's **Details** tab (*Courses to take first*). Saving a list that would make a loop (A needs B, B needs A) is refused with the loop spelled out. Students see the list as *Take these first*, ticked when finished. If they enrol without finishing them they get a recommendation, not a block.

## Architecture

```
run.py                 start the server
app/
  main.py              app setup, security headers, first admin
  config.py            settings from environment / .env
  db.py                SQLite or PostgreSQL with the same SQL; migrations list
  schema.sql           all tables
  http.py              Router + Ctx: the tiny framework every module uses
  perm.py              course roles: admin, owner, teacher, assistant, student
  blocks.py            BLOCK REGISTRY: lesson block types and their data models
  seed.py              demo content
  curriculum.py        curriculum schema, validation and the idempotent import
  content.py           lesson/quiz/homework files → lesson blocks
  migrations/          SQL migrations from 003 on
  modules/             one file per feature
    auth.py            sign up, log in, profile, team management
    catalog.py         schools (divisions) and catalogue search
    courses.py         subjects, courses, outline, teaching team, enrollment
    lessons.py         lessons, blocks, completion, lesson questions
    assessments.py     quizzes, attempts, homework, submissions, grading
    progress.py        dashboards, gradebook, announcements
    files.py           uploads (course materials and private homework files)
web/                   the front end; plain JavaScript modules, no build step
  js/app.js            shell and router
  js/blocks/           block renderers and editors (registry.js), quiz runner, homework
  js/pages/            one file per screen
tests/smoke_test.py    end-to-end API check (standard library only)
tests/test_curriculum.py  catalogue validation and import tests (pytest)
docs/AUDIT.md          platform audit and the phased plan
```

**Add a new lesson block type** (for example "poll" or "code exercise"):
1. In `app/blocks.py`, add a Pydantic model and a `register(BlockType(...))` line.
2. In `web/js/blocks/registry.js`, add `render` (what students see) and `edit` (the teacher's form).

Adding, ordering, duplicating and deleting already work for every type.

**Add a new feature:** create `app/modules/yourfeature.py` with `r = Router()` and handlers, add it to `app/modules/__init__.py`, then add a page in `web/js/pages/` and a route in `web/js/app.js`.

**Change the database:** add a file in `app/migrations/` and append it to `MIGRATIONS` in `app/db.py`. Only add tables and columns. Never edit an old one; it runs once per database.

## Deploy on Render

The repo has a `render.yaml` Blueprint for the web service. The database is a free [Neon](https://neon.tech) PostgreSQL project (Render allows one free database per account, and Neon's free plan doesn't expire). Paste Neon's connection string as `DATABASE_URL`.

1. On Render: **New → Blueprint**, pick this repo.
2. On first start the app creates `admin@mati-tech.info` with a random password and prints it in the service's **Logs**. Log in and change it on your Profile page.
3. Wait for the deploy, then open the `.onrender.com` address.
4. To use your domain: service **Settings → Custom Domains → education.mati-tech.info**, then add the CNAME record Render shows at your domain registrar.

What the Blueprint sets up, and why:
- `DATABASE_URL`: the Neon connection string. Render wipes a service's disk on every deploy, so SQLite would lose everything.
- `FILE_STORAGE=db`: uploaded files are stored in PostgreSQL for the same reason (free services can't have a disk).
- `SECRET_KEY` generated by Render, so logins survive redeploys. `COOKIE_SECURE=true` because Render serves HTTPS.
- Health check on `/api/meta`.

Things to know about the free plan:
- The service sleeps after 15 minutes without visitors; the next visit takes about a minute to wake it. Switch the service to a paid plan when students start using it daily.
- Neon's free plan holds 0.5 GB and pauses the database when idle; the first request after a pause takes a moment longer.
- With files in the database, keep `MAX_UPLOAD_MB` modest and ask students to share big projects as GitHub links.

**Other hosts:** `docker build -t academy . && docker run -p 8000:8000 -v academy-data:/data --env-file .env academy`. On a VPS with a real disk you can use `FILE_STORAGE=disk`.

## Themes

Light and dark themes. By default the site follows the device's setting; the sun/moon button in the top bar switches between light and dark, and **Profile → Appearance** offers Light, Dark or Same as device. The choice is saved in the browser. Colors are CSS variables in `web/css/app.css` (`:root` for light, `[data-theme="dark"]` for dark); `web/js/theme-init.js` applies a saved choice before the page draws.

## Security

- **Logins are server-side sessions.** The cookie holds a random token and the database stores only its SHA-256 hash. Logging out, changing your password, a password reset, or the admin turning an account off ends sessions on the server immediately. Everyone sees and can end their other sessions on the Profile page.
- **Failed logins are limited:** 10 per account and 30 per address in 15 minutes, with the same answer for a wrong password and an unknown email. Sign-ups, reset requests and wrong reset links are limited too.
- **Password reset:** "Forgot your password?" on the login page sends a single-use link valid for 2 hours when email is configured (`SMTP_*` and `PUBLIC_URL`, see `.env.example`). Without email, the admin makes the same kind of link with **Reset link** on the Team page and sends it privately.
- **Quiz time limits are enforced by the server:** answers that arrive more than a minute after the limit score zero, an expired attempt can't be reopened, and the countdown uses the server's clock.

## Test

Every push runs `.github/workflows/tests.yml` on GitHub: the full API test against SQLite and against PostgreSQL, plus a syntax check of the front end. Render deploys only after these checks pass (`autoDeployTrigger: checksPass`).

To run it yourself:

```bash
python run.py --demo --port 8765        # on a fresh data folder
python tests/smoke_test.py http://127.0.0.1:8765 <admin-password>
```

It walks through building a course, enrolling, taking a quiz, handing in homework, grading, team permissions, the catalogue search, schools and course statuses.

```bash
pip install pytest
python -m pytest tests/test_curriculum.py -q
```

## Not built yet

Email notifications (other than password resets), payments, certificates, live-class scheduling and a code runner inside lessons. Each fits as a new module or block type.
