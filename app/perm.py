"""Who may do what inside a course.

Course roles, strongest first:
  admin      platform admin, can do everything everywhere
  owner      created the course; edits it and manages its teaching team
  teacher    edits content, grades
  assistant  grades and answers questions, cannot change content
  student    enrolled; sees published lessons
"""
from __future__ import annotations

from .db import now
from .http import Ctx, forbidden, not_found

EDITORS = ("admin", "owner", "teacher")
STAFF = ("admin", "owner", "teacher", "assistant")


def course_role(ctx: Ctx, course_id: int) -> str | None:
    if not ctx.user:
        return None
    if ctx.is_admin:
        return "admin"
    r = ctx.db.one("SELECT role FROM course_staff WHERE course_id = ? AND user_id = ?", course_id, ctx.uid)
    if r:
        return r["role"]
    if ctx.db.one("SELECT 1 AS x FROM enrollments WHERE course_id = ? AND user_id = ?", course_id, ctx.uid):
        return "student"
    return None


def get_course(ctx: Ctx, course_id: int) -> dict:
    c = ctx.db.one("SELECT * FROM courses WHERE id = ?", course_id)
    return c or not_found("This course")


def require_editor(ctx: Ctx, course_id: int) -> str:
    """Allow only the course's editors. Every caller is about to change the course, so this
    also records the edit; the curriculum import then leaves the course's lessons alone."""
    role = course_role(ctx, course_id)
    if role not in EDITORS:
        forbidden("Only the course's teachers can change it.")
    ctx.db.run("UPDATE courses SET updated_at = ? WHERE id = ?", now(), course_id)
    return role


def require_staff(ctx: Ctx, course_id: int) -> str:
    role = course_role(ctx, course_id)
    if role not in STAFF:
        forbidden("Only the course's teaching team can see this.")
    return role


def require_learner(ctx: Ctx, course_id: int) -> str:
    """Enrolled students and staff."""
    role = course_role(ctx, course_id)
    if role is None:
        forbidden("Enroll in this course to see it.")
    return role


def lesson_course(ctx: Ctx, lesson_id: int) -> dict:
    row = ctx.db.one("SELECT * FROM lessons WHERE id = ?", lesson_id)
    return row or not_found("This lesson")


def can_view_lesson(ctx: Ctx, lesson: dict) -> bool:
    role = course_role(ctx, lesson["course_id"])
    if role in STAFF:
        return True
    course = ctx.db.one("SELECT status FROM courses WHERE id = ?", lesson["course_id"])
    if not course or lesson["status"] != "published":
        return False
    if course["status"] == "retired":          # retired: enrolled students keep access, nobody new
        return role == "student"
    if course["status"] != "published":
        return False
    return role == "student" or bool(lesson["is_preview"])
