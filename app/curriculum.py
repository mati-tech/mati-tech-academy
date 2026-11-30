"""Curriculum catalogue: data schema, validation and an idempotent import (blueprint §18–19).

The catalogue lives in /curriculum as JSON, separate from UI code:
    curriculum/divisions.json        the 50 divisions and their topic clusters
    curriculum/courses/<slug>.json   course outline records

Commands:
    python -m app.curriculum validate        check every file, change nothing
    python -m app.curriculum import          insert new records, refresh unchanged import-owned ones
    python -m app.curriculum import --force  also overwrite records someone edited by hand

Update policy (safe by default):
- Records are matched by slug. Running the import twice changes nothing the second time.
- Nothing is ever deleted.
- A record the import created stays "managed". When a teacher or admin edits it in the app,
  it becomes unmanaged and the import skips it (unless --force).
- Outline modules and lessons are only (re)built while a course is still "planned" or "outline"
  and has no enrolled students, so authored content is never replaced.
"""
from __future__ import annotations

import hashlib
import json
import re
import sys
from pathlib import Path
from typing import Literal, Optional

from pydantic import BaseModel, Field, ValidationError, field_validator

from .db import Conn, db, dumps, now

ROOT = Path(__file__).resolve().parent.parent / "curriculum"

STATUSES = ("planned", "outline", "draft", "review", "published", "retired")
PUBLIC_STATUSES = ("planned", "outline", "published")       # visible in the catalogue
ENROLLABLE = ("published",)
LEVELS = ("orientation", "beginner", "intermediate", "advanced", "professional", "expert")
SLUG = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")

Status = Literal["planned", "outline", "draft", "review", "published", "retired"]
Level = Literal["orientation", "beginner", "intermediate", "advanced", "professional", "expert"]


def slugify(text: str) -> str:
    s = re.sub(r"[^a-z0-9]+", "-", text.lower().replace("&", " and ")).strip("-")
    return s[:80] or "course"


# ---- schema -----------------------------------------------------------------------

class TopicGroup(BaseModel):
    label: Optional[str] = None
    topics: list[str] = Field(min_length=1)


class DivisionRecord(BaseModel):
    slug: str
    number: int = Field(ge=1, le=999)
    name: str = Field(min_length=1, max_length=120)
    summary: str = Field("", max_length=400)
    topic_groups: list[TopicGroup] = Field(default_factory=list)
    topic_count: int = 0
    safety_note: str = ""

    @field_validator("slug")
    @classmethod
    def check_slug(cls, v: str) -> str:
        if not SLUG.match(v):
            raise ValueError("slug must be lowercase words joined by hyphens")
        return v


class LessonOutline(BaseModel):
    title: str = Field(min_length=1, max_length=150)
    objectives: list[str] = Field(default_factory=list)
    minutes: int = Field(20, ge=1, le=600)


class ModuleOutline(BaseModel):
    title: str = Field(min_length=1, max_length=150)
    description: str = ""
    lessons: list[LessonOutline] = Field(default_factory=list)


class Source(BaseModel):
    title: str
    url: str

    @field_validator("url")
    @classmethod
    def check_url(cls, v: str) -> str:
        if not v.startswith("https://"):
            raise ValueError("source links must start with https://")
        return v


class CourseRecord(BaseModel):
    slug: str
    title: str = Field(min_length=1, max_length=150)
    division: str
    level: Level = "beginner"
    status: Literal["planned", "outline"] = "planned"   # the import never publishes anything
    language: str = Field("en", max_length=10)
    summary: str = Field("", max_length=300)
    description: str = Field("", max_length=20_000)
    audience: str = Field("", max_length=500)
    outcomes: list[str] = Field(default_factory=list)
    tools: list[str] = Field(default_factory=list)
    tags: list[str] = Field(default_factory=list)
    duration_hours: Optional[tuple[int, int]] = None
    prerequisites: list[str] = Field(default_factory=list)
    sources: list[Source] = Field(default_factory=list)
    notes: str = ""
    modules: list[ModuleOutline] = Field(default_factory=list)

    @field_validator("slug")
    @classmethod
    def check_slug(cls, v: str) -> str:
        if not SLUG.match(v):
            raise ValueError("slug must be lowercase words joined by hyphens")
        return v

    @field_validator("duration_hours")
    @classmethod
    def check_duration(cls, v):
        if v and (v[0] < 0 or v[1] < v[0]):
            raise ValueError("duration_hours must be [min, max] with min <= max")
        return v


class CatalogError(Exception):
    pass


def _hash(obj) -> str:
    return hashlib.sha256(json.dumps(obj, sort_keys=True, ensure_ascii=False).encode()).hexdigest()[:16]


def load(root: Path = ROOT) -> tuple[list[DivisionRecord], list[CourseRecord]]:
    """Read and validate the whole catalogue. Raises CatalogError listing every problem."""
    problems: list[str] = []
    divisions: list[DivisionRecord] = []
    courses: list[CourseRecord] = []

    try:
        raw = json.loads((root / "divisions.json").read_text(encoding="utf-8"))
        for i, d in enumerate(raw.get("divisions", [])):
            try:
                divisions.append(DivisionRecord.model_validate(d))
            except ValidationError as e:
                problems.append(f"divisions.json #{i + 1}: {e.errors()[0]['loc']} {e.errors()[0]['msg']}")
    except (OSError, ValueError) as e:
        problems.append(f"divisions.json: {e}")

    for f in sorted((root / "courses").glob("*.json")):
        try:
            data = json.loads(f.read_text(encoding="utf-8"))
            data.pop("schema", None)
            c = CourseRecord.model_validate(data)
            if c.slug != f.stem:
                problems.append(f"{f.name}: slug '{c.slug}' must match the file name")
            courses.append(c)
        except ValidationError as e:
            err = e.errors()[0]
            problems.append(f"{f.name}: {'.'.join(str(x) for x in err['loc'])}: {err['msg']}")
        except ValueError as e:
            problems.append(f"{f.name}: invalid JSON ({e})")

    def dupes(items):
        seen, out = set(), set()
        for x in items:
            (out if x in seen else seen).add(x)
        return out

    for s in dupes(d.slug for d in divisions):
        problems.append(f"duplicate division slug '{s}'")
    for n in dupes(d.number for d in divisions):
        problems.append(f"duplicate division number {n}")
    for s in dupes(c.slug for c in courses):
        problems.append(f"duplicate course slug '{s}'")

    div_slugs = {d.slug for d in divisions}
    course_slugs = {c.slug for c in courses}
    for c in courses:
        if c.division not in div_slugs:
            problems.append(f"{c.slug}: unknown division '{c.division}'")
        for p in c.prerequisites:
            if p not in course_slugs:
                problems.append(f"{c.slug}: prerequisite '{p}' is not in the catalogue")
        if c.status == "outline" and not any(m.lessons for m in c.modules):
            problems.append(f"{c.slug}: an 'outline' course needs modules with lessons (or use status 'planned')")

    # Required prerequisites must not form a cycle.
    graph = {c.slug: [p for p in c.prerequisites if p in course_slugs] for c in courses}
    state: dict[str, int] = {}

    def visit(node: str, path: list[str]) -> None:
        state[node] = 1
        for nxt in graph.get(node, []):
            if state.get(nxt) == 1:
                problems.append("prerequisite cycle: " + " -> ".join(path + [node, nxt]))
            elif not state.get(nxt):
                visit(nxt, path + [node])
        state[node] = 2

    for slug in graph:
        if not state.get(slug):
            visit(slug, [])

    if problems:
        raise CatalogError("\n".join(problems))
    return divisions, courses


# ---- import ---------------------------------------------------------------------------

def _set_tags(c: Conn, course_id: int, tags: list[str]) -> None:
    c.run("DELETE FROM course_tags WHERE course_id = ?", course_id)
    for t in sorted({t.strip().lower() for t in tags if t.strip()}):
        c.run("INSERT INTO course_tags (course_id, tag) VALUES (?, ?)", course_id, t[:60])


def _build_outline(c: Conn, course_id: int, modules: list[ModuleOutline]) -> None:
    for sec in c.all("SELECT id FROM sections WHERE course_id = ?", course_id):
        c.run("DELETE FROM sections WHERE id = ?", sec["id"])
    t = now()
    for mi, m in enumerate(modules):
        sid = c.insert("sections", course_id=course_id, title=m.title, position=mi)
        for li, lesson in enumerate(m.lessons):
            lid = c.insert("lessons", course_id=course_id, section_id=sid, title=lesson.title, position=li,
                           status="draft", minutes=lesson.minutes, updated_at=t)
            if lesson.objectives:
                md = "**In this lesson you will:**\n\n" + "\n".join(f"- {o}" for o in lesson.objectives)
                c.insert("blocks", lesson_id=lid, type="text", data=dumps({"md": md}), position=0)


def import_catalog(force: bool = False, root: Path = ROOT, verbose: bool = True) -> dict:
    divisions, courses = load(root)
    stats = {"divisions_added": 0, "divisions_updated": 0, "divisions_kept": 0,
             "courses_added": 0, "courses_updated": 0, "courses_kept": 0, "unchanged": 0}
    with db.connect() as c:
        div_ids: dict[str, int] = {}
        for d in divisions:
            payload = d.model_dump()
            h = _hash(payload)
            fields = dict(number=d.number, name=d.name, summary=d.summary, topic_groups=dumps([g.model_dump() for g in d.topic_groups]),
                          safety_note=d.safety_note, source_hash=h)
            row = c.one("SELECT id, managed, source_hash FROM divisions WHERE slug = ?", d.slug)
            if not row:
                div_ids[d.slug] = c.insert("divisions", slug=d.slug, managed=1, **fields)
                stats["divisions_added"] += 1
                continue
            div_ids[d.slug] = row["id"]
            if row["source_hash"] == h:
                stats["unchanged"] += 1
            elif row["managed"] or force:
                c.update("divisions", row["id"], managed=1, **fields)
                stats["divisions_updated"] += 1
            else:
                stats["divisions_kept"] += 1

        for rec in courses:
            payload = rec.model_dump()
            h = _hash(payload)
            dmin, dmax = rec.duration_hours or (None, None)
            fields = dict(title=rec.title, summary=rec.summary, description=rec.description or rec.notes, level=rec.level,
                          status=rec.status, division_id=div_ids.get(rec.division), language=rec.language,
                          duration_min_hours=dmin, duration_max_hours=dmax, outcomes=dumps(rec.outcomes), audience=rec.audience,
                          tools=dumps(rec.tools), sources=dumps([s.model_dump() for s in rec.sources]),
                          prerequisite_slugs=dumps(rec.prerequisites), source_hash=h)
            row = c.one("SELECT id, managed, source_hash, status FROM courses WHERE slug = ?", rec.slug)
            t = now()
            if not row:
                cid = c.insert("courses", slug=rec.slug, managed=1, created_at=t, updated_at=t, **fields)
                _set_tags(c, cid, rec.tags)
                _build_outline(c, cid, rec.modules)
                stats["courses_added"] += 1
                continue
            if row["source_hash"] == h:
                stats["unchanged"] += 1
                continue
            if not (row["managed"] or force):
                stats["courses_kept"] += 1
                continue
            c.update("courses", row["id"], managed=1, updated_at=t, **fields)
            _set_tags(c, row["id"], rec.tags)
            enrolled = c.value("SELECT COUNT(*) AS n FROM enrollments WHERE course_id = ?", row["id"])
            if row["status"] in ("planned", "outline") and not enrolled:
                _build_outline(c, row["id"], rec.modules)
            stats["courses_updated"] += 1
    if verbose:
        print("Catalogue import:", ", ".join(f"{k.replace('_', ' ')} {v}" for k, v in stats.items()))
    return stats


def main(argv: list[str]) -> int:
    cmd = argv[1] if len(argv) > 1 else "validate"
    try:
        if cmd == "validate":
            divisions, courses = load()
            topics = sum(len(g.topics) for d in divisions for g in d.topic_groups)
            print(f"OK: {len(divisions)} divisions, {topics} topics, {len(courses)} course records")
            return 0
        if cmd == "import":
            db.migrate()
            import_catalog(force="--force" in argv)
            return 0
    except CatalogError as e:
        print("Catalogue problems:\n" + str(e), file=sys.stderr)
        return 1
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv))
