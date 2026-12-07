# Phase 0 audit — mati-tech Academy vs. the master blueprint

Date: 2026-11-30. Baseline commit: `c1cd234`. Baseline tests: `tests/smoke_test.py` passes on SQLite locally and on SQLite + PostgreSQL 16 in GitHub Actions, including the reconnect test.

## 1. What exists

| Area | Inventory |
| --- | --- |
| Backend | Starlette app (`app/main.py`), small router framework (`app/http.py`), SQLite/PostgreSQL layer with an append-only migration list (`app/db.py`), course-role permissions (`app/perm.py`), 6 feature modules, 64 API routes |
| Database | 17 tables: users, subjects, courses, course_staff, enrollments, sections, lessons, blocks, quizzes, questions, quiz_attempts, assignments, submissions, lesson_progress, announcements, comments, files (+ schema_version). 2 migrations run in production |
| Roles | Platform: admin, teacher, student. Per course: owner, teacher, assistant, enrolled student. Every write is checked on the server |
| Authoring | Courses → sections → lessons → blocks; reorder, duplicate, publish, free preview; autosave |
| Blocks (11) | text, callout, code, video, image, file, link, flashcards, quiz, assignment (homework), divider |
| Assessment | Quizzes (single, multiple, true/false, short answer; pass mark, attempts, time limit, shuffle, answer reveal); homework with text/link/files, late flag, return for revision, grading |
| Learner | Enrollment, lesson completion, progress, dashboard, my grades, lesson Q&A, announcements |
| Frontend | Plain JavaScript modules, hash router (`#/...`), block registry with renderer + editor per type, 9 page modules, metro-line progress design |
| Ops | Render web service (Frankfurt, free), Neon PostgreSQL (Frankfurt), uploads stored in PostgreSQL, CI gates deploys |

## 2. Gaps against the blueprint

| Blueprint section | Status | Notes |
| --- | --- | --- |
| §4 Taxonomy (division → subject → course) | Missing | Only flat `subjects` exist |
| §5 50-division curriculum map | Missing | |
| §4.2 Catalogue search and filters | Missing | Catalogue lists published courses, subject filter only |
| §7 Course metadata (slug, outcomes, audience, tools, duration, language, version, tags, sources) | Missing | Courses have title, summary, description, level, status |
| §7 Statuses planned / outline / draft / review / published / retired | Partial | Has draft, published, archived |
| §19 Idempotent catalogue import | Missing | Only `app/seed.py` demo data |
| §6 Learning paths, §10 skills and competencies | Done (Phase 2) | All 75 blueprint paths + Start in tech, 49 skills, path pages with search and areas, follow and progress, skills earned from lessons. Not yet: certification mapping, milestones and badges per path |
| §7 Prerequisites | Done (Phase 2) | Cycle checks in the import and in the teacher's editor; shown to students as a recommendation |
| §8 Content validation, review, versioning | Missing | Phase 3 |
| §7 Expanded block registry (heading, table, math, poll, glossary, references, exercises…) | Partial | 11 of ~27 types |
| §10 Question banks, rubrics, projects, matching/ordering/fill-in questions | Missing | Phase 5 |
| §11 Labs | Missing | Phase 6; must run outside the app process |
| §13 Audit log, analytics, review queue | Missing | Phase 7 |
| §15 Certificates | Missing | Phase 9 |
| §21 Security: rate limiting, password reset, server-side session revocation, server-side quiz timer | Done | Email reset needs SMTP settings |
| SEO for public pages | Missing | Hash routes; public pages should be server-rendered later |

## 3. Risks found during the audit

- Logout only deletes the cookie; a copied session token stays valid until expiry or a password change.
- No rate limit on login or sign-up.
- Quiz time limits are enforced in the browser only.
- Uploads live in PostgreSQL (20 MB per file, Neon free plan about 0.5 GB). Fine now; move to object storage before heavy use (§23).
- Personal data of Russian students is stored in Frankfurt (Russia's 152-ФЗ). This needs a legal decision before enrolling Russian students.

## 4. Phased plan

1. **Phase 1 (this change):** divisions taxonomy, extended course metadata and statuses, the 50 divisions as data, outline records for the 8 starter courses, idempotent import, catalogue search and filters, division pages, course detail with outcomes, teacher editing of the new fields, tests.
2. **Phase 2 (done):** skills, prerequisites with cycle checks, all 75 blueprint pathway records (plus an orientation path), path pages with search and areas, progress. Not-yet-built courses appear as 'Coming soon' steps.
3. **Phase 3:** content validation, review state, versioning, expanded block registry.
4. **Security hardening (can run in parallel):** rate limits, session revocation, server-side quiz timer, password reset by email.
5. **Phase 4–5:** player polish, bookmarks, question banks, rubrics, projects, skill evidence.
6. **Seed stage C (done):** author the 8 starter courses in full (real lessons, quizzes, labs, capstones). Next courses are chosen by how many career paths need them; the first is C Programming (needed by 8 paths).
7. **Phases 6–10:** labs, admin analytics and audit log, AI tutor, community and certificates, production hardening.

## 5. Rollback strategy

- Migrations are additive (`ALTER TABLE ... ADD COLUMN`, new tables); old migrations are never edited.
- Render keeps previous deploys; a bad deploy can be rolled back from the dashboard.
- Neon keeps 6 hours of point-in-time history on the free plan; take a manual branch or dump before risky migrations.
- The catalogue import never deletes anything and skips courses a teacher has edited.
