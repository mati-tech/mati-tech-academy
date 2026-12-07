"""Dashboards, gradebooks and course announcements."""
from __future__ import annotations

from pydantic import BaseModel, Field

from ..db import loads, now
from ..http import Ctx, Router, forbidden, not_found
from ..perm import STAFF, course_role, require_learner, require_staff
from .courses import progress_for

r = Router()


def _next_lesson(ctx: Ctx, course_id: int, user_id: int) -> dict | None:
    return ctx.db.one(
        "SELECT l.id, l.title FROM lessons l JOIN sections s ON s.id = l.section_id "
        "WHERE l.course_id = ? AND l.status = 'published' AND l.id NOT IN "
        "(SELECT lesson_id FROM lesson_progress WHERE user_id = ?) "
        "ORDER BY s.position, s.id, l.position, l.id LIMIT 1", course_id, user_id)


@r.get("/api/dashboard", auth="user")
def dashboard(ctx: Ctx):
    courses = ctx.db.all(
        "SELECT c.id, c.title, c.subject_id FROM courses c JOIN enrollments e ON e.course_id = c.id "
        "WHERE e.user_id = ? AND c.status IN ('published', 'retired') ORDER BY e.enrolled_at DESC", ctx.uid)
    ids = [c["id"] for c in courses]
    for c in courses:
        c["subject"] = ctx.db.one("SELECT name, color FROM subjects WHERE id = ?", c["subject_id"]) if c["subject_id"] else None
        c["progress"] = progress_for(ctx, c["id"], ctx.uid)
        c["next_lesson"] = _next_lesson(ctx, c["id"], ctx.uid)

    deadlines, feedback, news = [], [], []
    if ids:
        marks = ",".join("?" for _ in ids)
        # homework not yet handed in (or sent back for revision), soonest first
        for a in ctx.db.all(
                f"SELECT a.id, a.title, a.due_at, a.course_id, c.title AS course FROM assignments a "
                f"JOIN courses c ON c.id = a.course_id WHERE a.course_id IN ({marks}) ORDER BY a.due_at", *ids):
            sub = ctx.db.one("SELECT status FROM submissions WHERE assignment_id = ? AND user_id = ?", a["id"], ctx.uid)
            if sub and sub["status"] != "returned":
                continue
            lesson = ctx.db.one("SELECT b.lesson_id FROM blocks b WHERE b.type = 'assignment' AND b.data LIKE ?",
                                f'%"assignment_id": {a["id"]}}}%')
            published = lesson and ctx.db.one("SELECT 1 AS x FROM lessons WHERE id = ? AND status = 'published'", lesson["lesson_id"])
            if not published:
                continue
            a["lesson_id"] = lesson["lesson_id"]
            a["returned"] = bool(sub)
            deadlines.append(a)
        deadlines.sort(key=lambda a: (a["due_at"] is None, a["due_at"] or ""))
        feedback = ctx.db.all(
            "SELECT s.id, s.grade, s.status, s.feedback, s.graded_at, a.title, a.max_points, c.title AS course "
            "FROM submissions s JOIN assignments a ON a.id = s.assignment_id JOIN courses c ON c.id = a.course_id "
            "WHERE s.user_id = ? AND s.status IN ('graded', 'returned') ORDER BY s.graded_at DESC LIMIT 5", ctx.uid)
        news = ctx.db.all(
            f"SELECT n.id, n.title, n.body, n.created_at, c.title AS course, u.name AS author FROM announcements n "
            f"JOIN courses c ON c.id = n.course_id LEFT JOIN users u ON u.id = n.author_id "
            f"WHERE n.course_id IN ({marks}) ORDER BY n.created_at DESC LIMIT 5", *ids)
    done_total = ctx.db.value("SELECT COUNT(*) AS n FROM lesson_progress WHERE user_id = ?", ctx.uid)
    quizzes_passed = ctx.db.value("SELECT COUNT(DISTINCT quiz_id) AS n FROM quiz_attempts WHERE user_id = ? AND passed = 1", ctx.uid)
    from .paths import my_paths, my_skills
    skills = my_skills(ctx)
    return {"courses": courses, "deadlines": deadlines[:6], "feedback": feedback, "announcements": news,
            "paths": my_paths(ctx), "skills": skills,
            "stats": {"lessons_done": done_total, "quizzes_passed": quizzes_passed, "skills_earned": skills["earned_count"]}}


@r.get("/api/teach/queue", auth="teacher")
def queue(ctx: Ctx):
    if ctx.is_admin:
        course_filter, args = "", []
    else:
        course_filter = "AND a.course_id IN (SELECT course_id FROM course_staff WHERE user_id = ?)"
        args = [ctx.uid]
    rows = ctx.db.all(
        f"SELECT s.id, s.submitted_at, s.assignment_id, u.name AS student, a.title, a.due_at, c.title AS course, c.id AS course_id "
        f"FROM submissions s JOIN assignments a ON a.id = s.assignment_id JOIN courses c ON c.id = a.course_id "
        f"JOIN users u ON u.id = s.user_id WHERE s.status = 'submitted' {course_filter} ORDER BY s.submitted_at LIMIT 100", *args)
    return {"queue": rows}


def _course_items(ctx: Ctx, course_id: int) -> tuple[list, list]:
    """Quizzes and assignments in reading order, with the lesson they sit in."""
    blocks = ctx.db.all(
        "SELECT b.type, b.data, l.id AS lesson_id, l.title AS lesson FROM blocks b JOIN lessons l ON l.id = b.lesson_id "
        "JOIN sections s ON s.id = l.section_id WHERE l.course_id = ? AND b.type IN ('quiz', 'assignment') "
        "ORDER BY s.position, l.position, b.position", course_id)
    quizzes, assignments = [], []
    for b in blocks:
        d = loads(b["data"], {})
        if b["type"] == "quiz" and d.get("quiz_id"):
            q = ctx.db.one("SELECT id, title, pass_percent FROM quizzes WHERE id = ?", d["quiz_id"])
            if q:
                quizzes.append(dict(q, lesson=b["lesson"], lesson_id=b["lesson_id"]))
        if b["type"] == "assignment" and d.get("assignment_id"):
            a = ctx.db.one("SELECT id, title, max_points, due_at FROM assignments WHERE id = ?", d["assignment_id"])
            if a:
                assignments.append(dict(a, lesson=b["lesson"], lesson_id=b["lesson_id"]))
    return quizzes, assignments


def _grades_row(ctx: Ctx, user_id: int, quizzes: list, assignments: list) -> dict:
    qcells = []
    for q in quizzes:
        best = ctx.db.one("SELECT MAX(score) AS score, MAX(max_score) AS max_score, MAX(passed) AS passed, COUNT(*) AS n "
                          "FROM quiz_attempts WHERE quiz_id = ? AND user_id = ? AND submitted_at IS NOT NULL", q["id"], user_id)
        qcells.append(None if not best or not best["n"] else {
            "percent": round(100 * best["score"] / best["max_score"]) if best["max_score"] else 0,
            "passed": bool(best["passed"]), "attempts": best["n"]})
    acells = []
    for a in assignments:
        s = ctx.db.one("SELECT id, status, grade FROM submissions WHERE assignment_id = ? AND user_id = ?", a["id"], user_id)
        acells.append(s)
    return {"quizzes": qcells, "assignments": acells}


@r.get("/api/courses/{id:int}/gradebook", auth="user")
def gradebook(ctx: Ctx):
    cid = ctx.params["id"]
    require_staff(ctx, cid)
    quizzes, assignments = _course_items(ctx, cid)
    students = ctx.db.all("SELECT u.id, u.name, u.email FROM enrollments e JOIN users u ON u.id = e.user_id "
                          "WHERE e.course_id = ? ORDER BY u.name", cid)
    rows = [dict(student=s, progress=progress_for(ctx, cid, s["id"]), **_grades_row(ctx, s["id"], quizzes, assignments))
            for s in students]
    return {"quizzes": quizzes, "assignments": assignments, "rows": rows}


@r.get("/api/courses/{id:int}/my-grades", auth="user")
def my_grades(ctx: Ctx):
    cid = ctx.params["id"]
    require_learner(ctx, cid)
    quizzes, assignments = _course_items(ctx, cid)
    row = _grades_row(ctx, ctx.uid, quizzes, assignments)
    return {"quizzes": quizzes, "assignments": assignments, "row": row, "progress": progress_for(ctx, cid, ctx.uid)}


# ---- announcements -------------------------------------------------------------

class AnnouncementIn(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    body: str = Field("", max_length=10_000)


@r.get("/api/courses/{id:int}/announcements", auth="user")
def list_announcements(ctx: Ctx):
    cid = ctx.params["id"]
    require_learner(ctx, cid)
    rows = ctx.db.all("SELECT n.*, u.name AS author FROM announcements n LEFT JOIN users u ON u.id = n.author_id "
                      "WHERE n.course_id = ? ORDER BY n.created_at DESC", cid)
    return {"announcements": rows, "can_post": course_role(ctx, cid) in STAFF}


@r.post("/api/courses/{id:int}/announcements", auth="user")
def post_announcement(ctx: Ctx):
    cid = ctx.params["id"]
    require_staff(ctx, cid)
    data = ctx.parse(AnnouncementIn)
    ctx.db.insert("announcements", course_id=cid, author_id=ctx.uid, title=data.title.strip(), body=data.body.strip(),
                  created_at=now())
    return list_announcements(ctx)


@r.delete("/api/announcements/{id:int}", auth="user")
def delete_announcement(ctx: Ctx):
    n = ctx.db.one("SELECT * FROM announcements WHERE id = ?", ctx.params["id"]) or not_found("This announcement")
    if course_role(ctx, n["course_id"]) not in STAFF:
        forbidden()
    ctx.db.run("DELETE FROM announcements WHERE id = ?", n["id"])
