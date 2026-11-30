"""Authored course content: lessons, quizzes, practice tasks and capstones as plain files.

Layout (one folder per course, next to the outline in curriculum/courses/<slug>.json):

    curriculum/content/<course-slug>/
      lessons/MM-LL-<lesson-slug>.md      lesson text (Markdown with a YAML header)
      quizzes/MM-LL-<lesson-slug>.json    the lesson's quiz (optional)
      practice/MM-LL-<lesson-slug>.md     the lesson's homework or lab (optional)
      capstone.md                         final project (optional)
      skills.json                         skill slugs the course teaches (optional)
    curriculum/skills.json                every skill, defined once

MM is the module number and LL the lesson number in that module, both two digits.
The format is documented for authors (people and AI models) in docs/CONTENT_FORMAT.md.

The importer (app/curriculum.py) turns each lesson into blocks: the objectives, the text,
callouts, code, videos, key terms as flashcards, the sources, the quiz and the homework.
Lessons always arrive as unpublished drafts; publishing is a person's decision.
"""
from __future__ import annotations

import hashlib
import json
import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Literal, Optional, Union

import yaml
from pydantic import BaseModel, Field, ValidationError, field_validator, model_validator

NAME = re.compile(r"^(\d{2})-(\d{2})-([a-z0-9]+(?:-[a-z0-9]+)*)\.(md|json)$")
SLUG = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
VIDEO = re.compile(r"^https://(www\.)?(youtube\.com/watch\?v=|youtu\.be/|vimeo\.com/|rutube\.ru/video/)\S+$")
CALLOUT = re.compile(r"^>\s*\[!(NOTE|TIP|WARNING)\]\s*$", re.I)
HTML_TAG = re.compile(r"</?[a-zA-Z][a-zA-Z0-9-]*(\s[^<>]*)?/?>")
TODO = re.compile(r"TODO-VERIFY", re.I)
CALLOUT_STYLE = {"NOTE": "info", "TIP": "tip", "WARNING": "warning"}


class ContentSource(BaseModel):
    title: str = Field(min_length=1, max_length=300)
    url: str

    @field_validator("url")
    @classmethod
    def https(cls, v: str) -> str:
        if not v.startswith("https://"):
            raise ValueError("source links must start with https://")
        return v


class LessonFront(BaseModel):
    title: str = Field(min_length=1, max_length=150)
    module: int = Field(ge=1, le=99)
    position: int = Field(ge=1, le=99)
    minutes: int = Field(20, ge=1, le=600)
    objectives: list[str] = Field(min_length=1)
    skills: list[str] = Field(default_factory=list)
    sources: list[ContentSource] = Field(min_length=1)
    preview: bool = False


class Question(BaseModel):
    type: Literal["single", "multiple", "truefalse", "short"]
    prompt: str = Field(min_length=1, max_length=5000)
    options: list[str] = Field(default_factory=list, max_length=12)
    correct: Any
    explanation: str = Field(min_length=1, max_length=3000)
    points: int = Field(1, ge=0, le=100)

    @model_validator(mode="after")
    def check_answer(self):
        t, opts, ans = self.type, self.options, self.correct
        if t in ("single", "multiple") and len(opts) < 2:
            raise ValueError(f"a '{t}' question needs at least 2 options")
        if t == "single" and not (isinstance(ans, int) and not isinstance(ans, bool) and 0 <= ans < len(opts)):
            raise ValueError("'correct' must be the index of one option (0 = first)")
        if t == "multiple":
            if not (isinstance(ans, list) and ans and all(isinstance(a, int) and not isinstance(a, bool) and 0 <= a < len(opts) for a in ans)):
                raise ValueError("'correct' must be a list of option indexes, like [0, 2]")
            self.correct = sorted(set(ans))
        if t == "truefalse" and not isinstance(ans, bool):
            raise ValueError("'correct' must be true or false")
        if t == "short":
            if isinstance(ans, str):
                ans = [ans]
            if not (isinstance(ans, list) and ans and all(isinstance(a, str) and a.strip() for a in ans)):
                raise ValueError("'correct' must be a list of accepted answers")
            self.correct = [a.strip() for a in ans][:20]
        if t in ("truefalse", "short") and opts:
            raise ValueError(f"a '{t}' question has no options")
        return self


class QuizFile(BaseModel):
    title: str = Field("Check yourself", min_length=1, max_length=150)
    pass_mark: int = Field(70, ge=0, le=100)
    max_attempts: int = Field(0, ge=0, le=100)
    questions: list[Question] = Field(min_length=3, max_length=40)


class PracticeFront(BaseModel):
    title: str = Field(min_length=1, max_length=150)
    kind: Literal["homework", "lab", "exercise", "capstone"] = "homework"
    submit: Union[Literal["text", "file", "link"], list[Literal["text", "file", "link"]]] = "text"
    points: int = Field(10, ge=1, le=100)
    minutes: int = Field(30, ge=1, le=6000)

    def allows(self) -> set[str]:
        return {self.submit} if isinstance(self.submit, str) else set(self.submit)


class SkillDef(BaseModel):
    slug: str
    name: str = Field(min_length=1, max_length=120)
    school: str
    description: str = Field(min_length=1, max_length=500)
    evidence: str = Field("", max_length=500)

    @field_validator("slug")
    @classmethod
    def slug_ok(cls, v: str) -> str:
        if not SLUG.match(v):
            raise ValueError("skill slug must be lowercase words joined by hyphens")
        return v


@dataclass
class Practice:
    front: PracticeFront
    body: str


@dataclass
class Lesson:
    file: str
    front: LessonFront
    body: str
    quiz: Optional[QuizFile] = None
    practice: Optional[Practice] = None


@dataclass
class CourseContent:
    slug: str
    lessons: list[Lesson]
    capstone: Optional[Practice] = None
    skills: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)
    digest: str = ""


# ---- parsing ----------------------------------------------------------------------------

def split_front(text: str, name: str) -> tuple[dict, str]:
    """Split '---\\nyaml\\n---\\nbody'. Raises ValueError with a readable message."""
    text = text.replace("\r\n", "\n").lstrip("﻿")
    if not text.startswith("---\n"):
        raise ValueError(f"{name}: must start with a '---' header block")
    end = text.find("\n---", 4)
    if end < 0:
        raise ValueError(f"{name}: the header block is not closed with '---'")
    try:
        front = yaml.safe_load(text[4:end]) or {}
    except yaml.YAMLError as e:
        raise ValueError(f"{name}: the header is not valid YAML ({str(e).splitlines()[0]})")
    if not isinstance(front, dict):
        raise ValueError(f"{name}: the header must be 'key: value' lines")
    return front, text[end + 4:].lstrip("\n")


def _err(name: str, e: ValidationError) -> str:
    x = e.errors()[0]
    where = ".".join(str(p) for p in x["loc"])
    return f"{name}: {where + ': ' if where else ''}{x['msg'].replace('Value error, ', '')}"


def body_problems(body: str, name: str) -> list[str]:
    out = []
    fences = [ln for ln in body.split("\n") if ln.startswith("```")]
    if len(fences) % 2:
        out.append(f"{name}: a ``` code block is not closed")
    outside = re.sub(r"```.*?```", "", body, flags=re.S)
    outside = re.sub(r"`[^`\n]+`", "", outside)
    if HTML_TAG.search(outside):
        out.append(f"{name}: raw HTML is not allowed ({HTML_TAG.search(outside).group(0)}); use Markdown")
    if len(body) > 60_000:
        out.append(f"{name}: too long ({len(body)} characters); split the lesson")
    return out


def md_to_blocks(body: str) -> list[tuple[str, dict]]:
    """Turn lesson Markdown into platform blocks."""
    blocks: list[tuple[str, dict]] = []
    text: list[str] = []
    lines = body.replace("\r\n", "\n").split("\n")
    i = 0

    def flush():
        md = "\n".join(text).strip()
        if md:
            blocks.append(("text", {"md": md}))
        text.clear()

    while i < len(lines):
        line = lines[i]
        if line.startswith("```"):
            lang = line[3:].strip().split(" ")[0] or "text"
            code, i = [], i + 1
            while i < len(lines) and not lines[i].startswith("```"):
                code.append(lines[i])
                i += 1
            i += 1
            flush()
            blocks.append(("code", {"language": lang[:30], "code": "\n".join(code), "caption": ""}))
            continue
        m = CALLOUT.match(line)
        if m:
            buf, i = [], i + 1
            while i < len(lines) and lines[i].startswith(">"):
                buf.append(re.sub(r"^>\s?", "", lines[i]))
                i += 1
            flush()
            blocks.append(("callout", {"style": CALLOUT_STYLE[m.group(1).upper()], "md": "\n".join(buf).strip()}))
            continue
        if VIDEO.match(line.strip()):
            flush()
            blocks.append(("video", {"url": line.strip(), "caption": ""}))
            i += 1
            continue
        if re.match(r"^##\s+Key terms\s*$", line, re.I):
            cards, j = [], i + 1
            while j < len(lines) and not lines[j].startswith("#"):
                km = re.match(r"^\s*[-*]\s+\*\*(.+?):?\*\*:?\s*(.+)$", lines[j])
                if km:
                    cards.append({"front": km.group(1).strip().rstrip(":")[:500], "back": km.group(2).strip()[:1000]})
                elif lines[j].strip():
                    cards = []
                    break
                j += 1
            if cards:
                text.append("## Key terms")
                flush()
                blocks.append(("flashcards", {"cards": cards[:100]}))
                i = j
                continue
        text.append(line)
        i += 1
    flush()
    return blocks


def lesson_blocks(lesson: Lesson) -> list[tuple[str, dict]]:
    out: list[tuple[str, dict]] = [("text", {"md": "**In this lesson you will:**\n\n" + "\n".join(f"- {o}" for o in lesson.front.objectives)})]
    out += md_to_blocks(lesson.body)
    out.append(("text", {"md": "### Sources\n\n" + "\n".join(f"- [{s.title}]({s.url})" for s in lesson.front.sources)}))
    return out


# ---- loading ----------------------------------------------------------------------------

def load_skills(root: Path) -> tuple[dict[str, SkillDef], list[str]]:
    f = root / "skills.json"
    if not f.exists():
        return {}, []
    problems, skills = [], {}
    try:
        for i, s in enumerate(json.loads(f.read_text(encoding="utf-8"))):
            try:
                sk = SkillDef.model_validate(s)
                if sk.slug in skills:
                    problems.append(f"skills.json: duplicate skill '{sk.slug}'")
                skills[sk.slug] = sk
            except ValidationError as e:
                problems.append(_err(f"skills.json #{i + 1}", e))
    except ValueError as e:
        problems.append(f"skills.json: invalid JSON ({e})")
    return skills, problems


def load_course_content(folder: Path, module_count: int, skills: dict[str, SkillDef],
                        divisions: set[str]) -> tuple[Optional[CourseContent], list[str]]:
    """Read one course folder. Returns (content, problems)."""
    slug = folder.name
    problems: list[str] = []
    warnings: list[str] = []
    lessons: dict[tuple[int, int], Lesson] = {}
    digest = hashlib.sha256()

    def rel(p: Path) -> str:
        return f"content/{slug}/{p.parent.name + '/' if p.parent != folder else ''}{p.name}"

    lesson_dir = folder / "lessons"
    for f in sorted(lesson_dir.glob("*")) if lesson_dir.exists() else []:
        name = rel(f)
        m = NAME.match(f.name)
        if not m or m.group(4) != "md":
            problems.append(f"{name}: file name must look like 01-02-lesson-slug.md")
            continue
        raw = f.read_text(encoding="utf-8")
        digest.update(f.name.encode() + raw.encode())
        try:
            front_raw, body = split_front(raw, name)
            front = LessonFront.model_validate(front_raw)
        except ValueError as e:
            problems.append(str(e) if not isinstance(e, ValidationError) else _err(name, e))
            continue
        key = (int(m.group(1)), int(m.group(2)))
        if (front.module, front.position) != key:
            problems.append(f"{name}: header says module {front.module}, position {front.position} but the file name says {key[0]}, {key[1]}")
        if front.module > module_count:
            problems.append(f"{name}: module {front.module} doesn't exist; the outline has {module_count} modules")
        for s in front.skills:
            if skills and s not in skills:
                problems.append(f"{name}: skill '{s}' is not defined in curriculum/skills.json")
        problems += body_problems(body, name)
        if TODO.search(raw):
            warnings.append(f"{name}: has TODO-VERIFY notes")
        if key in lessons:
            problems.append(f"{name}: two lessons use number {f.name[:5]}")
        lessons[key] = Lesson(file=f.stem, front=front, body=body)

    by_stem = {l.file: l for l in lessons.values()}
    for sub, ext in (("quizzes", "json"), ("practice", "md")):
        d = folder / sub
        for f in sorted(d.glob("*")) if d.exists() else []:
            name = rel(f)
            if f.suffix != f".{ext}":
                problems.append(f"{name}: files in {sub}/ must end in .{ext}")
                continue
            lesson = by_stem.get(f.stem)
            if not lesson:
                problems.append(f"{name}: there is no lesson file lessons/{f.stem}.md")
                continue
            raw = f.read_text(encoding="utf-8")
            digest.update(f"{sub}/{f.name}".encode() + raw.encode())
            try:
                if sub == "quizzes":
                    lesson.quiz = QuizFile.model_validate(json.loads(raw))
                else:
                    pf, body = split_front(raw, name)
                    lesson.practice = Practice(PracticeFront.model_validate(pf), body.strip())
                    problems += body_problems(body, name)
            except ValidationError as e:
                problems.append(_err(name, e))
            except ValueError as e:
                problems.append(str(e) if name in str(e) else f"{name}: invalid JSON ({e})")

    capstone = None
    cf = folder / "capstone.md"
    if cf.exists():
        raw = cf.read_text(encoding="utf-8")
        digest.update(b"capstone" + raw.encode())
        try:
            pf, body = split_front(raw, rel(cf))
            capstone = Practice(PracticeFront.model_validate(pf), body.strip())
            problems += body_problems(body, rel(cf))
        except ValidationError as e:
            problems.append(_err(rel(cf), e))
        except ValueError as e:
            problems.append(str(e))

    course_skills: list[str] = []
    sf = folder / "skills.json"
    if sf.exists():
        try:
            course_skills = json.loads(sf.read_text(encoding="utf-8"))
            if not (isinstance(course_skills, list) and all(isinstance(s, str) for s in course_skills)):
                raise ValueError("must be a list of skill slugs")
            for s in course_skills:
                if s not in skills:
                    problems.append(f"content/{slug}/skills.json: skill '{s}' is not defined in curriculum/skills.json")
        except ValueError as e:
            problems.append(f"content/{slug}/skills.json: {e}")
    for s in skills.values():
        if divisions and s.school not in divisions:
            problems.append(f"skills.json: skill '{s.slug}' names an unknown school '{s.school}'")

    if not lessons:
        problems.append(f"content/{slug}: no lesson files in lessons/")
    for mod in range(1, module_count + 1):
        if lessons and not any(k[0] == mod for k in lessons):
            warnings.append(f"content/{slug}: module {mod} has no lessons yet")
    for (mod, pos), l in lessons.items():
        if not l.quiz:
            warnings.append(f"content/{slug}/lessons/{l.file}.md: no quiz")
    if problems:
        return None, problems
    ordered = [lessons[k] for k in sorted(lessons)]
    return CourseContent(slug=slug, lessons=ordered, capstone=capstone, skills=course_skills,
                         warnings=warnings, digest=digest.hexdigest()[:16]), []
