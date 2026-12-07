"""Subjects, courses, the course outline (sections + lessons), teaching team and enrollment."""
from __future__ import annotations

import re
from typing import Literal, Optional

from pydantic import BaseModel, Field

from ..curriculum import ENROLLABLE, PUBLIC_STATUSES, Level, Status, slugify
from ..db import dumps, loads, now
from ..http import Ctx, Router, bad, forbidden, not_found
from ..perm import STAFF, course_role, get_course, require_editor, require_staff

r = Router()
HEX = re.compile(r"^#[0-9A-Fa-f]{6}$")


# ---- subjects ---------------------------------------------------------------

class SubjectIn(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=80)
    description: Optional[str] = Field(None, max_length=500)
    color: Optional[str] = None
    position: Optional[int] = None


@r.get("/api/subjects")
def list_subjects(ctx: Ctx):
    rows = ctx.db.all("SELECT * FROM subjects ORDER BY position, name")
    for s in rows:
        s["courses"] = ctx.db.value("SELECT COUNT(*) AS n FROM courses WHERE subject_id = ? AND status = 'published'", s["id"])
    return {"subjects": rows}


@r.post("/api/subjects", auth="admin")
def create_subject(ctx: Ctx):
    data = ctx.fields(SubjectIn)
    if not data.get("name"):
        bad("Give the subject a name.")
    color = data.get("color") or "#1C64D9"
    if not HEX.match(color):
        bad("Color must look like #1C64D9.")
    sid = ctx.db.insert("subjects", name=data["name"].strip(), description=data.get("description") or "",
                        color=color, position=ctx.db.value("SELECT COUNT(*) AS n FROM subjects"))
    return ctx.db.one("SELECT * FROM subjects WHERE id = ?", sid)


@r.patch("/api/subjects/{id:int}", auth="admin")
def edit_subject(ctx: Ctx):
    sid = ctx.params["id"]
    ctx.db.one("SELECT id FROM subjects WHERE id = ?", sid) or not_found("This subject")
    data = ctx.fields(SubjectIn)
    if "color" in data and data["color"] and not HEX.match(data["color"]):
        bad("Color must look like #1C64D9.")
    ctx.db.update("subjects", sid, **{k: v for k, v in data.items() if v is not None})
    return ctx.db.one("SELECT * FROM subjects WHERE id = ?", sid)


@r.delete("/api/subjects/{id:int}", auth="admin")
def delete_subject(ctx: Ctx):
    ctx.db.run("UPDATE courses SET subject_id = NULL WHERE subject_id = ?", ctx.params["id"])
    ctx.db.run("DELETE FROM subjects WHERE id = ?", ctx.params["id"])


# ---- courses ------------------------------------------------------------------

class CourseIn(BaseModel):
    publish_lessons: Optional[bool] = None   # with status=published: publish every draft lesson too
    title: Optional[str] = Field(None, min_length=1, max_length=150)
    slug: Optional[str] = Field(None, pattern=r"^[a-z0-9]+(?:-[a-z0-9]+)*$", max_length=80)
    summary: Optional[str] = Field(None, max_length=300)
    description: Optional[str] = Field(None, max_length=20_000)
    level: Optional[Level] = None
    status: Optional[Status] = None
    subject_id: Optional[int] = None
    division_id: Optional[int] = None
    language: Optional[str] = Field(None, min_length=2, max_length=10)
    duration_min_hours: Optional[int] = Field(None, ge=0, le=2000)
    duration_max_hours: Optional[int] = Field(None, ge=0, le=2000)
    audience: Optional[str] = Field(None, max_length=500)
    outcomes: Optional[list[str]] = Field(None, max_length=20)
    tools: Optional[list[str]] = Field(None, max_length=30)
    tags: Optional[list[str]] = Field(None, max_length=20)
    prerequisites: Optional[list[str]] = Field(None, max_length=10)   # course slugs that should come first


JSON_LISTS = ("outcomes", "tools")


def unique_slug(ctx: Ctx, base: str, exclude_id: int = 0) -> str:
    slug, n = base, 2
    while ctx.db.one("SELECT id FROM courses WHERE slug = ? AND id != ?", slug, exclude_id):
        slug, n = f"{base}-{n}", n + 1
    return slug


def set_tags(ctx: Ctx, course_id: int, tags: list[str]) -> None:
    ctx.db.run("DELETE FROM course_tags WHERE course_id = ?", course_id)
    for t in sorted({t.strip().lower()[:60] for t in tags if t.strip()}):
        ctx.db.run("INSERT INTO course_tags (course_id, tag) VALUES (?, ?)", course_id, t)


def _course_card(ctx: Ctx, c: dict) -> dict:
    c = dict(c)
    for k in ("outcomes", "tools", "sources", "prerequisite_slugs"):
        if k in c:
            c[k] = loads(c[k], [])
    subj = ctx.db.one("SELECT id, name, color FROM subjects WHERE id = ?", c["subject_id"]) if c["subject_id"] else None
    c["subject"] = subj
    c["division"] = ctx.db.one("SELECT id, slug, number, name FROM divisions WHERE id = ?", c["division_id"]) if c.get("division_id") else None
    c["tags"] = [x["tag"] for x in ctx.db.all("SELECT tag FROM course_tags WHERE course_id = ? ORDER BY tag", c["id"])]
    c["outline_only"] = c["status"] in ("planned", "outline")
    c["enrollable"] = c["status"] in ENROLLABLE
    # Outline courses count their planned lessons; open courses count published ones.
    lesson_filter = "" if c["outline_only"] else " AND status = 'published'"
    c["lessons"] = ctx.db.value(f"SELECT COUNT(*) AS n FROM lessons WHERE course_id = ?{lesson_filter}", c["id"])
    c["minutes"] = ctx.db.value(f"SELECT COALESCE(SUM(minutes), 0) AS n FROM lessons WHERE course_id = ?{lesson_filter}", c["id"])
    c["students"] = ctx.db.value("SELECT COUNT(*) AS n FROM enrollments WHERE course_id = ?", c["id"])
    c["teachers"] = ctx.db.all(
        "SELECT u.id, u.name, s.role FROM course_staff s JOIN users u ON u.id = s.user_id "
        "WHERE s.course_id = ? ORDER BY CASE s.role WHEN 'owner' THEN 0 WHEN 'teacher' THEN 1 ELSE 2 END, u.name", c["id"])
    return c


course_card = _course_card


def progress_for(ctx: Ctx, course_id: int, user_id: int) -> dict:
    total = ctx.db.value("SELECT COUNT(*) AS n FROM lessons WHERE course_id = ? AND status = 'published'", course_id) or 0
    done = ctx.db.value(
        "SELECT COUNT(*) AS n FROM lesson_progress p JOIN lessons l ON l.id = p.lesson_id "
        "WHERE p.user_id = ? AND l.course_id = ? AND l.status = 'published'", user_id, course_id) or 0
    return {"done": done, "total": total, "percent": round(100 * done / total) if total else 0}


@r.get("/api/courses")
def list_courses(ctx: Ctx):
    mode = ctx.query.get("mode", "catalog")
    if mode == "teaching":
        if not ctx.user:
            return {"courses": []}
        if ctx.is_admin:
            rows = ctx.db.all("SELECT * FROM courses ORDER BY updated_at DESC")
        else:
            rows = ctx.db.all("SELECT c.* FROM courses c JOIN course_staff s ON s.course_id = c.id "
                              "WHERE s.user_id = ? ORDER BY c.updated_at DESC", ctx.uid)
        out = []
        for c in rows:
            card = _course_card(ctx, c)
            card["my_role"] = course_role(ctx, c["id"])
            card["to_grade"] = ctx.db.value(
                "SELECT COUNT(*) AS n FROM submissions s JOIN assignments a ON a.id = s.assignment_id "
                "WHERE a.course_id = ? AND s.status = 'submitted'", c["id"])
            out.append(card)
        return {"courses": out}
    if mode == "learning":
        if not ctx.user:
            return {"courses": []}
        rows = ctx.db.all("SELECT c.* FROM courses c JOIN enrollments e ON e.course_id = c.id "
                          "WHERE e.user_id = ? ORDER BY e.enrolled_at DESC", ctx.uid)
        return {"courses": [dict(_course_card(ctx, c), progress=progress_for(ctx, c["id"], ctx.uid)) for c in rows]}
    sql = "SELECT * FROM courses WHERE status = 'published'"
    args = []
    if ctx.query.get("subject"):
        sql += " AND subject_id = ?"
        args.append(int(ctx.query["subject"]))
    rows = ctx.db.all(sql + " ORDER BY created_at DESC", *args)
    return {"courses": [_course_card(ctx, c) for c in rows]}


@r.post("/api/courses", auth="teacher")
def create_course(ctx: Ctx):
    data = ctx.fields(CourseIn)
    if not data.get("title"):
        bad("Give the course a title.")
    t = now()
    cid = ctx.db.insert("courses", title=data["title"].strip(), summary=data.get("summary") or "",
                        description=data.get("description") or "", level=data.get("level") or "beginner",
                        subject_id=data.get("subject_id"), division_id=data.get("division_id"), status="draft",
                        slug=unique_slug(ctx, slugify(data["title"])), created_by=ctx.uid, created_at=t, updated_at=t)
    ctx.db.run("INSERT INTO course_staff (course_id, user_id, role) VALUES (?, ?, 'owner')", cid, ctx.uid)
    sec = ctx.db.insert("sections", course_id=cid, title="Getting started", position=0)
    ctx.db.insert("lessons", course_id=cid, section_id=sec, title="Welcome", position=0, updated_at=t)
    return {"id": cid}


@r.get("/api/courses/{id:int}")
def course_detail(ctx: Ctx):
    cid = ctx.params["id"]
    c = get_course(ctx, cid)
    role = course_role(ctx, cid)
    staff = role in STAFF
    visible = c["status"] in PUBLIC_STATUSES or staff or (c["status"] == "retired" and role == "student")
    if not visible:
        not_found("This course")
    card = _course_card(ctx, c)
    card["my_role"] = role
    from .paths import course_paths, course_prerequisites, course_skills
    card["prerequisites"] = course_prerequisites(ctx, card.get("prerequisite_slugs") or [])
    card["skills"] = course_skills(ctx, cid)
    card["paths"] = course_paths(ctx, c["slug"])
    done_ids = set()
    if ctx.user:
        done_ids = {r["lesson_id"] for r in ctx.db.all(
            "SELECT p.lesson_id FROM lesson_progress p JOIN lessons l ON l.id = p.lesson_id "
            "WHERE p.user_id = ? AND l.course_id = ?", ctx.uid, cid)}
    sections = ctx.db.all("SELECT id, title, position FROM sections WHERE course_id = ? ORDER BY position, id", cid)
    for s in sections:
        lessons = ctx.db.all("SELECT id, title, status, is_preview, minutes, position FROM lessons "
                             "WHERE section_id = ? ORDER BY position, id", s["id"])
        if not staff and not card["outline_only"]:
            lessons = [l for l in lessons if l["status"] == "published"]
        for l in lessons:
            l["done"] = l["id"] in done_ids
            kinds = {b["type"] for b in ctx.db.all("SELECT type FROM blocks WHERE lesson_id = ?", l["id"])}
            l["has_quiz"] = "quiz" in kinds
            l["has_assignment"] = "assignment" in kinds
        s["lessons"] = lessons
    card["sections"] = sections
    if role == "student":
        card["progress"] = progress_for(ctx, cid, ctx.uid)
    return card


@r.patch("/api/courses/{id:int}", auth="user")
def edit_course(ctx: Ctx):
    cid = ctx.params["id"]
    get_course(ctx, cid)
    require_editor(ctx, cid)
    data = ctx.fields(CourseIn)
    if "title" in data and not data["title"]:
        bad("The course needs a title.")
    if "slug" in data:
        if not data["slug"]:
            data.pop("slug")
        elif ctx.db.one("SELECT id FROM courses WHERE slug = ? AND id != ?", data["slug"], cid):
            bad("Another course already uses this web address (slug).")
    if data.get("division_id") and not ctx.db.one("SELECT id FROM divisions WHERE id = ?", data["division_id"]):
        bad("That school doesn't exist.")
    lo, hi = data.get("duration_min_hours"), data.get("duration_max_hours")
    if lo is not None and hi is not None and hi < lo:
        bad("The longest estimate must be at least the shortest.")
    if data.pop("publish_lessons", None) and data.get("status") == "published":
        ctx.db.run("UPDATE lessons SET status = 'published', updated_at = ? WHERE course_id = ?", now(), cid)
    if "tags" in data:
        set_tags(ctx, cid, data.pop("tags") or [])
    if "prerequisites" in data:
        from .paths import check_prerequisites
        current = ctx.db.one("SELECT slug FROM courses WHERE id = ?", cid)
        data["prerequisite_slugs"] = dumps(check_prerequisites(ctx, cid, data.get("slug") or current["slug"],
                                                                data.pop("prerequisites") or []))
    for k in JSON_LISTS:
        if k in data:
            data[k] = dumps([x.strip() for x in (data[k] or []) if x and x.strip()])
    data["updated_at"] = now()
    data["managed"] = 0   # edited in the app: the catalogue import won't overwrite it
    ctx.db.update("courses", cid, **data)
    return course_detail(ctx)


@r.delete("/api/courses/{id:int}", auth="user")
def delete_course(ctx: Ctx):
    cid = ctx.params["id"]
    get_course(ctx, cid)
    if course_role(ctx, cid) not in ("admin", "owner"):
        forbidden("Only the course owner or an admin can delete a course.")
    ctx.db.run("DELETE FROM courses WHERE id = ?", cid)


# ---- enrollment -----------------------------------------------------------------

@r.post("/api/courses/{id:int}/enroll", auth="user")
def enroll(ctx: Ctx):
    cid = ctx.params["id"]
    c = get_course(ctx, cid)
    if c["status"] not in ENROLLABLE:
        bad("This course isn't open for enrollment yet. It's in the catalogue so you can see what's coming.")
    if not ctx.db.one("SELECT 1 AS x FROM enrollments WHERE course_id = ? AND user_id = ?", cid, ctx.uid):
        ctx.db.run("INSERT INTO enrollments (course_id, user_id, enrolled_at) VALUES (?, ?, ?)", cid, ctx.uid, now())
    return {"ok": True}


@r.delete("/api/courses/{id:int}/enroll", auth="user")
def unenroll(ctx: Ctx):
    ctx.db.run("DELETE FROM enrollments WHERE course_id = ? AND user_id = ?", ctx.params["id"], ctx.uid)


@r.get("/api/courses/{id:int}/students", auth="user")
def students(ctx: Ctx):
    cid = ctx.params["id"]
    require_staff(ctx, cid)
    rows = ctx.db.all("SELECT u.id, u.name, u.email, e.enrolled_at FROM enrollments e JOIN users u ON u.id = e.user_id "
                      "WHERE e.course_id = ? ORDER BY u.name", cid)
    for s in rows:
        s["progress"] = progress_for(ctx, cid, s["id"])
        s["last_active"] = ctx.db.value(
            "SELECT MAX(p.completed_at) AS t FROM lesson_progress p JOIN lessons l ON l.id = p.lesson_id "
            "WHERE p.user_id = ? AND l.course_id = ?", s["id"], cid)
    return {"students": rows}


# ---- teaching team -------------------------------------------------------------

class StaffIn(BaseModel):
    email: str
    role: Literal["teacher", "assistant"] = "teacher"


@r.post("/api/courses/{id:int}/staff", auth="user")
def add_staff(ctx: Ctx):
    cid = ctx.params["id"]
    get_course(ctx, cid)
    if course_role(ctx, cid) not in ("admin", "owner"):
        forbidden("Only the course owner or an admin can change the teaching team.")
    data = ctx.parse(StaffIn)
    u = ctx.db.one("SELECT * FROM users WHERE email = ?", data.email.strip().lower())
    if not u:
        bad("No account uses this email. Ask the admin to create it on the Team page first.")
    if u["role"] == "student":
        ctx.db.update("users", u["id"], role="teacher")
    ctx.db.run("DELETE FROM course_staff WHERE course_id = ? AND user_id = ? AND role != 'owner'", cid, u["id"])
    if not ctx.db.one("SELECT 1 AS x FROM course_staff WHERE course_id = ? AND user_id = ?", cid, u["id"]):
        ctx.db.run("INSERT INTO course_staff (course_id, user_id, role) VALUES (?, ?, ?)", cid, u["id"], data.role)
    return course_detail(ctx)


@r.delete("/api/courses/{id:int}/staff/{user_id:int}", auth="user")
def remove_staff(ctx: Ctx):
    cid = ctx.params["id"]
    if course_role(ctx, cid) not in ("admin", "owner"):
        forbidden("Only the course owner or an admin can change the teaching team.")
    ctx.db.run("DELETE FROM course_staff WHERE course_id = ? AND user_id = ? AND role != 'owner'", cid, ctx.params["user_id"])
    return course_detail(ctx)


# ---- outline: sections and order -------------------------------------------------

class SectionIn(BaseModel):
    title: str = Field(min_length=1, max_length=150)


class OrderIn(BaseModel):
    sections: list[dict]   # [{"id": 1, "lessons": [3, 4]}, ...]


@r.post("/api/courses/{id:int}/sections", auth="user")
def add_section(ctx: Ctx):
    cid = ctx.params["id"]
    require_editor(ctx, cid)
    data = ctx.parse(SectionIn)
    sid = ctx.db.insert("sections", course_id=cid, title=data.title.strip(),
                        position=ctx.db.next_position("sections", "course_id", cid))
    ctx.db.update("courses", cid, updated_at=now())
    return ctx.db.one("SELECT * FROM sections WHERE id = ?", sid)


@r.patch("/api/sections/{id:int}", auth="user")
def edit_section(ctx: Ctx):
    s = ctx.db.one("SELECT * FROM sections WHERE id = ?", ctx.params["id"]) or not_found("This section")
    require_editor(ctx, s["course_id"])
    ctx.db.update("sections", s["id"], title=ctx.parse(SectionIn).title.strip())
    return ctx.db.one("SELECT * FROM sections WHERE id = ?", s["id"])


@r.delete("/api/sections/{id:int}", auth="user")
def delete_section(ctx: Ctx):
    s = ctx.db.one("SELECT * FROM sections WHERE id = ?", ctx.params["id"]) or not_found("This section")
    require_editor(ctx, s["course_id"])
    from .lessons import delete_lesson_records
    for l in ctx.db.all("SELECT id FROM lessons WHERE section_id = ?", s["id"]):
        delete_lesson_records(ctx, l["id"])
    ctx.db.run("DELETE FROM sections WHERE id = ?", s["id"])


@r.put("/api/courses/{id:int}/outline", auth="user")
def reorder_outline(ctx: Ctx):
    cid = ctx.params["id"]
    require_editor(ctx, cid)
    data = ctx.parse(OrderIn)
    own_sections = {r["id"] for r in ctx.db.all("SELECT id FROM sections WHERE course_id = ?", cid)}
    own_lessons = {r["id"] for r in ctx.db.all("SELECT id FROM lessons WHERE course_id = ?", cid)}
    for si, sec in enumerate(data.sections):
        sid = int(sec.get("id", 0))
        if sid not in own_sections:
            bad("The outline contains a section from another course.")
        ctx.db.update("sections", sid, position=si)
        for li, lid in enumerate(sec.get("lessons", [])):
            if int(lid) not in own_lessons:
                bad("The outline contains a lesson from another course.")
            ctx.db.update("lessons", int(lid), section_id=sid, position=li)
    ctx.db.update("courses", cid, updated_at=now())
    return course_detail(ctx)
