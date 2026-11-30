"""Demo content so you can click around right away.   python -m app.seed

Creates (only if there are no courses yet):
  teacher@demo.local / demo-teacher-1     a teacher who owns the demo courses
  student@demo.local / demo-student-1     a student enrolled in "Python from zero"
Delete these accounts (Team page → turn off) before going live.
"""
from __future__ import annotations

from .db import db, dumps, now
from .security import hash_password

SUBJECTS = [
    ("Programming", "Python, algorithms and how software works.", "#D6232F"),
    ("Web development", "HTML, CSS, JavaScript and backends.", "#2DA44E"),
    ("Mobile apps", "Flutter and Kotlin apps for Android and iOS.", "#1C64D9"),
    ("Data and AI", "Data analysis and machine learning.", "#F08A24"),
    ("Career", "CVs, interviews and your first tech job.", "#8E44AD"),
]

INTRO_MD = """## Why Python?

Python reads almost like English, so you can focus on **ideas** instead of punctuation.
It runs websites, bots, data analysis and machine-learning models — the same things
we build in the mati-tech studio.

In this course you will:

- install Python and write your first program
- store data in variables and lists
- make decisions with `if` and repeat work with loops
- build a small project you can show on GitHub
"""

VARS_MD = """## Variables are labelled boxes

A variable stores a value under a name, so you can use it later.

```
name = "Aziza"
age = 19
```

Python works out the **type** for you: `name` holds text (a *string*), `age` holds a whole number (an *integer*).

### Rules for names

1. Use letters, digits and `_`
2. Don't start with a digit
3. Pick names that explain the value: `price`, not `p`
"""


def _block(c, lesson_id: int, pos: int, type_: str, data: dict) -> None:
    c.insert("blocks", lesson_id=lesson_id, type=type_, data=dumps(data), position=pos)


def seed_demo() -> None:
    db.migrate()
    with db.connect() as c:
        if c.value("SELECT COUNT(*) AS n FROM courses"):
            print("Demo skipped: courses already exist.")
            return
        t = now()
        teacher = c.one("SELECT id FROM users WHERE email = 'teacher@demo.local'")
        tid = teacher["id"] if teacher else c.insert(
            "users", email="teacher@demo.local", name="Mati (demo teacher)", role="teacher",
            bio="Software engineer and founder of mati-tech.", password_hash=hash_password("demo-teacher-1"), created_at=t)
        student = c.one("SELECT id FROM users WHERE email = 'student@demo.local'")
        sid_user = student["id"] if student else c.insert(
            "users", email="student@demo.local", name="Demo Student", role="student",
            password_hash=hash_password("demo-student-1"), created_at=t)

        subj = {}
        for i, (name, desc, color) in enumerate(SUBJECTS):
            subj[name] = c.insert("subjects", name=name, description=desc, color=color, position=i)

        # ---- Python from zero ------------------------------------------------
        py = c.insert("courses", slug="python-from-zero", subject_id=subj["Programming"], title="Python from zero",
                      summary="Your first programming language, from installing Python to a small project on GitHub.",
                      description="For complete beginners. No experience needed — just a laptop and an hour a day.",
                      level="beginner", status="published", created_by=tid, created_at=t, updated_at=t)
        c.run("INSERT INTO course_staff (course_id, user_id, role) VALUES (?, ?, 'owner')", py, tid)
        c.run("INSERT INTO enrollments (course_id, user_id, enrolled_at) VALUES (?, ?, ?)", py, sid_user, t)

        s1 = c.insert("sections", course_id=py, title="Getting started", position=0)
        s2 = c.insert("sections", course_id=py, title="Working with data", position=1)

        l1 = c.insert("lessons", course_id=py, section_id=s1, title="Welcome to the course", position=0,
                      status="published", is_preview=1, minutes=8, updated_at=t)
        _block(c, l1, 0, "text", {"md": INTRO_MD})
        _block(c, l1, 1, "callout", {"style": "tip", "md": "Study a little every day. **30 focused minutes** beat a 4-hour weekend session."})
        _block(c, l1, 2, "video", {"url": "https://www.youtube.com/watch?v=x7X9w_GIm1s", "caption": "Python in 100 seconds"})

        l2 = c.insert("lessons", course_id=py, section_id=s1, title="Your first program", position=1,
                      status="published", minutes=15, updated_at=t)
        _block(c, l2, 0, "text", {"md": "## Hello, world\n\nOpen a terminal, type `python`, and run the line below. "
                                         "The `print` function shows text on the screen."})
        _block(c, l2, 1, "code", {"language": "python", "code": 'print("Hello, world!")\nprint("My name is", "Aziza")',
                                  "caption": "Try changing the name and run it again."})
        _block(c, l2, 2, "link", {"url": "https://www.python.org/downloads/", "title": "Download Python",
                                  "note": "Pick the latest version. On Windows, tick “Add Python to PATH”."})

        l3 = c.insert("lessons", course_id=py, section_id=s2, title="Variables and types", position=0,
                      status="published", minutes=20, updated_at=t)
        _block(c, l3, 0, "text", {"md": VARS_MD})
        _block(c, l3, 1, "flashcards", {"cards": [
            {"front": "string", "back": "Text, written in quotes: \"hello\""},
            {"front": "integer", "back": "A whole number: 42"},
            {"front": "float", "back": "A number with a decimal point: 3.14"},
            {"front": "boolean", "back": "True or False"},
        ]})
        quiz = c.insert("quizzes", course_id=py, title="Variables check", description="Three quick questions. You need 70% to pass.",
                        pass_percent=70, max_attempts=0, show_answers=1)
        c.insert("questions", quiz_id=quiz, type="single", prompt="Which line creates a variable that holds text?",
                 options=dumps(['age = 19', 'name = "Aziza"', 'print(name)']), answer=dumps(1),
                 explanation="Text goes in quotes, so `name = \"Aziza\"` stores a string.", points=1, position=0)
        c.insert("questions", quiz_id=quiz, type="truefalse", prompt="A variable name can start with a digit, like `2name`.",
                 options="[]", answer=dumps(False), explanation="Names must start with a letter or `_`.", points=1, position=1)
        c.insert("questions", quiz_id=quiz, type="multiple", prompt="Which of these are numbers in Python?",
                 options=dumps(["42", "3.14", '"7"', "True"]), answer=dumps([0, 1]),
                 explanation='`"7"` is text because of the quotes. `True` is a boolean.', points=2, position=2)
        _block(c, l3, 2, "quiz", {"quiz_id": quiz})

        l4 = c.insert("lessons", course_id=py, section_id=s2, title="Homework: a tiny calculator", position=1,
                      status="published", minutes=40, updated_at=t)
        _block(c, l4, 0, "text", {"md": "Time to build something. Write a program that asks for two numbers and prints their sum, "
                                         "difference and product."})
        asg = c.insert("assignments", course_id=py, title="Tiny calculator",
                       instructions="1. Use `input()` to read two numbers\n2. Convert them with `float()`\n"
                                    "3. Print the sum, difference and product\n\nHand in your code as text, a file, or a GitHub link.",
                       due_at=None, max_points=10)
        _block(c, l4, 1, "assignment", {"assignment_id": asg})

        c.insert("announcements", course_id=py, author_id=tid, title="Welcome to the first cohort!",
                 body="Live code-along every Wednesday at 19:00. Bring your questions.", created_at=t)

        # ---- Web basics ---------------------------------------------------------
        web = c.insert("courses", slug="web-basics-html-css", subject_id=subj["Web development"], title="Web basics: HTML and CSS",
                       summary="Build and publish your first web page.", level="beginner", status="published",
                       created_by=tid, created_at=t, updated_at=t)
        c.run("INSERT INTO course_staff (course_id, user_id, role) VALUES (?, ?, 'owner')", web, tid)
        ws = c.insert("sections", course_id=web, title="Your first page", position=0)
        wl = c.insert("lessons", course_id=web, section_id=ws, title="How a web page works", position=0,
                      status="published", is_preview=1, minutes=12, updated_at=t)
        _block(c, wl, 0, "text", {"md": "Every page is a text file of **HTML** (what is on the page) styled by **CSS** (how it looks)."})
        wl2 = c.insert("lessons", course_id=web, section_id=ws, title="Tags and structure", position=1,
                       status="published", minutes=20, updated_at=t)
        _block(c, wl2, 0, "code", {"language": "html", "code": "<h1>Hello</h1>\n<p>My first page.</p>", "caption": ""})

        # ---- a draft, to show the editor ----------------------------------------
        fl = c.insert("courses", slug="mobile-apps-flutter", subject_id=subj["Mobile apps"], title="Mobile apps with Flutter",
                      summary="One code base for Android and iOS.", level="intermediate", status="draft",
                      created_by=tid, created_at=t, updated_at=t)
        c.run("INSERT INTO course_staff (course_id, user_id, role) VALUES (?, ?, 'owner')", fl, tid)
        fs = c.insert("sections", course_id=fl, title="Setup", position=0)
        c.insert("lessons", course_id=fl, section_id=fs, title="Install Flutter", position=0, updated_at=t)
    print("Demo loaded: teacher@demo.local / demo-teacher-1, student@demo.local / demo-student-1")


if __name__ == "__main__":
    seed_demo()
