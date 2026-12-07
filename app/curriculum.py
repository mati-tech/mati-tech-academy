"""Curriculum catalogue: data schema, validation and an idempotent import (blueprint §18–19).

The catalogue lives in /curriculum as files, separate from UI code:
    curriculum/divisions.json        the 50 divisions and their topic clusters
    curriculum/courses/<slug>.json   course outline records
    curriculum/content/<slug>/       authored lessons, quizzes and tasks (see app/content.py)
    curriculum/skills.json           skill definitions
    curriculum/paths.json            learning paths: ordered courses toward a goal

Commands:
    python -m app.curriculum validate        check every file, change nothing
    python -m app.curriculum import          insert new records, refresh unchanged import-owned ones
    python -m app.curriculum import --force  also overwrite records someone edited by hand

Update policy (safe by default):
- Records are matched by slug. Running the import twice changes nothing the second time.
- Nothing is ever deleted.
- A record the import created stays "managed". When a teacher or admin edits it in the app,
  it becomes unmanaged and the import skips it (unless --force).
- curriculum/reimport.json can name {slug: content hash} to rebuild one edited or published course once
  (only while nobody is enrolled; its status is kept). `python -m app.curriculum hash <slug>` prints the hash.
- Lessons are only (re)built while a course is still "planned" or "outline", has no enrolled
  students and hasn't been edited in the app since the last import, so a teacher's work is never
  replaced. A course with a content folder gets its full lessons; otherwise its outline.
- Imported lessons are always unpublished drafts.
"""
from __future__ import annotations

import hashlib
import json
import re
import sys
from pathlib import Path
from typing import Literal, Optional

from pydantic import BaseModel, Field, ValidationError, field_validator

from . import content as content_mod
from .content import CourseContent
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


class PathStep(BaseModel):
    course: Optional[str] = None        # slug of a course in the catalogue...
    title: str = Field("", max_length=150)   # ...or the title of a course that doesn't exist yet
    division: Optional[str] = None      # school of a not-yet-built course
    note: str = Field("", max_length=300)
    optional: bool = False


class PathRecord(BaseModel):
    slug: str
    title: str = Field(min_length=1, max_length=150)
    summary: str = Field(min_length=1, max_length=300)
    description: str = Field("", max_length=5000)
    audience: str = Field("", max_length=500)
    level: Level = "beginner"
    outcomes: list[str] = Field(default_factory=list, max_length=12)
    roles: list[str] = Field(default_factory=list, max_length=8)
    area: str = Field("", max_length=80)               # group on the Paths page
    entry: str = Field("", max_length=300)             # entry requirements
    related: list[str] = Field(default_factory=list, max_length=8)   # other path slugs
    featured: bool = False                             # shown on the home page
    steps: list[PathStep] = Field(min_length=2, max_length=30)

    @field_validator("slug")
    @classmethod
    def check_slug(cls, v: str) -> str:
        if not SLUG.match(v):
            raise ValueError("slug must be lowercase words joined by hyphens")
        return v


def find_cycle(graph: dict[str, list[str]]) -> list[str] | None:
    """Return one prerequisite cycle as [a, b, ..., a], or None. graph: slug -> prerequisite slugs."""
    state: dict[str, int] = {}

    def visit(node: str, path: list[str]) -> list[str] | None:
        state[node] = 1
        for nxt in graph.get(node, []):
            if state.get(nxt) == 1:
                return path[path.index(nxt):] + [node, nxt] if nxt in path else path + [node, nxt]
            if not state.get(nxt):
                found = visit(nxt, path + [node])
                if found:
                    return found
        state[node] = 2
        return None

    for slug in graph:
        if not state.get(slug):
            found = visit(slug, [])
            if found:
                return found
    return None


def load_paths(root: Path, course_slugs: set[str], div_slugs: set[str],
               prereqs: dict[str, list[str]]) -> tuple[list[PathRecord], list[str]]:
    f = root / "paths.json"
    if not f.exists():
        return [], []
    problems: list[str] = []
    paths: list[PathRecord] = []
    try:
        raw = json.loads(f.read_text(encoding="utf-8"))
    except ValueError as e:
        return [], [f"paths.json: invalid JSON ({e})"]
    for i, item in enumerate(raw.get("paths", []) if isinstance(raw, dict) else []):
        try:
            pr = PathRecord.model_validate(item)
        except ValidationError as e:
            err = e.errors()[0]
            problems.append(f"paths.json #{i + 1}: {'.'.join(str(x) for x in err['loc'])}: {err['msg']}")
            continue
        where = f"paths.json '{pr.slug}'"
        seen: list[str] = []
        for n, st in enumerate(pr.steps, start=1):
            if bool(st.course) == bool(st.title):
                problems.append(f"{where} step {n}: give either a course slug or the title of a planned course")
                continue
            if st.division and st.division not in div_slugs:
                problems.append(f"{where} step {n}: unknown school '{st.division}'")
            if st.course:
                if st.course not in course_slugs:
                    problems.append(f"{where} step {n}: course '{st.course}' is not in the catalogue")
                    continue
                if st.course in seen:
                    problems.append(f"{where} step {n}: '{st.course}' is already in this path")
                for need in prereqs.get(st.course, []):
                    later = [s.course for s in pr.steps[n:] if s.course]
                    if need in later:
                        problems.append(f"{where}: '{need}' must come before '{st.course}' (it is a prerequisite)")
                seen.append(st.course)
        paths.append(pr)
    for s in {p.slug for p in paths if [q.slug for q in paths].count(p.slug) > 1}:
        problems.append(f"paths.json: duplicate path slug '{s}'")
    known = {p.slug for p in paths}
    for p in paths:
        for rel in p.related:
            if rel not in known or rel == p.slug:
                problems.append(f"paths.json '{p.slug}': related path '{rel}' is not another path in the file")
    return paths, problems


class CatalogError(Exception):
    pass


def _hash(obj) -> str:
    return hashlib.sha256(json.dumps(obj, sort_keys=True, ensure_ascii=False).encode()).hexdigest()[:16]


def load(root: Path = ROOT) -> tuple[list[DivisionRecord], list[CourseRecord]]:
    """Read and validate the whole catalogue. Raises CatalogError listing every problem."""
    divisions, courses, _, _ = load_all(root)
    return divisions, courses


def load_all(root: Path = ROOT) -> tuple[list[DivisionRecord], list[CourseRecord], dict[str, CourseContent], list[str]]:
    """Like load(), plus authored content per course slug and a list of warnings."""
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
    cycle = find_cycle({c.slug: [p for p in c.prerequisites if p in course_slugs] for c in courses})
    if cycle:
        problems.append("prerequisite cycle: " + " -> ".join(cycle))

    # Authored content
    warnings: list[str] = []
    contents: dict[str, CourseContent] = {}
    skills, skill_problems = content_mod.load_skills(root)
    problems += skill_problems
    by_slug = {c.slug: c for c in courses}
    content_root = root / "content"
    for folder in sorted(p for p in content_root.iterdir() if p.is_dir()) if content_root.exists() else []:
        rec = by_slug.get(folder.name)
        if not rec:
            problems.append(f"content/{folder.name}: no course outline curriculum/courses/{folder.name}.json")
            continue
        cc, errs = content_mod.load_course_content(folder, len(rec.modules), skills, div_slugs)
        problems += errs
        if cc:
            contents[rec.slug] = cc
            warnings += cc.warnings

    _paths, path_problems = load_paths(root, course_slugs, div_slugs, {c.slug: c.prerequisites for c in courses})
    problems += path_problems

    if problems:
        raise CatalogError("\n".join(problems))
    return divisions, courses, contents, warnings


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


def _clear_lessons(c: Conn, course_id: int) -> None:
    for sec in c.all("SELECT id FROM sections WHERE course_id = ?", course_id):
        c.run("DELETE FROM sections WHERE id = ?", sec["id"])          # lessons and blocks cascade
    for q in c.all("SELECT id FROM quizzes WHERE course_id = ?", course_id):
        c.run("DELETE FROM quizzes WHERE id = ?", q["id"])             # questions and attempts cascade
    for a in c.all("SELECT id FROM assignments WHERE course_id = ?", course_id):
        c.run("DELETE FROM assignments WHERE id = ?", a["id"])


def _assignment(c: Conn, course_id: int, p: content_mod.Practice) -> int:
    allow = p.front.allows()
    return c.insert("assignments", course_id=course_id, title=p.front.title, instructions=p.body,
                    max_points=p.front.points, allow_text=int("text" in allow), allow_files=int("file" in allow),
                    allow_link=int("link" in allow))


def _build_content(c: Conn, course_id: int, modules: list[ModuleOutline], cc: CourseContent) -> None:
    _clear_lessons(c, course_id)
    t = now()
    sections = [c.insert("sections", course_id=course_id, title=m.title, position=mi) for mi, m in enumerate(modules)]
    counts = [0] * len(sections)
    last_lid = None

    def add_lesson(section_index: int, title: str, minutes: int, preview: bool) -> int:
        lid = c.insert("lessons", course_id=course_id, section_id=sections[section_index], title=title,
                       position=counts[section_index], status="draft", is_preview=int(preview), minutes=minutes, updated_at=t)
        counts[section_index] += 1
        return lid

    for lesson in cc.lessons:
        lid = last_lid = add_lesson(lesson.front.module - 1, lesson.front.title, lesson.front.minutes, lesson.front.preview)
        blocks = content_mod.lesson_blocks(lesson)
        if lesson.quiz:
            qz = lesson.quiz
            qid = c.insert("quizzes", course_id=course_id, title=qz.title, pass_percent=qz.pass_mark,
                           max_attempts=qz.max_attempts, show_answers=1)
            for qi, q in enumerate(qz.questions):
                c.insert("questions", quiz_id=qid, type=q.type, prompt=q.prompt, options=dumps(q.options),
                         answer=dumps(q.correct), explanation=q.explanation, points=q.points, position=qi)
            blocks.append(("quiz", {"quiz_id": qid}))
        if lesson.practice:
            blocks.append(("assignment", {"assignment_id": _assignment(c, course_id, lesson.practice)}))
        for bi, (btype, data) in enumerate(blocks):
            c.insert("blocks", lesson_id=lid, type=btype, data=dumps(data), position=bi)

    if cc.capstone and sections:
        p = cc.capstone
        lid = add_lesson(len(sections) - 1, p.front.title, p.front.minutes, False)
        intro = "**Your final project.** Use what you learned in this course. Read the brief, do the work, and hand it in below."
        c.insert("blocks", lesson_id=lid, type="text", data=dumps({"md": intro}), position=0)
        c.insert("blocks", lesson_id=lid, type="assignment", data=dumps({"assignment_id": _assignment(c, course_id, p)}), position=1)
    return last_lid


def course_hash(rec: "CourseRecord", contents: dict) -> str:
    payload = rec.model_dump()
    payload["content"] = contents[rec.slug].digest if rec.slug in contents else None
    return _hash(payload)


def _reimport_requests(root: Path) -> dict[str, str]:
    f = root / "reimport.json"
    if not f.exists():
        return {}
    data = json.loads(f.read_text(encoding="utf-8"))
    if not isinstance(data, dict) or not all(isinstance(k, str) and isinstance(v, str) for k, v in data.items()):
        raise CatalogError("curriculum/reimport.json must map course slugs to content hashes")
    return data


def _import_skills(c: Conn, skills: dict, contents: dict[str, CourseContent], div_ids: dict[str, int],
                   force: bool, stats: dict) -> None:
    """Skills are upserted by slug. Course and lesson links are only ever added, never removed, so links
    a teacher adds in the app survive. Lessons are matched by title inside their course, which also tags
    courses that were imported (and published) before skills were stored."""
    skill_ids: dict[str, int] = {}
    for sk in skills.values():
        h = _hash(sk.model_dump())
        fields = dict(name=sk.name, division_id=div_ids.get(sk.school), description=sk.description,
                      evidence=sk.evidence, source_hash=h)
        row = c.one("SELECT id, managed, source_hash FROM skills WHERE slug = ?", sk.slug)
        if not row:
            skill_ids[sk.slug] = c.insert("skills", slug=sk.slug, managed=1, **fields)
            stats["skills_added"] += 1
            continue
        skill_ids[sk.slug] = row["id"]
        if row["source_hash"] != h and (row["managed"] or force):
            c.update("skills", row["id"], managed=1, **fields)
            stats["skills_updated"] += 1

    def link(table: str, col: str, owner_id: int, skill_slug: str) -> None:
        sid = skill_ids.get(skill_slug)
        if sid and not c.one(f"SELECT 1 AS x FROM {table} WHERE {col} = ? AND skill_id = ?", owner_id, sid):
            c.run(f"INSERT INTO {table} ({col}, skill_id) VALUES (?, ?)", owner_id, sid)
            stats["skill_links_added"] += 1

    for slug, cc in contents.items():
        cid = c.value("SELECT id FROM courses WHERE slug = ?", slug)
        if not cid:
            continue
        for sk in cc.skills:
            link("course_skills", "course_id", cid, sk)
        by_title: dict[str, list[int]] = {}
        for row in c.all("SELECT id, title FROM lessons WHERE course_id = ?", cid):
            by_title.setdefault(row["title"], []).append(row["id"])
        for lesson in cc.lessons:
            for lid in by_title.get(lesson.front.title, []):
                for sk in lesson.front.skills:
                    link("lesson_skills", "lesson_id", lid, sk)


def _import_paths(c: Conn, paths: list[PathRecord], div_ids: dict[str, int], force: bool, stats: dict) -> None:
    for pos, pr in enumerate(paths):
        h = _hash(pr.model_dump())
        fields = dict(title=pr.title, summary=pr.summary, description=pr.description, audience=pr.audience,
                      outcomes=dumps(pr.outcomes), roles=dumps(pr.roles), level=pr.level, position=pos, source_hash=h,
                      area=pr.area, entry=pr.entry, related=dumps(pr.related), featured=int(pr.featured), status="published")
        row = c.one("SELECT id, managed, source_hash, status FROM paths WHERE slug = ?", pr.slug)
        if row and row["source_hash"] == h and row["status"] == "published":
            stats["unchanged"] += 1
            continue
        if row and not (row["managed"] or force):
            stats["paths_kept"] += 1
            continue
        if row:
            pid = row["id"]
            c.update("paths", pid, managed=1, **fields)
            c.run("DELETE FROM path_steps WHERE path_id = ?", pid)      # followers are kept: they point at the path
            stats["paths_updated"] += 1
        else:
            pid = c.insert("paths", slug=pr.slug, managed=1, **fields)
            stats["paths_added"] += 1
        for i, st in enumerate(pr.steps):
            c.insert("path_steps", path_id=pid, position=i, course_slug=st.course, title=st.title,
                     division_id=div_ids.get(st.division) if st.division else None, note=st.note, optional=int(st.optional))
    # A path removed from paths.json is retired, never deleted: followers keep their record.
    in_file = {pr.slug for pr in paths}
    for row in c.all("SELECT id, slug FROM paths WHERE managed = 1 AND status = 'published'"):
        if row["slug"] not in in_file:
            c.update("paths", row["id"], status="retired")
            stats["paths_retired"] = stats.get("paths_retired", 0) + 1


def import_catalog(force: bool = False, root: Path = ROOT, verbose: bool = True) -> dict:
    divisions, courses, contents, _warnings = load_all(root)
    reimport = _reimport_requests(root)
    skills, _ = content_mod.load_skills(root)
    paths, _ = load_paths(root, {c.slug for c in courses}, {d.slug for d in divisions},
                          {c.slug: c.prerequisites for c in courses})
    stats = {"divisions_added": 0, "divisions_updated": 0, "divisions_kept": 0,
             "courses_added": 0, "courses_updated": 0, "courses_kept": 0, "lessons_kept": 0, "reimported": 0, "unchanged": 0,
             "skills_added": 0, "skills_updated": 0, "skill_links_added": 0, "paths_added": 0, "paths_updated": 0, "paths_kept": 0, "paths_retired": 0}

    def build(c: Conn, cid: int, rec: CourseRecord) -> None:
        if rec.slug in contents:
            _build_content(c, cid, rec.modules, contents[rec.slug])
        else:
            _clear_lessons(c, cid)
            _build_outline(c, cid, rec.modules)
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
            h = course_hash(rec, contents)
            dmin, dmax = rec.duration_hours or (None, None)
            fields = dict(title=rec.title, summary=rec.summary, description=rec.description or rec.notes, level=rec.level,
                          status=rec.status, division_id=div_ids.get(rec.division), language=rec.language,
                          duration_min_hours=dmin, duration_max_hours=dmax, outcomes=dumps(rec.outcomes), audience=rec.audience,
                          tools=dumps(rec.tools), sources=dumps([s.model_dump() for s in rec.sources]),
                          prerequisite_slugs=dumps(rec.prerequisites), source_hash=h)
            row = c.one("SELECT id, managed, source_hash, status, updated_at, imported_at FROM courses WHERE slug = ?", rec.slug)
            t = now()
            if not row:
                cid = c.insert("courses", slug=rec.slug, managed=1, created_at=t, updated_at=t, imported_at=t, **fields)
                _set_tags(c, cid, rec.tags)
                build(c, cid, rec)
                stats["courses_added"] += 1
                continue
            if row["source_hash"] == h and not force:
                stats["unchanged"] += 1
                continue
            if reimport.get(rec.slug) == h:
                # One-time rebuild requested in curriculum/reimport.json for exactly this content version.
                if c.value("SELECT COUNT(*) AS n FROM enrollments WHERE course_id = ?", row["id"]):
                    stats["courses_kept"] += 1
                    continue
                keep = {k: v for k, v in fields.items() if k != "status"}
                c.update("courses", row["id"], updated_at=t, imported_at=t, **keep)
                _set_tags(c, row["id"], rec.tags)
                build(c, row["id"], rec)
                stats["reimported"] += 1
                continue
            if not (row["managed"] or force):
                stats["courses_kept"] += 1
                continue
            enrolled = c.value("SELECT COUNT(*) AS n FROM enrollments WHERE course_id = ?", row["id"])
            edited = bool(row["imported_at"]) and (row["updated_at"] or "") > row["imported_at"]
            rebuild = row["status"] in ("planned", "outline") and not enrolled and (force or not edited)
            extra = {"imported_at": t} if rebuild else {}
            c.update("courses", row["id"], managed=1, updated_at=t if rebuild else row["updated_at"], **extra, **fields)
            _set_tags(c, row["id"], rec.tags)
            if rebuild:
                build(c, row["id"], rec)
            else:
                stats["lessons_kept"] += 1
            stats["courses_updated"] += 1

        _import_skills(c, skills, contents, div_ids, force, stats)
        _import_paths(c, paths, div_ids, force, stats)
    if verbose:
        print("Catalogue import:", ", ".join(f"{k.replace('_', ' ')} {v}" for k, v in stats.items()))
    return stats


def main(argv: list[str]) -> int:
    cmd = argv[1] if len(argv) > 1 else "validate"
    try:
        if cmd == "validate":
            divisions, courses, contents, warnings = load_all()
            topics = sum(len(g.topics) for d in divisions for g in d.topic_groups)
            print(f"OK: {len(divisions)} divisions, {topics} topics, {len(courses)} course records")
            for slug, cc in contents.items():
                quizzes = sum(1 for l in cc.lessons if l.quiz)
                tasks = sum(1 for l in cc.lessons if l.practice)
                print(f"  {slug}: {len(cc.lessons)} lessons, {quizzes} quizzes, {tasks} practice tasks"
                      f"{', capstone' if cc.capstone else ''}")
            for w in warnings:
                print("  warning:", w)
            return 0
        if cmd == "hash":
            _divisions, courses, contents, _w = load_all()
            wanted = argv[2:] or [c.slug for c in courses]
            for rec in courses:
                if rec.slug in wanted:
                    print(rec.slug, course_hash(rec, contents))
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
