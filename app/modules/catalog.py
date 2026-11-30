"""Academy catalogue: divisions (schools) and course search with filters (blueprint §4, §9)."""
from __future__ import annotations

from typing import Optional

from pydantic import BaseModel, Field

from ..curriculum import ENROLLABLE, LEVELS, PUBLIC_STATUSES
from ..db import dumps, loads
from ..http import Ctx, Router, bad, not_found
from .courses import course_card

r = Router()
PER_PAGE_MAX = 48


def _division_out(d: dict, full: bool = False) -> dict:
    groups = loads(d["topic_groups"], [])
    out = {"id": d["id"], "slug": d["slug"], "number": d["number"], "name": d["name"], "summary": d["summary"],
           "topics": [t for g in groups for t in g.get("topics", [])], "managed": bool(d["managed"])}
    if full:
        out["topic_groups"] = groups
        out["safety_note"] = d["safety_note"]
    return out


def _marks(n: int) -> str:
    return ",".join("?" for _ in range(n))


@r.get("/api/divisions")
def list_divisions(ctx: Ctx):
    rows = ctx.db.all("SELECT * FROM divisions ORDER BY number, name")
    counts = {x["division_id"]: x for x in ctx.db.all(
        f"SELECT division_id, COUNT(*) AS total, SUM(CASE WHEN status = 'published' THEN 1 ELSE 0 END) AS open "
        f"FROM courses WHERE status IN ({_marks(len(PUBLIC_STATUSES))}) AND division_id IS NOT NULL GROUP BY division_id",
        *PUBLIC_STATUSES)}
    out = []
    for d in rows:
        item = _division_out(d)
        cnt = counts.get(d["id"]) or {}
        item["courses"] = int(cnt.get("total") or 0)
        item["open_courses"] = int(cnt.get("open") or 0)
        out.append(item)
    return {"divisions": out}


@r.get("/api/divisions/{slug}")
def get_division(ctx: Ctx):
    d = ctx.db.one("SELECT * FROM divisions WHERE slug = ?", ctx.params["slug"]) or not_found("This school")
    out = _division_out(d, full=True)
    rows = ctx.db.all(
        f"SELECT * FROM courses WHERE division_id = ? AND status IN ({_marks(len(PUBLIC_STATUSES))}) "
        f"ORDER BY CASE status WHEN 'published' THEN 0 WHEN 'outline' THEN 1 ELSE 2 END, title", d["id"], *PUBLIC_STATUSES)
    out["courses"] = [course_card(ctx, c) for c in rows]
    out["subjects"] = ctx.db.all("SELECT id, name, color FROM subjects WHERE division_id = ? ORDER BY position, name", d["id"])
    nb = ctx.db.all("SELECT slug, number, name FROM divisions WHERE number IN (?, ?) ORDER BY number", d["number"] - 1, d["number"] + 1)
    out["previous"] = next((x for x in nb if x["number"] < d["number"]), None)
    out["next"] = next((x for x in nb if x["number"] > d["number"]), None)
    return out


class DivisionIn(BaseModel):
    slug: Optional[str] = Field(None, pattern=r"^[a-z0-9]+(?:-[a-z0-9]+)*$", max_length=80)
    number: Optional[int] = Field(None, ge=1, le=999)
    name: Optional[str] = Field(None, min_length=1, max_length=120)
    summary: Optional[str] = Field(None, max_length=400)


@r.post("/api/divisions", auth="admin")
def create_division(ctx: Ctx):
    data = ctx.fields(DivisionIn)
    if not data.get("name") or not data.get("slug"):
        bad("A school needs a name and a slug.")
    if ctx.db.one("SELECT id FROM divisions WHERE slug = ?", data["slug"]):
        bad("Another school already uses this slug.")
    number = data.get("number") or (ctx.db.value("SELECT MAX(number) AS n FROM divisions") or 0) + 1
    did = ctx.db.insert("divisions", slug=data["slug"], number=number, name=data["name"].strip(),
                        summary=data.get("summary") or "", topic_groups=dumps([]), managed=0)
    return _division_out(ctx.db.one("SELECT * FROM divisions WHERE id = ?", did), full=True)


@r.patch("/api/divisions/{id:int}", auth="admin")
def edit_division(ctx: Ctx):
    d = ctx.db.one("SELECT * FROM divisions WHERE id = ?", ctx.params["id"]) or not_found("This school")
    data = {k: v for k, v in ctx.fields(DivisionIn).items() if v is not None}
    if "slug" in data and ctx.db.one("SELECT id FROM divisions WHERE slug = ? AND id != ?", data["slug"], d["id"]):
        bad("Another school already uses this slug.")
    ctx.db.update("divisions", d["id"], managed=0, **data)   # edited by hand: the catalogue import leaves it alone
    return _division_out(ctx.db.one("SELECT * FROM divisions WHERE id = ?", d["id"]), full=True)


@r.get("/api/catalog")
def search(ctx: Ctx):
    q = (ctx.query.get("q") or "").strip().lower()[:100]
    where = [f"c.status IN ({_marks(len(PUBLIC_STATUSES))})"]
    args: list = list(PUBLIC_STATUSES)

    for word in q.split()[:6]:
        like = f"%{word}%"
        where.append("(LOWER(c.title) LIKE ? OR LOWER(c.summary) LIKE ? OR LOWER(c.audience) LIKE ? "
                     "OR EXISTS (SELECT 1 FROM course_tags t WHERE t.course_id = c.id AND t.tag LIKE ?) "
                     "OR EXISTS (SELECT 1 FROM divisions d WHERE d.id = c.division_id AND LOWER(d.name) LIKE ?))")
        args += [like] * 5

    if ctx.query.get("division"):
        did = ctx.db.value("SELECT id FROM divisions WHERE slug = ?", ctx.query["division"])
        where.append("c.division_id = ?")
        args.append(did or -1)
    if ctx.query.get("subject", "").isdigit():
        where.append("c.subject_id = ?")
        args.append(int(ctx.query["subject"]))
    if ctx.query.get("tag"):
        where.append("EXISTS (SELECT 1 FROM course_tags t WHERE t.course_id = c.id AND t.tag = ?)")
        args.append(ctx.query["tag"].lower())

    base_where, base_args = list(where), list(args)   # facet counts ignore the level/availability filters
    level = ctx.query.get("level")
    if level in LEVELS:
        where.append("c.level = ?")
        args.append(level)
    availability = ctx.query.get("availability")
    if availability == "open":
        where.append(f"c.status IN ({_marks(len(ENROLLABLE))})")
        args += list(ENROLLABLE)
    elif availability == "coming":
        where.append("c.status IN ('planned', 'outline')")

    sql_where = " AND ".join(where)
    total = ctx.db.value(f"SELECT COUNT(*) AS n FROM courses c WHERE {sql_where}", *args) or 0
    try:
        page = max(1, int(ctx.query.get("page", 1)))
        per = min(PER_PAGE_MAX, max(1, int(ctx.query.get("per_page", 24))))
    except ValueError:
        page, per = 1, 24
    order = ("CASE c.status WHEN 'published' THEN 0 WHEN 'outline' THEN 1 ELSE 2 END, c.title"
             if ctx.query.get("sort") != "updated" else "c.updated_at DESC")
    rows = ctx.db.all(f"SELECT c.* FROM courses c WHERE {sql_where} ORDER BY {order} LIMIT ? OFFSET ?",
                      *args, per, (page - 1) * per)

    bw = " AND ".join(base_where)
    levels = {x["level"]: int(x["n"]) for x in ctx.db.all(
        f"SELECT c.level, COUNT(*) AS n FROM courses c WHERE {bw} GROUP BY c.level", *base_args)}
    avail = ctx.db.one(
        f"SELECT SUM(CASE WHEN c.status = 'published' THEN 1 ELSE 0 END) AS open, "
        f"SUM(CASE WHEN c.status IN ('planned', 'outline') THEN 1 ELSE 0 END) AS coming FROM courses c WHERE {bw}", *base_args) or {}
    return {
        "items": [course_card(ctx, c) for c in rows], "total": int(total), "page": page, "per_page": per,
        "facets": {"levels": levels, "availability": {"open": int(avail.get("open") or 0), "coming": int(avail.get("coming") or 0)}},
    }
