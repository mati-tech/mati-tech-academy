"""Learning paths, skills and prerequisites (blueprint §6, §7, §10).

A path is an ordered list of steps toward a goal (for example "Data analyst"). A step is either a
course in the catalogue or a course that isn't built yet ("coming soon"). Progress is computed from
lesson completion; nothing extra is stored except which paths a learner follows.

A skill is earned when a learner has completed every published lesson tagged with it in one course.
"""
from __future__ import annotations

from ..curriculum import ENROLLABLE, find_cycle
from ..db import loads, now
from ..http import Ctx, Router, bad, not_found
from .courses import progress_for

r = Router()


# ---- helpers shared with courses.py and progress.py ------------------------------------

def course_done(ctx: Ctx, course_id: int, user_id: int) -> bool:
    p = progress_for(ctx, course_id, user_id)
    return bool(p["total"]) and p["done"] >= p["total"]


def skill_progress(ctx: Ctx, user_id: int | None, skill_ids: list[int] | None = None) -> dict[int, dict]:
    """{skill_id: {"done", "total", "earned"}} using the course where the learner is furthest along."""
    where, args = "l.status = 'published'", [user_id or 0]
    if skill_ids is not None:
        if not skill_ids:
            return {}
        where += f" AND ls.skill_id IN ({','.join('?' for _ in skill_ids)})"
        args += list(skill_ids)
    rows = ctx.db.all(
        "SELECT ls.skill_id, l.course_id, COUNT(*) AS total, "
        "SUM(CASE WHEN p.lesson_id IS NULL THEN 0 ELSE 1 END) AS done "
        "FROM lesson_skills ls JOIN lessons l ON l.id = ls.lesson_id "
        "JOIN courses c ON c.id = l.course_id AND c.status IN ('published', 'retired') "
        "LEFT JOIN lesson_progress p ON p.lesson_id = l.id AND p.user_id = ? "
        f"WHERE {where} GROUP BY ls.skill_id, l.course_id", *args)
    best: dict[int, dict] = {}
    for row in rows:
        total, done = int(row["total"]), int(row["done"] or 0)
        cur = best.get(row["skill_id"])
        ratio = done / total if total else 0
        if not cur or ratio > cur["done"] / max(cur["total"], 1):
            best[row["skill_id"]] = {"done": done, "total": total, "earned": total > 0 and done >= total}
    return best


def skill_out(s: dict, prog: dict | None = None) -> dict:
    out = {"id": s["id"], "slug": s["slug"], "name": s["name"], "description": s["description"], "evidence": s["evidence"]}
    if prog is not None:
        out["progress"] = prog.get(s["id"]) or {"done": 0, "total": 0, "earned": False}
    return out


def course_skills(ctx: Ctx, course_id: int) -> list[dict]:
    rows = ctx.db.all("SELECT s.* FROM skills s JOIN course_skills cs ON cs.skill_id = s.id "
                      "WHERE cs.course_id = ? ORDER BY s.name", course_id)
    prog = skill_progress(ctx, ctx.uid, [s["id"] for s in rows]) if ctx.user else None
    return [skill_out(s, prog) for s in rows]


def course_prerequisites(ctx: Ctx, slugs: list[str]) -> list[dict]:
    out = []
    for s in slugs:
        c = ctx.db.one("SELECT id, slug, title, status FROM courses WHERE slug = ?", s)
        item = dict(c) if c else {"slug": s, "title": s, "status": "planned"}
        item["done"] = bool(c and ctx.user and course_done(ctx, c["id"], ctx.uid))
        out.append(item)
    return out


def check_prerequisites(ctx: Ctx, course_id: int, slug: str, wanted: list[str]) -> list[str]:
    """Validate a teacher's prerequisite list: real courses, not itself, no cycle. Returns the clean list."""
    clean: list[str] = []
    for s in wanted:
        s = (s or "").strip()
        if not s or s in clean:
            continue
        if s == slug:
            bad("A course can't be its own prerequisite.")
        if not ctx.db.one("SELECT id FROM courses WHERE slug = ?", s):
            bad(f"There's no course with the address '{s}'.")
        clean.append(s)
    graph = {row["slug"]: loads(row["prerequisite_slugs"], []) for row in
             ctx.db.all("SELECT slug, prerequisite_slugs FROM courses WHERE id != ?", course_id)}
    graph[slug] = clean
    cycle = find_cycle(graph)
    if cycle:
        titles = {row["slug"]: row["title"] for row in ctx.db.all("SELECT slug, title FROM courses")}
        bad("That would make a loop: " + " → ".join(titles.get(x, x) for x in cycle) +
            ". Each course has to come before the one that needs it.")
    return clean


def course_paths(ctx: Ctx, slug: str) -> list[dict]:
    return ctx.db.all("SELECT DISTINCT p.id, p.slug, p.title, p.position FROM paths p JOIN path_steps s ON s.path_id = p.id "
                      "WHERE s.course_slug = ? AND p.status = 'published' ORDER BY p.position", slug)


# ---- path progress -----------------------------------------------------------------------

class _Lookup:
    """Everything a set of paths needs, loaded in a few queries instead of several per step."""

    def __init__(self, ctx: Ctx, path_ids: list[int]):
        self.ctx = ctx
        self.steps: dict[int, list[dict]] = {pid: [] for pid in path_ids}
        if path_ids:
            marks = ",".join("?" for _ in path_ids)
            for st in ctx.db.all(f"SELECT * FROM path_steps WHERE path_id IN ({marks}) ORDER BY path_id, position, id", *path_ids):
                self.steps[st["path_id"]].append(st)
        self.courses = {c["slug"]: c for c in ctx.db.all(
            "SELECT id, slug, title, summary, level, status, duration_min_hours, duration_max_hours, subject_id FROM courses "
            "WHERE status IN ('planned', 'outline', 'published', 'retired')")}
        self.colors = {r["id"]: r["color"] for r in ctx.db.all("SELECT id, color FROM subjects")}
        self.divisions = {r["id"]: {"slug": r["slug"], "name": r["name"]} for r in ctx.db.all("SELECT id, slug, name FROM divisions")}
        self.enrolled: set[int] = set()
        self.following: set[int] = set()
        self.progress: dict[int, dict] = {}
        if ctx.user:
            self.enrolled = {r["course_id"] for r in ctx.db.all("SELECT course_id FROM enrollments WHERE user_id = ?", ctx.uid)}
            self.following = {r["path_id"] for r in ctx.db.all("SELECT path_id FROM path_follows WHERE user_id = ?", ctx.uid)}

    def progress_for(self, course_id: int) -> dict:
        if course_id not in self.progress:
            self.progress[course_id] = progress_for(self.ctx, course_id, self.ctx.uid)
        return self.progress[course_id]


def _steps(lk: _Lookup, path_id: int) -> list[dict]:
    out = []
    for st in lk.steps.get(path_id, []):
        course = lk.courses.get(st["course_slug"]) if st["course_slug"] else None   # drafts show as "coming soon"
        step = {"position": st["position"], "optional": bool(st["optional"]), "note": st["note"],
                "title": course["title"] if course else (st["title"] or st["course_slug"]),
                "division": lk.divisions.get(st["division_id"]) if st["division_id"] else None,
                "course": None, "state": "coming", "enrolled": False, "progress": None}
        if course:
            step["course"] = {k: course[k] for k in ("id", "slug", "title", "summary", "level", "status",
                                                     "duration_min_hours", "duration_max_hours")}
            step["course"]["color"] = lk.colors.get(course["subject_id"])
            step["course"]["enrollable"] = course["status"] in ENROLLABLE
            step["state"] = "open" if course["status"] in ENROLLABLE else "outline"
            if course["id"] in lk.enrolled:
                step["enrolled"] = True
                step["progress"] = lk.progress_for(course["id"])
                pr = step["progress"]
                step["state"] = "done" if pr["total"] and pr["done"] >= pr["total"] else "in_progress"
        out.append(step)
    return out


def _summary(steps: list[dict]) -> dict:
    required = [s for s in steps if not s["optional"]]
    pct_sum, done_required, next_step = 0, 0, None
    hours = [0, 0]
    for s in required:
        pct_sum += 100 if s["state"] == "done" else (s["progress"]["percent"] if s["progress"] else 0)
        done_required += s["state"] == "done"
        if next_step is None and s["state"] in ("in_progress", "open"):
            next_step = s
        c = s["course"]
        if c and c["duration_min_hours"] is not None:
            hours[0] += c["duration_min_hours"]
            hours[1] += c["duration_max_hours"] or c["duration_min_hours"]
    return {
        "steps_total": len(required), "steps_open": sum(1 for s in required if s["course"] and s["course"]["enrollable"]),
        "steps_done": done_required, "percent": round(pct_sum / len(required)) if required else 0,
        "hours_known": hours, "next_step": next_step["position"] if next_step else None,
    }


def _path_out(lk: _Lookup, p: dict, full: bool = False) -> dict:
    ctx = lk.ctx
    steps = _steps(lk, p["id"])
    summary = _summary(steps)
    out = {"id": p["id"], "slug": p["slug"], "title": p["title"], "summary": p["summary"], "level": p["level"],
           "roles": loads(p["roles"], []), "area": p["area"], "featured": bool(p["featured"]), **summary,
           "following": p["id"] in lk.following,
           "step_titles": [s["title"] for s in steps if not s["optional"]]}
    nxt = next((s for s in steps if s["position"] == summary["next_step"]), None)
    out["next"] = {"title": nxt["title"], "course_id": nxt["course"]["id"], "state": nxt["state"]} if nxt else None
    if full:
        related = loads(p["related"], [])
        rel_rows = {r["slug"]: r for r in ctx.db.all(
            f"SELECT slug, title, summary FROM paths WHERE status = 'published' AND slug IN ({','.join('?' for _ in related)})",
            *related)} if related else {}
        out.update(description=p["description"], audience=p["audience"], outcomes=loads(p["outcomes"], []),
                   entry=p["entry"], steps=steps, related=[rel_rows[s] for s in related if s in rel_rows])
        ids = [s["course"]["id"] for s in steps if s["course"]]
        skills = []
        if ids:
            marks = ",".join("?" for _ in ids)
            rows = ctx.db.all(f"SELECT DISTINCT s.* FROM skills s JOIN course_skills cs ON cs.skill_id = s.id "
                              f"WHERE cs.course_id IN ({marks}) ORDER BY s.name", *ids)
            prog = skill_progress(ctx, ctx.uid, [s["id"] for s in rows]) if ctx.user else None
            skills = [skill_out(s, prog) for s in rows]
        out["skills"] = skills
    return out


def _paths_out(ctx: Ctx, rows: list[dict], full: bool = False) -> list[dict]:
    lk = _Lookup(ctx, [p["id"] for p in rows])
    return [_path_out(lk, p, full) for p in rows]


# ---- routes ------------------------------------------------------------------------------

@r.get("/api/paths")
def list_paths(ctx: Ctx):
    rows = ctx.db.all("SELECT * FROM paths WHERE status = 'published' ORDER BY position, title")
    return {"paths": _paths_out(ctx, rows)}


@r.get("/api/paths/{slug}")
def get_path(ctx: Ctx):
    p = ctx.db.one("SELECT * FROM paths WHERE slug = ? AND status = 'published'", ctx.params["slug"]) or not_found("This path")
    return _paths_out(ctx, [p], full=True)[0]


@r.post("/api/paths/{slug}/follow", auth="user")
def follow(ctx: Ctx):
    p = ctx.db.one("SELECT id FROM paths WHERE slug = ? AND status = 'published'", ctx.params["slug"]) or not_found("This path")
    if not ctx.db.one("SELECT 1 AS x FROM path_follows WHERE user_id = ? AND path_id = ?", ctx.uid, p["id"]):
        ctx.db.run("INSERT INTO path_follows (user_id, path_id, followed_at) VALUES (?, ?, ?)", ctx.uid, p["id"], now())
    return get_path(ctx)


@r.delete("/api/paths/{slug}/follow", auth="user")
def unfollow(ctx: Ctx):
    p = ctx.db.one("SELECT id FROM paths WHERE slug = ?", ctx.params["slug"]) or not_found("This path")
    ctx.db.run("DELETE FROM path_follows WHERE user_id = ? AND path_id = ?", ctx.uid, p["id"])
    return get_path(ctx)


def my_paths(ctx: Ctx) -> list[dict]:
    rows = ctx.db.all("SELECT p.* FROM paths p JOIN path_follows f ON f.path_id = p.id "
                      "WHERE f.user_id = ? AND p.status = 'published' ORDER BY f.followed_at DESC", ctx.uid)
    return _paths_out(ctx, rows)


def my_skills(ctx: Ctx) -> dict:
    prog = skill_progress(ctx, ctx.uid)
    started = {sid: v for sid, v in prog.items() if v["done"]}
    if not started:
        return {"earned": [], "in_progress": [], "earned_count": 0}
    marks = ",".join("?" for _ in started)
    rows = {s["id"]: s for s in ctx.db.all(f"SELECT * FROM skills WHERE id IN ({marks})", *started)}
    earned = [skill_out(rows[i], prog) for i, v in started.items() if v["earned"] and i in rows]
    going = [skill_out(rows[i], prog) for i, v in started.items() if not v["earned"] and i in rows]
    earned.sort(key=lambda x: x["name"])
    going.sort(key=lambda x: -x["progress"]["done"] / max(x["progress"]["total"], 1))
    return {"earned": earned, "in_progress": going[:6], "earned_count": len(earned)}


@r.get("/api/skills")
def list_skills(ctx: Ctx):
    """Every skill with the courses that teach it; with the learner's progress when logged in."""
    rows = ctx.db.all("SELECT s.*, d.name AS school FROM skills s LEFT JOIN divisions d ON d.id = s.division_id "
                      "ORDER BY d.number, s.name")
    prog = skill_progress(ctx, ctx.uid) if ctx.user else None
    out = []
    for s in rows:
        item = skill_out(s, prog)
        item["school"] = s["school"]
        item["courses"] = ctx.db.all(
            "SELECT c.id, c.slug, c.title FROM courses c JOIN course_skills cs ON cs.course_id = c.id "
            "WHERE cs.skill_id = ? AND c.status IN ('planned', 'outline', 'published') ORDER BY c.title", s["id"])
        out.append(item)
    return {"skills": out}
