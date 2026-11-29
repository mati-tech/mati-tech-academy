"""Lessons and their blocks, lesson completion, and lesson Q&A comments."""
from __future__ import annotations

from typing import Literal, Optional

from pydantic import BaseModel, Field

from .. import blocks as B
from ..db import dumps, loads, now
from ..http import Ctx, Router, bad, forbidden, not_found
from ..perm import STAFF, can_view_lesson, course_role, lesson_course, require_editor

r = Router()


class LessonIn(BaseModel):
    title: Optional[str] = Field(None, min_length=1, max_length=150)
    status: Optional[Literal["draft", "published"]] = None
    is_preview: Optional[bool] = None
    minutes: Optional[int] = Field(None, ge=1, le=600)


class NewLessonIn(BaseModel):
    title: str = Field("New lesson", min_length=1, max_length=150)


class NewBlockIn(BaseModel):
    type: str
    data: Optional[dict] = None
    after_id: Optional[int] = None   # insert after this block; None = at the end


class BlockIn(BaseModel):
    data: dict


class OrderIn(BaseModel):
    ids: list[int]


def _touch(ctx: Ctx, lesson: dict) -> None:
    t = now()
    ctx.db.update("lessons", lesson["id"], updated_at=t)
    ctx.db.update("courses", lesson["course_id"], updated_at=t)


def delete_lesson_records(ctx: Ctx, lesson_id: int) -> None:
    """Delete a lesson and anything its blocks own (quizzes, assignments)."""
    for b in ctx.db.all("SELECT * FROM blocks WHERE lesson_id = ?", lesson_id):
        bt = B.REGISTRY.get(b["type"])
        if bt and bt.on_delete:
            bt.on_delete(ctx.db, loads(b["data"], {}))
    ctx.db.run("DELETE FROM lessons WHERE id = ?", lesson_id)


def _block_out(ctx: Ctx, b: dict, staff: bool) -> dict:
    out = {"id": b["id"], "type": b["type"], "position": b["position"], "data": loads(b["data"], {})}
    d = out["data"]
    if b["type"] == "quiz" and d.get("quiz_id"):
        q = ctx.db.one("SELECT id, title, description, pass_percent, max_attempts, time_limit_min FROM quizzes WHERE id = ?", d["quiz_id"])
        if q:
            q["questions"] = ctx.db.value("SELECT COUNT(*) AS n FROM questions WHERE quiz_id = ?", q["id"])
            q["points"] = ctx.db.value("SELECT COALESCE(SUM(points),0) AS n FROM questions WHERE quiz_id = ?", q["id"])
            if ctx.user:
                atts = ctx.db.all("SELECT score, max_score, passed FROM quiz_attempts WHERE quiz_id = ? AND user_id = ? "
                                  "AND submitted_at IS NOT NULL", q["id"], ctx.uid)
                q["my_attempts"] = len(atts)
                q["my_best"] = max((a["score"] for a in atts), default=None)
                q["my_passed"] = any(a["passed"] for a in atts)
        out["quiz"] = q
    if b["type"] == "assignment" and d.get("assignment_id"):
        a = ctx.db.one("SELECT * FROM assignments WHERE id = ?", d["assignment_id"])
        if a and ctx.user:
            sub = ctx.db.one("SELECT id, status, grade, submitted_at FROM submissions WHERE assignment_id = ? AND user_id = ?",
                             a["id"], ctx.uid)
            a["my_submission"] = sub
            if staff:
                a["waiting"] = ctx.db.value("SELECT COUNT(*) AS n FROM submissions WHERE assignment_id = ? AND status = 'submitted'", a["id"])
        out["assignment"] = a
    if b["type"] in ("image", "file") and d.get("file_id"):
        f = ctx.db.one("SELECT id, name, mime, size FROM files WHERE id = ?", d["file_id"])
        out["file"] = f
    return out


@r.post("/api/sections/{id:int}/lessons", auth="user")
def add_lesson(ctx: Ctx):
    s = ctx.db.one("SELECT * FROM sections WHERE id = ?", ctx.params["id"]) or not_found("This section")
    require_editor(ctx, s["course_id"])
    data = ctx.parse(NewLessonIn)
    lid = ctx.db.insert("lessons", course_id=s["course_id"], section_id=s["id"], title=data.title.strip(),
                        position=ctx.db.next_position("lessons", "section_id", s["id"]), updated_at=now())
    ctx.db.insert("blocks", lesson_id=lid, type="text", data=dumps({"md": ""}), position=0)
    return {"id": lid}


@r.get("/api/lessons/{id:int}")
def get_lesson(ctx: Ctx):
    lesson = lesson_course(ctx, ctx.params["id"])
    if not can_view_lesson(ctx, lesson):
        if not ctx.user:
            forbidden("Log in and enroll in this course to open the lesson.")
        forbidden("Enroll in this course to open this lesson.")
    role = course_role(ctx, lesson["course_id"])
    staff = role in STAFF
    out = dict(lesson)
    out["my_role"] = role
    out["can_edit"] = role in ("admin", "owner", "teacher")
    out["blocks"] = [_block_out(ctx, b, staff) for b in
                     ctx.db.all("SELECT * FROM blocks WHERE lesson_id = ? ORDER BY position, id", lesson["id"])]
    out["done"] = bool(ctx.user and ctx.db.one("SELECT 1 AS x FROM lesson_progress WHERE user_id = ? AND lesson_id = ?",
                                               ctx.uid, lesson["id"]))
    # previous / next lesson in reading order
    order = ctx.db.all(
        "SELECT l.id, l.title, l.status FROM lessons l JOIN sections s ON s.id = l.section_id "
        "WHERE l.course_id = ? ORDER BY s.position, s.id, l.position, l.id", lesson["course_id"])
    if not staff:
        order = [o for o in order if o["status"] == "published"]
    ids = [o["id"] for o in order]
    i = ids.index(lesson["id"]) if lesson["id"] in ids else -1
    out["prev"] = order[i - 1] if i > 0 else None
    out["next"] = order[i + 1] if 0 <= i < len(order) - 1 else None
    out["section"] = ctx.db.one("SELECT id, title FROM sections WHERE id = ?", lesson["section_id"])
    return out


@r.patch("/api/lessons/{id:int}", auth="user")
def edit_lesson(ctx: Ctx):
    lesson = lesson_course(ctx, ctx.params["id"])
    require_editor(ctx, lesson["course_id"])
    data = ctx.fields(LessonIn)
    if "is_preview" in data:
        data["is_preview"] = 1 if data["is_preview"] else 0
    ctx.db.update("lessons", lesson["id"], **{k: v for k, v in data.items() if v is not None})
    _touch(ctx, lesson)
    return get_lesson(ctx)


@r.delete("/api/lessons/{id:int}", auth="user")
def delete_lesson(ctx: Ctx):
    lesson = lesson_course(ctx, ctx.params["id"])
    require_editor(ctx, lesson["course_id"])
    delete_lesson_records(ctx, lesson["id"])


@r.post("/api/lessons/{id:int}/duplicate", auth="user")
def duplicate_lesson(ctx: Ctx):
    src = lesson_course(ctx, ctx.params["id"])
    require_editor(ctx, src["course_id"])
    ctx.db.run("UPDATE lessons SET position = position + 1 WHERE section_id = ? AND position > ?", src["section_id"], src["position"])
    new_id = ctx.db.insert("lessons", course_id=src["course_id"], section_id=src["section_id"],
                           title=f"{src['title']} (copy)"[:150], position=src["position"] + 1,
                           status="draft", is_preview=0, minutes=src["minutes"], updated_at=now())
    for b in ctx.db.all("SELECT * FROM blocks WHERE lesson_id = ? ORDER BY position", src["id"]):
        data = loads(b["data"], {})
        bt = B.REGISTRY.get(b["type"])
        if bt and bt.on_copy:
            data = bt.on_copy(ctx.db, src["course_id"], data)
        ctx.db.insert("blocks", lesson_id=new_id, type=b["type"], data=dumps(data), position=b["position"])
    return {"id": new_id}


# ---- blocks ---------------------------------------------------------------------

@r.get("/api/blocks/types")
def block_types(ctx: Ctx):
    return {"types": B.catalog()}


@r.post("/api/lessons/{id:int}/blocks", auth="user")
def add_block(ctx: Ctx):
    lesson = lesson_course(ctx, ctx.params["id"])
    require_editor(ctx, lesson["course_id"])
    req = ctx.parse(NewBlockIn)
    if req.type not in B.REGISTRY:
        bad(f"Unknown block type '{req.type}'.")
    bt = B.REGISTRY[req.type]
    data = B.validate(req.type, None if bt.on_create else req.data)
    if bt.on_create:
        data = bt.on_create(ctx.db, lesson["course_id"], data)
    rows = ctx.db.all("SELECT id FROM blocks WHERE lesson_id = ? ORDER BY position, id", lesson["id"])
    ids = [x["id"] for x in rows]
    pos = ids.index(req.after_id) + 1 if req.after_id in ids else len(ids)
    new_id = ctx.db.insert("blocks", lesson_id=lesson["id"], type=req.type, data=dumps(data), position=pos)
    ids.insert(pos, new_id)
    for i, bid in enumerate(ids):
        ctx.db.update("blocks", bid, position=i)
    _touch(ctx, lesson)
    staff = True
    return _block_out(ctx, ctx.db.one("SELECT * FROM blocks WHERE id = ?", new_id), staff)


def _block_and_lesson(ctx: Ctx) -> tuple[dict, dict]:
    b = ctx.db.one("SELECT * FROM blocks WHERE id = ?", ctx.params["id"]) or not_found("This block")
    lesson = lesson_course(ctx, b["lesson_id"])
    require_editor(ctx, lesson["course_id"])
    return b, lesson


@r.patch("/api/blocks/{id:int}", auth="user")
def edit_block(ctx: Ctx):
    b, lesson = _block_and_lesson(ctx)
    bt = B.REGISTRY.get(b["type"])
    if not bt:
        bad("This block type is no longer installed.")
    if bt.on_create:
        bad("Edit quizzes and homework with their own editor.")
    data = B.validate(b["type"], ctx.parse(BlockIn).data)
    if b["type"] in ("image", "file") and data.get("file_id"):
        f = ctx.db.one("SELECT course_id, scope FROM files WHERE id = ?", data["file_id"])
        if not f or f["scope"] != "course" or f["course_id"] != lesson["course_id"]:
            bad("Upload the file to this course first.")
    ctx.db.update("blocks", b["id"], data=dumps(data))
    _touch(ctx, lesson)
    return _block_out(ctx, ctx.db.one("SELECT * FROM blocks WHERE id = ?", b["id"]), True)


@r.delete("/api/blocks/{id:int}", auth="user")
def delete_block(ctx: Ctx):
    b, lesson = _block_and_lesson(ctx)
    bt = B.REGISTRY.get(b["type"])
    if bt and bt.on_delete:
        bt.on_delete(ctx.db, loads(b["data"], {}))
    ctx.db.run("DELETE FROM blocks WHERE id = ?", b["id"])
    _touch(ctx, lesson)


@r.put("/api/lessons/{id:int}/blocks/order", auth="user")
def reorder_blocks(ctx: Ctx):
    lesson = lesson_course(ctx, ctx.params["id"])
    require_editor(ctx, lesson["course_id"])
    ids = ctx.parse(OrderIn).ids
    own = {x["id"] for x in ctx.db.all("SELECT id FROM blocks WHERE lesson_id = ?", lesson["id"])}
    if set(ids) != own:
        bad("The block list changed while you were editing. Reload the lesson and try again.")
    for i, bid in enumerate(ids):
        ctx.db.update("blocks", bid, position=i)
    _touch(ctx, lesson)


# ---- completion -----------------------------------------------------------------

@r.post("/api/lessons/{id:int}/complete", auth="user")
def complete(ctx: Ctx):
    lesson = lesson_course(ctx, ctx.params["id"])
    if not can_view_lesson(ctx, lesson):
        forbidden("Enroll in this course first.")
    if not ctx.db.one("SELECT 1 AS x FROM lesson_progress WHERE user_id = ? AND lesson_id = ?", ctx.uid, lesson["id"]):
        ctx.db.run("INSERT INTO lesson_progress (user_id, lesson_id, completed_at) VALUES (?, ?, ?)", ctx.uid, lesson["id"], now())
    return {"done": True}


@r.delete("/api/lessons/{id:int}/complete", auth="user")
def uncomplete(ctx: Ctx):
    ctx.db.run("DELETE FROM lesson_progress WHERE user_id = ? AND lesson_id = ?", ctx.uid, ctx.params["id"])
    return {"done": False}


# ---- lesson Q&A -----------------------------------------------------------------

class CommentIn(BaseModel):
    body: str = Field(min_length=1, max_length=5000)
    parent_id: Optional[int] = None


@r.get("/api/lessons/{id:int}/comments", auth="user")
def list_comments(ctx: Ctx):
    lesson = lesson_course(ctx, ctx.params["id"])
    if not can_view_lesson(ctx, lesson):
        forbidden()
    rows = ctx.db.all("SELECT c.*, u.name AS author, u.role AS author_role FROM comments c "
                      "LEFT JOIN users u ON u.id = c.user_id WHERE c.lesson_id = ? ORDER BY c.created_at", lesson["id"])
    staff_ids = {x["user_id"] for x in ctx.db.all("SELECT user_id FROM course_staff WHERE course_id = ?", lesson["course_id"])}
    is_staff = course_role(ctx, lesson["course_id"]) in STAFF
    for c in rows:
        c["is_teacher"] = c["user_id"] in staff_ids or c["author_role"] == "admin"
        c["can_delete"] = c["user_id"] == ctx.uid or is_staff
    return {"comments": rows}


@r.post("/api/lessons/{id:int}/comments", auth="user")
def add_comment(ctx: Ctx):
    lesson = lesson_course(ctx, ctx.params["id"])
    if not can_view_lesson(ctx, lesson) or course_role(ctx, lesson["course_id"]) is None:
        forbidden("Enroll in this course to ask questions.")
    data = ctx.parse(CommentIn)
    if data.parent_id and not ctx.db.one("SELECT 1 AS x FROM comments WHERE id = ? AND lesson_id = ?", data.parent_id, lesson["id"]):
        bad("The comment you are replying to was deleted.")
    ctx.db.insert("comments", lesson_id=lesson["id"], user_id=ctx.uid, parent_id=data.parent_id,
                  body=data.body.strip(), created_at=now())
    return list_comments(ctx)


@r.delete("/api/comments/{id:int}", auth="user")
def delete_comment(ctx: Ctx):
    c = ctx.db.one("SELECT * FROM comments WHERE id = ?", ctx.params["id"]) or not_found("This comment")
    lesson = lesson_course(ctx, c["lesson_id"])
    if c["user_id"] != ctx.uid and course_role(ctx, lesson["course_id"]) not in STAFF:
        forbidden("You can only delete your own comments.")
    ctx.db.run("DELETE FROM comments WHERE id = ?", c["id"])
