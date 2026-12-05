"""Quizzes (auto-graded) and homework assignments (teacher-graded)."""
from __future__ import annotations

import random
from datetime import datetime, timedelta, timezone
from typing import Any, Literal, Optional

from pydantic import BaseModel, Field

from ..db import dumps, loads, now
from ..http import Ctx, Router, bad, forbidden, not_found
from ..perm import STAFF, course_role, require_editor, require_staff
from ..security import utcnow

r = Router()


# ============================== quizzes =====================================

class QuizIn(BaseModel):
    title: Optional[str] = Field(None, min_length=1, max_length=150)
    description: Optional[str] = Field(None, max_length=2000)
    pass_percent: Optional[int] = Field(None, ge=0, le=100)
    max_attempts: Optional[int] = Field(None, ge=0, le=100)
    time_limit_min: Optional[int] = Field(None, ge=0, le=600)
    shuffle: Optional[bool] = None
    show_answers: Optional[bool] = None


class QuestionIn(BaseModel):
    type: Optional[Literal["single", "multiple", "truefalse", "short"]] = None
    prompt: Optional[str] = Field(None, max_length=5000)
    options: Optional[list[str]] = Field(None, max_length=12)
    answer: Any = None
    explanation: Optional[str] = Field(None, max_length=3000)
    points: Optional[int] = Field(None, ge=0, le=100)


class OrderIn(BaseModel):
    ids: list[int]


class SubmitIn(BaseModel):
    answers: dict[str, Any] = {}


DEFAULTS = {
    "single": (["Option A", "Option B", "Option C"], 0),
    "multiple": (["Option A", "Option B", "Option C"], [0]),
    "truefalse": ([], True),
    "short": ([], ["answer"]),
}


def _quiz(ctx: Ctx, quiz_id: int) -> dict:
    return ctx.db.one("SELECT * FROM quizzes WHERE id = ?", quiz_id) or not_found("This quiz")


def _question_out(q: dict, with_answer: bool) -> dict:
    out = {"id": q["id"], "type": q["type"], "prompt": q["prompt"], "options": loads(q["options"], []),
           "points": q["points"], "position": q["position"]}
    if with_answer:
        out["answer"] = loads(q["answer"])
        out["explanation"] = q["explanation"]
    return out


def _check_answer(qtype: str, options: list, answer: Any) -> Any:
    if qtype == "single":
        if not isinstance(answer, int) or not (0 <= answer < len(options)):
            bad("Mark the correct option.")
    elif qtype == "multiple":
        if not isinstance(answer, list) or not answer or any(not isinstance(a, int) or not (0 <= a < len(options)) for a in answer):
            bad("Mark at least one correct option.")
        answer = sorted(set(answer))
    elif qtype == "truefalse":
        if not isinstance(answer, bool):
            bad("Choose true or false as the answer.")
    elif qtype == "short":
        if isinstance(answer, str):
            answer = [a.strip() for a in answer.split("|")]
        if not isinstance(answer, list) or not [a for a in answer if str(a).strip()]:
            bad("Add at least one accepted answer.")
        answer = [str(a).strip() for a in answer if str(a).strip()][:20]
    return answer


def _norm(s: Any) -> str:
    return " ".join(str(s).strip().lower().split())


def _is_correct(qtype: str, answer: Any, given: Any) -> bool:
    if given is None:
        return False
    if qtype == "single":
        return given == answer
    if qtype == "multiple":
        return isinstance(given, list) and sorted(set(given)) == sorted(set(answer or []))
    if qtype == "truefalse":
        return given is answer or given == answer
    if qtype == "short":
        return _norm(given) in {_norm(a) for a in (answer or [])}
    return False


@r.get("/api/quizzes/{id:int}", auth="user")
def get_quiz(ctx: Ctx):
    quiz = _quiz(ctx, ctx.params["id"])
    role = course_role(ctx, quiz["course_id"])
    if role is None:
        forbidden("Enroll in this course to take the quiz.")
    staff = role in STAFF
    out = dict(quiz)
    qs = ctx.db.all("SELECT * FROM questions WHERE quiz_id = ? ORDER BY position, id", quiz["id"])
    out["question_count"] = len(qs)
    out["points"] = sum(q["points"] for q in qs)
    if staff:
        out["questions"] = [_question_out(q, True) for q in qs]
        out["stats"] = ctx.db.one("SELECT COUNT(*) AS attempts, COUNT(DISTINCT user_id) AS students, "
                                  "COALESCE(SUM(passed), 0) AS passed FROM quiz_attempts WHERE quiz_id = ? AND submitted_at IS NOT NULL",
                                  quiz["id"])
    atts = ctx.db.all("SELECT id, started_at, submitted_at, score, max_score, passed FROM quiz_attempts "
                      "WHERE quiz_id = ? AND user_id = ? ORDER BY id DESC", quiz["id"], ctx.uid)
    out["my_attempts"] = [a for a in atts if a["submitted_at"]]
    out["open_attempt"] = next((a["id"] for a in atts if not a["submitted_at"]), None)
    used = len(out["my_attempts"])
    out["attempts_left"] = None if not quiz["max_attempts"] else max(0, quiz["max_attempts"] - used)
    out["my_role"] = role
    return out


@r.patch("/api/quizzes/{id:int}", auth="user")
def edit_quiz(ctx: Ctx):
    quiz = _quiz(ctx, ctx.params["id"])
    require_editor(ctx, quiz["course_id"])
    data = ctx.fields(QuizIn)
    for k in ("shuffle", "show_answers"):
        if k in data and data[k] is not None:
            data[k] = 1 if data[k] else 0
    ctx.db.update("quizzes", quiz["id"], **{k: v for k, v in data.items() if v is not None})
    return get_quiz(ctx)


@r.post("/api/quizzes/{id:int}/questions", auth="user")
def add_question(ctx: Ctx):
    quiz = _quiz(ctx, ctx.params["id"])
    require_editor(ctx, quiz["course_id"])
    data = ctx.fields(QuestionIn)
    qtype = data.get("type") or "single"
    opts, ans = DEFAULTS[qtype]
    options = data.get("options") if data.get("options") is not None else opts
    answer = _check_answer(qtype, options, data["answer"] if data.get("answer") is not None else ans)
    ctx.db.insert("questions", quiz_id=quiz["id"], type=qtype, prompt=data.get("prompt") or "New question",
                  options=dumps(options), answer=dumps(answer), explanation=data.get("explanation") or "",
                  points=data.get("points") if data.get("points") is not None else 1,
                  position=ctx.db.next_position("questions", "quiz_id", quiz["id"]))
    return get_quiz(ctx)


def _question(ctx: Ctx) -> tuple[dict, dict]:
    q = ctx.db.one("SELECT * FROM questions WHERE id = ?", ctx.params["id"]) or not_found("This question")
    quiz = _quiz(ctx, q["quiz_id"])
    require_editor(ctx, quiz["course_id"])
    return q, quiz


@r.patch("/api/questions/{id:int}", auth="user")
def edit_question(ctx: Ctx):
    q, quiz = _question(ctx)
    data = ctx.fields(QuestionIn)
    qtype = data.get("type") or q["type"]
    if qtype != q["type"] and "answer" not in data:
        opts, ans = DEFAULTS[qtype]
        if qtype in ("single", "multiple"):
            current = loads(q["options"], [])
            data.setdefault("options", current if len(current) >= 2 else opts)
        else:
            data["options"] = []
        data["answer"] = ans
    options = data["options"] if data.get("options") is not None else loads(q["options"], [])
    answer = data["answer"] if "answer" in data else loads(q["answer"])
    if qtype in ("single", "multiple") and len(options) < 2:
        bad("Add at least two options.")
    if qtype == "single" and isinstance(answer, list):
        answer = answer[0] if answer else 0
    if qtype == "multiple" and isinstance(answer, int) and not isinstance(answer, bool):
        answer = [answer]
    if qtype in ("single", "multiple"):  # keep the answer inside the option list after deleting options
        if isinstance(answer, int) and not isinstance(answer, bool) and answer >= len(options):
            answer = 0
        if isinstance(answer, list):
            answer = [a for a in answer if isinstance(a, int) and a < len(options)] or [0]
    answer = _check_answer(qtype, options, answer)
    changes = {"type": qtype, "options": dumps(options), "answer": dumps(answer)}
    for k in ("prompt", "explanation", "points"):
        if data.get(k) is not None:
            changes[k] = data[k]
    ctx.db.update("questions", q["id"], **changes)
    return _question_out(ctx.db.one("SELECT * FROM questions WHERE id = ?", q["id"]), True)


@r.delete("/api/questions/{id:int}", auth="user")
def delete_question(ctx: Ctx):
    q, _ = _question(ctx)
    ctx.db.run("DELETE FROM questions WHERE id = ?", q["id"])


@r.put("/api/quizzes/{id:int}/questions/order", auth="user")
def reorder_questions(ctx: Ctx):
    quiz = _quiz(ctx, ctx.params["id"])
    require_editor(ctx, quiz["course_id"])
    ids = ctx.parse(OrderIn).ids
    own = {x["id"] for x in ctx.db.all("SELECT id FROM questions WHERE quiz_id = ?", quiz["id"])}
    if set(ids) != own:
        bad("The questions changed while you were editing. Reload and try again.")
    for i, qid in enumerate(ids):
        ctx.db.update("questions", qid, position=i)
    return get_quiz(ctx)


GRACE_SECONDS = 60   # allowance for slow networks after a quiz's time limit


def _deadline(att: dict, quiz: dict) -> datetime | None:
    if not quiz["time_limit_min"]:
        return None
    return datetime.fromisoformat(att["started_at"]) + timedelta(minutes=quiz["time_limit_min"])


def _expired(att: dict, quiz: dict) -> bool:
    end = _deadline(att, quiz)
    return bool(end and not att["submitted_at"] and utcnow() > end + timedelta(seconds=GRACE_SECONDS))


def _close_timed_out(ctx: Ctx, att: dict, quiz: dict) -> dict:
    """Time ran out (by more than the grace period): close the attempt with no answers and zero points."""
    points = {q["id"]: q["points"] for q in ctx.db.all("SELECT id, points FROM questions WHERE quiz_id = ?", quiz["id"])}
    max_score = sum(points.get(i, 0) for i in loads(att["question_order"], []))
    ctx.db.update("quiz_attempts", att["id"], submitted_at=now(), answers="{}", score=0, max_score=max_score,
                  passed=0, timed_out=1)
    return ctx.db.one("SELECT * FROM quiz_attempts WHERE id = ?", att["id"])


def _attempt_out(ctx: Ctx, att: dict, quiz: dict) -> dict:
    order = loads(att["question_order"], [])
    qs = {q["id"]: q for q in ctx.db.all("SELECT * FROM questions WHERE quiz_id = ?", quiz["id"])}
    questions = [qs[i] for i in order if i in qs]
    out = {"id": att["id"], "quiz_id": quiz["id"], "quiz_title": quiz["title"], "started_at": att["started_at"],
           "submitted_at": att["submitted_at"], "time_limit_min": quiz["time_limit_min"]}
    if not att["submitted_at"]:
        end = _deadline(att, quiz)
        # Seconds left by the server's clock, so a wrong clock on the student's computer doesn't matter.
        out["seconds_left"] = max(0, int((end - utcnow()).total_seconds())) if end else None
        out["questions"] = [_question_out(q, False) for q in questions]
        return out
    answers = loads(att["answers"], {})
    out.update(score=att["score"], max_score=att["max_score"], passed=bool(att["passed"]), timed_out=bool(att["timed_out"]),
               percent=round(100 * att["score"] / att["max_score"]) if att["max_score"] else 0,
               pass_percent=quiz["pass_percent"])
    show = bool(quiz["show_answers"]) or course_role(ctx, quiz["course_id"]) in STAFF
    res = []
    for q in questions:
        item = _question_out(q, show)
        item["given"] = answers.get(str(q["id"]))
        item["correct"] = _is_correct(q["type"], loads(q["answer"]), item["given"])
        res.append(item)
    out["questions"] = res
    return out


@r.post("/api/quizzes/{id:int}/attempts", auth="user")
def start_attempt(ctx: Ctx):
    quiz = _quiz(ctx, ctx.params["id"])
    role = course_role(ctx, quiz["course_id"])
    if role is None:
        forbidden("Enroll in this course to take the quiz.")
    open_att = ctx.db.one("SELECT * FROM quiz_attempts WHERE quiz_id = ? AND user_id = ? AND submitted_at IS NULL",
                          quiz["id"], ctx.uid)
    if open_att and _expired(open_att, quiz):
        _close_timed_out(ctx, open_att, quiz)   # can't be reopened after the time limit
        open_att = None
    if open_att:
        return _attempt_out(ctx, open_att, quiz)
    used = ctx.db.value("SELECT COUNT(*) AS n FROM quiz_attempts WHERE quiz_id = ? AND user_id = ? AND submitted_at IS NOT NULL",
                        quiz["id"], ctx.uid)
    if quiz["max_attempts"] and used >= quiz["max_attempts"] and role not in STAFF:
        bad("You have used all attempts for this quiz.")
    ids = [q["id"] for q in ctx.db.all("SELECT id FROM questions WHERE quiz_id = ? ORDER BY position, id", quiz["id"])]
    if not ids:
        bad("This quiz has no questions yet.")
    if quiz["shuffle"]:
        random.shuffle(ids)
    aid = ctx.db.insert("quiz_attempts", quiz_id=quiz["id"], user_id=ctx.uid, started_at=now(), question_order=dumps(ids))
    return _attempt_out(ctx, ctx.db.one("SELECT * FROM quiz_attempts WHERE id = ?", aid), quiz)


@r.get("/api/attempts/{id:int}", auth="user")
def get_attempt(ctx: Ctx):
    att = ctx.db.one("SELECT * FROM quiz_attempts WHERE id = ?", ctx.params["id"]) or not_found("This attempt")
    quiz = _quiz(ctx, att["quiz_id"])
    if att["user_id"] != ctx.uid and course_role(ctx, quiz["course_id"]) not in STAFF:
        forbidden()
    if _expired(att, quiz):
        att = _close_timed_out(ctx, att, quiz)
    return _attempt_out(ctx, att, quiz)


@r.post("/api/attempts/{id:int}/submit", auth="user")
def submit_attempt(ctx: Ctx):
    att = ctx.db.one("SELECT * FROM quiz_attempts WHERE id = ?", ctx.params["id"]) or not_found("This attempt")
    if att["user_id"] != ctx.uid:
        forbidden()
    if att["submitted_at"]:
        bad("This attempt was already submitted.")
    quiz = _quiz(ctx, att["quiz_id"])
    if _expired(att, quiz):
        return _attempt_out(ctx, _close_timed_out(ctx, att, quiz), quiz)   # answers after the time limit don't count
    given = ctx.parse(SubmitIn).answers
    qs = {q["id"]: q for q in ctx.db.all("SELECT * FROM questions WHERE quiz_id = ?", quiz["id"])}
    order = [i for i in loads(att["question_order"], []) if i in qs]
    score = max_score = 0
    clean = {}
    for qid in order:
        q = qs[qid]
        max_score += q["points"]
        val = given.get(str(qid))
        clean[str(qid)] = val
        if _is_correct(q["type"], loads(q["answer"]), val):
            score += q["points"]
    percent = 100 * score / max_score if max_score else 100
    ctx.db.update("quiz_attempts", att["id"], submitted_at=now(), answers=dumps(clean), score=score,
                  max_score=max_score, passed=1 if percent >= quiz["pass_percent"] else 0)
    return _attempt_out(ctx, ctx.db.one("SELECT * FROM quiz_attempts WHERE id = ?", att["id"]), quiz)


# ============================== assignments =================================

class AssignmentIn(BaseModel):
    title: Optional[str] = Field(None, min_length=1, max_length=150)
    instructions: Optional[str] = Field(None, max_length=20_000)
    due_at: Optional[str] = Field(None, max_length=40)
    max_points: Optional[int] = Field(None, ge=1, le=1000)
    allow_text: Optional[bool] = None
    allow_files: Optional[bool] = None
    allow_link: Optional[bool] = None


class SubmissionIn(BaseModel):
    text: str = Field("", max_length=50_000)
    link: str = Field("", max_length=1000)
    file_ids: list[int] = Field(default_factory=list, max_length=10)


class GradeIn(BaseModel):
    grade: Optional[int] = Field(None, ge=0)
    feedback: str = Field("", max_length=10_000)
    status: Literal["graded", "returned"] = "graded"


def _assignment(ctx: Ctx, aid: int) -> dict:
    return ctx.db.one("SELECT * FROM assignments WHERE id = ?", aid) or not_found("This homework")


def _files(ctx: Ctx, ids: list) -> list[dict]:
    out = []
    for fid in ids or []:
        f = ctx.db.one("SELECT id, name, mime, size FROM files WHERE id = ?", fid)
        if f:
            out.append(f)
    return out


def _submission_out(ctx: Ctx, s: dict | None, a: dict) -> dict | None:
    if not s:
        return None
    s = dict(s)
    s["files"] = _files(ctx, loads(s["files"], []))
    s["late"] = bool(a["due_at"] and s["submitted_at"] > a["due_at"])
    return s


@r.get("/api/assignments/{id:int}", auth="user")
def get_assignment(ctx: Ctx):
    a = _assignment(ctx, ctx.params["id"])
    role = course_role(ctx, a["course_id"])
    if role is None:
        forbidden("Enroll in this course to see the homework.")
    out = dict(a)
    out["my_role"] = role
    out["my_submission"] = _submission_out(
        ctx, ctx.db.one("SELECT * FROM submissions WHERE assignment_id = ? AND user_id = ?", a["id"], ctx.uid), a)
    if role in STAFF:
        out["stats"] = ctx.db.one(
            "SELECT COUNT(*) AS submitted, COALESCE(SUM(CASE WHEN status = 'graded' THEN 1 ELSE 0 END), 0) AS graded "
            "FROM submissions WHERE assignment_id = ?", a["id"])
        out["stats"]["students"] = ctx.db.value("SELECT COUNT(*) AS n FROM enrollments WHERE course_id = ?", a["course_id"])
    return out


@r.patch("/api/assignments/{id:int}", auth="user")
def edit_assignment(ctx: Ctx):
    a = _assignment(ctx, ctx.params["id"])
    require_editor(ctx, a["course_id"])
    data = ctx.fields(AssignmentIn)
    if "due_at" in data:
        if data["due_at"]:
            try:
                d = datetime.fromisoformat(data["due_at"].replace("Z", "+00:00"))
            except ValueError:
                bad("Due date must be a date like 2026-12-20T18:00.")
            if d.tzinfo is None:
                d = d.replace(tzinfo=timezone.utc)
            data["due_at"] = d.astimezone(timezone.utc).replace(microsecond=0).isoformat()
        else:
            data["due_at"] = None
    for k in ("allow_text", "allow_files", "allow_link"):
        if data.get(k) is not None:
            data[k] = 1 if data[k] else 0
    ctx.db.update("assignments", a["id"], **{k: v for k, v in data.items() if v is not None or k == "due_at"})
    return get_assignment(ctx)


@r.put("/api/assignments/{id:int}/submission", auth="user")
def submit(ctx: Ctx):
    a = _assignment(ctx, ctx.params["id"])
    if course_role(ctx, a["course_id"]) != "student":
        forbidden("Only enrolled students hand in homework.")
    data = ctx.parse(SubmissionIn)
    text = data.text.strip() if a["allow_text"] else ""
    link = data.link.strip() if a["allow_link"] else ""
    if link and not link.startswith(("http://", "https://")):
        bad("The link must start with http:// or https://")
    file_ids = data.file_ids if a["allow_files"] else []
    for fid in file_ids:
        f = ctx.db.one("SELECT owner_id, scope FROM files WHERE id = ?", fid)
        if not f or f["owner_id"] != ctx.uid or f["scope"] != "submission":
            bad("One of the files is missing. Upload it again.")
    if not (text or link or file_ids):
        bad("Add your answer, a link or a file before handing in.")
    existing = ctx.db.one("SELECT * FROM submissions WHERE assignment_id = ? AND user_id = ?", a["id"], ctx.uid)
    if existing and existing["status"] == "graded":
        bad("This homework is already graded. Ask your teacher to return it if you want to resubmit.")
    if existing:
        ctx.db.update("submissions", existing["id"], text=text, link=link, files=dumps(file_ids),
                      status="submitted", submitted_at=now())
    else:
        ctx.db.insert("submissions", assignment_id=a["id"], user_id=ctx.uid, text=text, link=link,
                      files=dumps(file_ids), status="submitted", submitted_at=now())
    return get_assignment(ctx)


@r.get("/api/assignments/{id:int}/submissions", auth="user")
def list_submissions(ctx: Ctx):
    a = _assignment(ctx, ctx.params["id"])
    require_staff(ctx, a["course_id"])
    students = ctx.db.all("SELECT u.id, u.name, u.email FROM enrollments e JOIN users u ON u.id = e.user_id "
                          "WHERE e.course_id = ? ORDER BY u.name", a["course_id"])
    subs = {s["user_id"]: s for s in ctx.db.all("SELECT * FROM submissions WHERE assignment_id = ?", a["id"])}
    rows = [{"student": st, "submission": _submission_out(ctx, subs.get(st["id"]), a)} for st in students]
    rank = {"submitted": 0, "returned": 2, "graded": 3}
    rows.sort(key=lambda x: (rank.get(x["submission"]["status"], 1) if x["submission"] else 1, x["student"]["name"]))
    return {"assignment": a, "rows": rows}


@r.post("/api/submissions/{id:int}/grade", auth="user")
def grade(ctx: Ctx):
    s = ctx.db.one("SELECT * FROM submissions WHERE id = ?", ctx.params["id"]) or not_found("This submission")
    a = _assignment(ctx, s["assignment_id"])
    require_staff(ctx, a["course_id"])
    data = ctx.parse(GradeIn)
    if data.status == "graded":
        if data.grade is None:
            bad("Enter a grade, or choose “Ask to revise”.")
        if data.grade > a["max_points"]:
            bad(f"The grade can't be more than {a['max_points']} points.")
    ctx.db.update("submissions", s["id"], grade=data.grade if data.status == "graded" else None,
                  feedback=data.feedback.strip(), status=data.status, graded_at=now(), graded_by=ctx.uid)
    return _submission_out(ctx, ctx.db.one("SELECT * FROM submissions WHERE id = ?", s["id"]), a)
