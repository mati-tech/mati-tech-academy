"""The block registry — the heart of the modular lesson builder.

A lesson is an ordered list of blocks. Each block type is registered here with
a Pydantic model for its data. To add a new block type:

  1. Add a model + register() call below.
  2. Add a renderer and an editor in web/js/blocks/registry.js.

That's all: the API, ordering, duplication and deletion work for every type.
Blocks that own a database record (quiz, assignment) also get create/copy/delete hooks.
"""
from __future__ import annotations

from typing import Callable, Literal, Optional

from pydantic import BaseModel, Field

from .db import Conn


class BlockType:
    def __init__(self, name: str, label: str, model: type[BaseModel], description: str,
                 on_create: Callable | None = None, on_copy: Callable | None = None,
                 on_delete: Callable | None = None):
        self.name, self.label, self.model, self.description = name, label, model, description
        self.on_create, self.on_copy, self.on_delete = on_create, on_copy, on_delete


REGISTRY: dict[str, BlockType] = {}


def register(bt: BlockType) -> None:
    REGISTRY[bt.name] = bt


# ---- data models -----------------------------------------------------------

class TextData(BaseModel):
    md: str = Field("", max_length=50_000)


class CalloutData(BaseModel):
    style: Literal["info", "tip", "warning"] = "tip"
    md: str = Field("", max_length=5_000)


class CodeData(BaseModel):
    language: str = Field("python", max_length=30)
    code: str = Field("", max_length=50_000)
    caption: str = Field("", max_length=300)


class VideoData(BaseModel):
    url: str = Field("", max_length=1000)
    caption: str = Field("", max_length=300)


class ImageData(BaseModel):
    file_id: Optional[int] = None
    url: str = Field("", max_length=1000)
    alt: str = Field("", max_length=300)
    caption: str = Field("", max_length=300)


class FileData(BaseModel):
    file_id: Optional[int] = None
    label: str = Field("", max_length=200)


class LinkData(BaseModel):
    url: str = Field("", max_length=1000)
    title: str = Field("", max_length=200)
    note: str = Field("", max_length=500)


class Card(BaseModel):
    front: str = Field("", max_length=500)
    back: str = Field("", max_length=1000)


class FlashcardsData(BaseModel):
    cards: list[Card] = Field(default_factory=lambda: [Card(front="Term", back="Meaning")], max_length=100)


class DividerData(BaseModel):
    pass


class QuizRef(BaseModel):
    quiz_id: Optional[int] = None


class AssignmentRef(BaseModel):
    assignment_id: Optional[int] = None


# ---- hooks for blocks that own a record ------------------------------------

def _quiz_create(db: Conn, course_id: int, data: dict) -> dict:
    data["quiz_id"] = db.insert("quizzes", course_id=course_id, title="Check your understanding")
    return data


def _quiz_copy(db: Conn, course_id: int, data: dict) -> dict:
    src = db.one("SELECT * FROM quizzes WHERE id = ?", data.get("quiz_id"))
    if not src:
        return _quiz_create(db, course_id, data)
    fields = {k: src[k] for k in ("title", "description", "pass_percent", "max_attempts", "time_limit_min", "shuffle", "show_answers")}
    new_id = db.insert("quizzes", course_id=course_id, **fields)
    for q in db.all("SELECT * FROM questions WHERE quiz_id = ? ORDER BY position", src["id"]):
        db.insert("questions", quiz_id=new_id, **{k: q[k] for k in ("type", "prompt", "options", "answer", "explanation", "points", "position")})
    return {"quiz_id": new_id}


def _quiz_delete(db: Conn, data: dict) -> None:
    if data.get("quiz_id"):
        db.run("DELETE FROM quizzes WHERE id = ?", data["quiz_id"])


def _asg_create(db: Conn, course_id: int, data: dict) -> dict:
    data["assignment_id"] = db.insert("assignments", course_id=course_id, title="Homework")
    return data


def _asg_copy(db: Conn, course_id: int, data: dict) -> dict:
    src = db.one("SELECT * FROM assignments WHERE id = ?", data.get("assignment_id"))
    if not src:
        return _asg_create(db, course_id, data)
    fields = {k: src[k] for k in ("title", "instructions", "due_at", "max_points", "allow_text", "allow_files", "allow_link")}
    return {"assignment_id": db.insert("assignments", course_id=course_id, **fields)}


def _asg_delete(db: Conn, data: dict) -> None:
    if data.get("assignment_id"):
        db.run("DELETE FROM assignments WHERE id = ?", data["assignment_id"])


# ---- the registry ------------------------------------------------------------

register(BlockType("text", "Text", TextData, "Paragraphs, headings, lists and links (Markdown)."))
register(BlockType("callout", "Callout", CalloutData, "A highlighted tip, note or warning."))
register(BlockType("code", "Code", CodeData, "A code example students can copy."))
register(BlockType("video", "Video", VideoData, "YouTube, Vimeo, RuTube or a direct video link."))
register(BlockType("image", "Image", ImageData, "An uploaded picture or diagram."))
register(BlockType("file", "File", FileData, "A file to download: slides, PDF, starter code."))
register(BlockType("link", "Link", LinkData, "A link to an article or tool, with a note."))
register(BlockType("flashcards", "Flashcards", FlashcardsData, "Cards students flip to memorise terms."))
register(BlockType("quiz", "Quiz", QuizRef, "Auto-graded questions with a pass mark.",
                   on_create=_quiz_create, on_copy=_quiz_copy, on_delete=_quiz_delete))
register(BlockType("assignment", "Homework", AssignmentRef, "A task students hand in for you to grade.",
                   on_create=_asg_create, on_copy=_asg_copy, on_delete=_asg_delete))
register(BlockType("divider", "Divider", DividerData, "A line between parts of the lesson."))


def validate(type_name: str, data: dict | None) -> dict:
    bt = REGISTRY[type_name]
    return bt.model.model_validate(data or {}).model_dump()


def catalog() -> list[dict]:
    return [{"type": b.name, "label": b.label, "description": b.description} for b in REGISTRY.values()]
