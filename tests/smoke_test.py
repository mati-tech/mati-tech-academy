"""End-to-end API check using only the standard library.

    python run.py --demo --port 8765      (in one terminal, on a fresh data folder)
    python tests/smoke_test.py http://127.0.0.1:8765 <admin-password>

Walks through the teacher and student journeys and fails loudly on the first problem.
"""
import http.cookiejar
import json
import sys
import urllib.error
import urllib.request
import uuid

BASE = sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:8765"
ADMIN_PW = sys.argv[2] if len(sys.argv) > 2 else ""


class Client:
    def __init__(self):
        self.jar = http.cookiejar.CookieJar()
        self.op = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(self.jar))

    def call(self, method, path, body=None, expect=200, raw=None, ctype=None):
        data = raw if raw is not None else (json.dumps(body).encode() if body is not None else None)
        req = urllib.request.Request(BASE + path, data=data, method=method)
        req.add_header("X-Requested-With", "mt")
        if data is not None:
            req.add_header("Content-Type", ctype or "application/json")
        try:
            with self.op.open(req) as r:
                status, payload = r.status, r.read()
        except urllib.error.HTTPError as e:
            status, payload = e.code, e.read()
        if status != expect:
            raise AssertionError(f"{method} {path} -> {status} (expected {expect}): {payload[:300]!r}")
        try:
            return json.loads(payload) if payload else None
        except ValueError:
            return payload

    def upload(self, path, fields, filename, content, expect=200):
        b = uuid.uuid4().hex
        parts = []
        for k, v in fields.items():
            parts.append(f'--{b}\r\nContent-Disposition: form-data; name="{k}"\r\n\r\n{v}\r\n'.encode())
        parts.append(f'--{b}\r\nContent-Disposition: form-data; name="file"; filename="{filename}"\r\n'
                     f'Content-Type: text/plain\r\n\r\n'.encode() + content + b"\r\n")
        parts.append(f"--{b}--\r\n".encode())
        return self.call("POST", path, raw=b"".join(parts), ctype=f"multipart/form-data; boundary={b}", expect=expect)


def ok(msg):
    print("  ok ", msg)


def main():
    anon, teacher, student, admin = Client(), Client(), Client(), Client()

    meta = anon.call("GET", "/api/meta")
    assert any(t["type"] == "quiz" for t in meta["block_types"])
    ok(f"meta: {len(meta['block_types'])} block types")

    # ---- catalogue: divisions, search, outline courses ------------------------------
    divs = anon.call("GET", "/api/divisions")["divisions"]
    assert len(divs) == 50 and divs[0]["number"] == 1, len(divs)
    net = anon.call("GET", "/api/divisions/networking-telecommunications")
    assert net["courses"] and net["topic_groups"] and net["previous"]["number"] == 11
    anon.call("GET", "/api/divisions/no-such-school", expect=404)
    found = anon.call("GET", "/api/catalog?q=subnet")["items"] or anon.call("GET", "/api/catalog?q=networking")["items"]
    outline = next(c for c in found if c["slug"] == "networking-fundamentals")
    assert outline["status"] == "outline" and outline["outline_only"] and not outline["enrollable"] and outline["lessons"] > 0
    coming = anon.call("GET", "/api/catalog?availability=coming&level=beginner")
    assert coming["total"] >= 1 and all(c["status"] in ("planned", "outline") for c in coming["items"])
    assert anon.call("GET", "/api/catalog?division=cybersecurity")["items"][0]["division"]["slug"] == "cybersecurity"
    page = anon.call("GET", "/api/catalog?per_page=2&page=1")
    assert len(page["items"]) <= 2 and page["total"] >= 8 and "availability" in page["facets"]
    od = anon.call("GET", f"/api/courses/{outline['id']}")
    assert od["outcomes"] and od["prerequisites"][0]["slug"] == "computer-fundamentals"
    first_outline_lesson = od["sections"][0]["lessons"][0]["id"]
    anon.call("GET", f"/api/lessons/{first_outline_lesson}", expect=403)
    ok(f"catalogue: {len(divs)} schools, search, filters, outline course visible but locked")

    cat = anon.call("GET", "/api/courses")["courses"]
    assert any(c["title"] == "Python from zero" for c in cat), "demo course missing from catalog"
    assert all(c["status"] == "published" for c in cat)
    py = next(c for c in cat if c["title"] == "Python from zero")
    ok(f"catalog lists {len(cat)} published courses")

    detail = anon.call("GET", f"/api/courses/{py['id']}")
    first = detail["sections"][0]["lessons"][0]
    assert first["is_preview"] == 1
    anon.call("GET", f"/api/lessons/{first['id']}")
    locked = detail["sections"][1]["lessons"][0]
    anon.call("GET", f"/api/lessons/{locked['id']}", expect=403)
    ok("preview lesson open to visitors, others locked")

    anon.call("POST", "/api/auth/login", {"email": "x@y.z", "password": "nope"}, expect=401)
    anon.call("POST", "/api/courses", {"title": "x"}, expect=401)
    req = urllib.request.Request(BASE + "/api/auth/logout", data=b"{}", method="POST")
    try:
        urllib.request.urlopen(req)
        raise AssertionError("request without header must fail")
    except urllib.error.HTTPError as e:
        assert e.code == 403
    ok("auth and header checks")

    # ---- teacher builds a course ----------------------------------------------
    teacher.call("POST", "/api/auth/login", {"email": "teacher@demo.local", "password": "demo-teacher-1"})
    cid = teacher.call("POST", "/api/courses", {"title": "SQL for beginners", "summary": "Tables and queries"})["id"]
    course = teacher.call("GET", f"/api/courses/{cid}")
    assert course["my_role"] == "owner" and course["status"] == "draft"
    sec = course["sections"][0]
    sec2 = teacher.call("POST", f"/api/courses/{cid}/sections", {"title": "Queries"})
    lid = teacher.call("POST", f"/api/sections/{sec2['id']}/lessons", {"title": "SELECT"})["id"]
    lesson = teacher.call("GET", f"/api/lessons/{lid}")
    text_block = lesson["blocks"][0]
    teacher.call("PATCH", f"/api/blocks/{text_block['id']}", {"data": {"md": "## SELECT\nReads rows."}})
    code = teacher.call("POST", f"/api/lessons/{lid}/blocks", {"type": "code", "data": {"language": "sql", "code": "SELECT 1;"}})
    callout = teacher.call("POST", f"/api/lessons/{lid}/blocks", {"type": "callout", "after_id": text_block["id"]})
    order = [b["id"] for b in teacher.call("GET", f"/api/lessons/{lid}")["blocks"]]
    assert order == [text_block["id"], callout["id"], code["id"]], order
    teacher.call("PUT", f"/api/lessons/{lid}/blocks/order", {"ids": [code["id"], text_block["id"], callout["id"]]})
    teacher.call("POST", f"/api/lessons/{lid}/blocks", {"type": "nope"}, expect=400)
    teacher.call("PATCH", f"/api/blocks/{code['id']}", {"data": {"language": "x" * 99}}, expect=422)
    ok("sections, lessons, blocks: add, edit, insert-after, reorder, validation")

    qb = teacher.call("POST", f"/api/lessons/{lid}/blocks", {"type": "quiz"})
    qid = qb["data"]["quiz_id"]
    quiz = teacher.call("POST", f"/api/quizzes/{qid}/questions", {"type": "single", "prompt": "SELECT reads?",
                                                                 "options": ["rows", "files"], "answer": 0})
    q1 = quiz["questions"][0]["id"]
    quiz = teacher.call("POST", f"/api/quizzes/{qid}/questions", {"type": "short", "prompt": "Keyword to filter rows?",
                                                                 "answer": ["WHERE"], "points": 2})
    teacher.call("PATCH", f"/api/questions/{q1}", {"type": "multiple", "options": ["rows", "files", "columns"], "answer": [0, 2]})
    teacher.call("PATCH", f"/api/questions/{q1}", {"options": ["only one"]}, expect=400)
    teacher.call("PATCH", f"/api/quizzes/{qid}", {"pass_percent": 60, "max_attempts": 2, "title": "SQL check"})
    ab = teacher.call("POST", f"/api/lessons/{lid}/blocks", {"type": "assignment"})
    aid = ab["data"]["assignment_id"]
    teacher.call("PATCH", f"/api/assignments/{aid}", {"title": "Write 3 queries", "max_points": 20,
                                                      "due_at": "2030-01-01T18:00:00Z"})
    ok("quiz with questions and homework created from blocks")

    dup = teacher.call("POST", f"/api/lessons/{lid}/duplicate")["id"]
    dup_blocks = teacher.call("GET", f"/api/lessons/{dup}")["blocks"]
    dq = next(b for b in dup_blocks if b["type"] == "quiz")
    assert dq["data"]["quiz_id"] != qid and dq["quiz"]["questions"] == 2
    teacher.call("DELETE", f"/api/lessons/{dup}")
    teacher.call("GET", f"/api/quizzes/{dq['data']['quiz_id']}", expect=404)
    ok("duplicate lesson deep-copies quiz; delete cleans it up")

    outline = teacher.call("GET", f"/api/courses/{cid}")
    teacher.call("PUT", f"/api/courses/{cid}/outline", {"sections": [
        {"id": sec2["id"], "lessons": [lid] + [l["id"] for l in sec["lessons"]]}, {"id": sec["id"], "lessons": []}]})
    outline = teacher.call("GET", f"/api/courses/{cid}")
    assert outline["sections"][0]["id"] == sec2["id"] and len(outline["sections"][0]["lessons"]) == 2
    ok("outline reorder moves lessons across sections")

    f = teacher.upload("/api/files", {"scope": "course", "course_id": cid}, "notes.txt", b"hello")
    fb = teacher.call("POST", f"/api/lessons/{lid}/blocks", {"type": "file"})
    teacher.call("PATCH", f"/api/blocks/{fb['id']}", {"data": {"file_id": f["id"], "label": "Notes"}})
    teacher.upload("/api/files", {"scope": "course", "course_id": cid}, "x.exe", b"MZ", expect=400)
    ok("file upload and file block")

    for l in [lid] + [l["id"] for l in sec["lessons"]]:
        teacher.call("PATCH", f"/api/lessons/{l}", {"status": "published"})
    teacher.call("PATCH", f"/api/courses/{cid}", {"status": "published"})
    teacher.call("POST", f"/api/courses/{cid}/announcements", {"title": "Start", "body": "Welcome"})
    ok("published course and lessons, posted announcement")

    # ---- student learns --------------------------------------------------------
    email = f"s{uuid.uuid4().hex[:6]}@test.local"
    student.call("POST", "/api/auth/register", {"name": "Test Student", "email": email, "password": "short"}, expect=422)
    student.call("POST", "/api/auth/register", {"name": "Test Student", "email": email, "password": "long-enough-1"})
    student.call("POST", "/api/courses", {"title": "nope"}, expect=403)
    student.call("GET", f"/api/lessons/{lid}", expect=403)
    student.call("POST", f"/api/courses/{cid}/enroll")
    les = student.call("GET", f"/api/lessons/{lid}")
    assert les["can_edit"] is False
    student.call("PATCH", f"/api/blocks/{code['id']}", {"data": {"code": "hack"}}, expect=403)
    student.call("GET", f"/api/files/{f['id']}")
    ok("student registers, enrolls, opens lesson, can't edit, downloads material")

    qinfo = student.call("GET", f"/api/quizzes/{qid}")
    assert "questions" not in qinfo
    att = student.call("POST", f"/api/quizzes/{qid}/attempts")
    assert all("answer" not in q for q in att["questions"])
    res = student.call("POST", f"/api/attempts/{att['id']}/submit", {"answers": {str(q1): [2, 0], str(quiz["questions"][1]["id"]): "  where "}})
    assert res["score"] == 3 and res["passed"], res
    att2 = student.call("POST", f"/api/quizzes/{qid}/attempts")
    student.call("POST", f"/api/attempts/{att2['id']}/submit", {"answers": {}})
    student.call("POST", f"/api/quizzes/{qid}/attempts", expect=400)
    ok("quiz: no answers leaked, auto-graded 3/3, attempt limit enforced")

    sf = student.upload("/api/files", {"scope": "submission", "course_id": cid}, "hw.sql", b"SELECT * FROM t;")
    student.call("PUT", f"/api/assignments/{aid}/submission", {}, expect=400)
    student.call("PUT", f"/api/assignments/{aid}/submission", {"text": "SELECT 1;", "link": "ftp://x"}, expect=400)
    sub = student.call("PUT", f"/api/assignments/{aid}/submission", {"text": "SELECT 1;", "file_ids": [sf["id"]]})
    assert sub["my_submission"]["status"] == "submitted"
    anon2 = Client()
    anon2.call("POST", "/api/auth/register", {"name": "Other", "email": f"o{uuid.uuid4().hex[:6]}@t.local", "password": "long-enough-1"})
    anon2.call("GET", f"/api/files/{sf['id']}", expect=403)
    student.call("POST", f"/api/lessons/{lid}/complete")
    student.call("POST", f"/api/lessons/{lid}/comments", {"body": "Is SELECT case-sensitive?"})
    dash = student.call("GET", "/api/dashboard")
    mine = next(c for c in dash["courses"] if c["id"] == cid)
    assert mine["progress"]["done"] == 1 and dash["announcements"]
    ok("homework handed in with file (private), lesson completed, question asked, dashboard")

    # ---- teacher grades ----------------------------------------------------------
    q = teacher.call("GET", "/api/teach/queue")["queue"]
    item = next(x for x in q if x["assignment_id"] == aid)
    teacher.call("GET", f"/api/files/{sf['id']}")
    teacher.call("POST", f"/api/submissions/{item['id']}/grade", {"grade": 99, "feedback": "x"}, expect=400)
    teacher.call("POST", f"/api/submissions/{item['id']}/grade", {"status": "returned", "feedback": "Add a WHERE clause."})
    student.call("PUT", f"/api/assignments/{aid}/submission", {"text": "SELECT 1 WHERE 1=1;"})
    teacher.call("POST", f"/api/submissions/{item['id']}/grade", {"grade": 18, "feedback": "Good."})
    student.call("PUT", f"/api/assignments/{aid}/submission", {"text": "again"}, expect=400)
    gb = teacher.call("GET", f"/api/courses/{cid}/gradebook")
    row = gb["rows"][0]
    assert row["assignments"][0]["grade"] == 18 and row["quizzes"][0]["passed"]
    mg = student.call("GET", f"/api/courses/{cid}/my-grades")
    assert mg["row"]["assignments"][0]["grade"] == 18
    student.call("GET", f"/api/courses/{cid}/gradebook", expect=403)
    ok("grading: return for revision, regrade, gradebook and my grades")

    # ---- admin manages the team ----------------------------------------------------
    if ADMIN_PW:
        admin.call("POST", "/api/auth/login", {"email": "admin@mati-tech.info", "password": ADMIN_PW})
        new = admin.call("POST", "/api/users", {"name": "Hired Teacher", "email": f"t{uuid.uuid4().hex[:5]}@t.local",
                                                "password": "teacher-pass-1", "role": "teacher"})["user"]
        teacher.call("POST", f"/api/courses/{cid}/staff", {"email": new["email"], "role": "assistant"})
        t2 = Client()
        t2.call("POST", "/api/auth/login", {"email": new["email"], "password": "teacher-pass-1"})
        t2.call("GET", f"/api/courses/{cid}/gradebook")
        t2.call("PATCH", f"/api/blocks/{code['id']}", {"data": {"code": "x"}}, expect=403)
        admin.call("PATCH", f"/api/users/{new['id']}", {"is_active": False})
        t2.call("GET", "/api/teach/queue", expect=401)
        subjects = admin.call("GET", "/api/subjects")["subjects"]
        s = admin.call("POST", "/api/subjects", {"name": "Robotics", "color": "#1AA3A3"})
        admin.call("DELETE", f"/api/subjects/{s['id']}")
        ok(f"admin: hired a teacher, assistant can grade but not edit, deactivated; {len(subjects)} subjects")

    # ---- course metadata, statuses, schools ---------------------------------------
    meta = teacher.call("PATCH", f"/api/courses/{cid}", {
        "slug": "sql-for-beginners-qa", "division_id": next(d["id"] for d in divs if d["slug"] == "database-systems"),
        "level": "orientation", "outcomes": ["Write a SELECT", "  ", "Join two tables"], "tools": ["PostgreSQL"],
        "tags": ["SQL", "sql", "Databases"], "duration_min_hours": 5, "duration_max_hours": 8, "audience": "Beginners"})
    assert meta["slug"] == "sql-for-beginners-qa" and meta["outcomes"] == ["Write a SELECT", "Join two tables"]
    assert meta["tags"] == ["databases", "sql"] and meta["division"]["slug"] == "database-systems"
    teacher.call("PATCH", f"/api/courses/{cid}", {"slug": "linux-fundamentals"}, expect=400)
    teacher.call("PATCH", f"/api/courses/{cid}", {"duration_min_hours": 9, "duration_max_hours": 3}, expect=400)
    teacher.call("PATCH", f"/api/courses/{cid}", {"status": "archived"}, expect=422)
    hits = anon.call("GET", "/api/catalog?tag=sql")["items"]
    assert any(c["id"] == cid for c in hits), "published course with tag should be searchable"
    teacher.call("PATCH", f"/api/courses/{cid}", {"status": "retired"})
    assert not any(c["id"] == cid for c in anon.call("GET", "/api/catalog?tag=sql")["items"])
    student.call("GET", f"/api/courses/{cid}")
    student.call("GET", f"/api/lessons/{lid}")
    other = Client()
    other.call("POST", "/api/auth/register", {"name": "Late", "email": f"l{uuid.uuid4().hex[:6]}@t.local", "password": "long-enough-1"})
    other.call("GET", f"/api/courses/{cid}", expect=404)
    other.call("POST", f"/api/courses/{cid}/enroll", expect=400)
    teacher.call("PATCH", f"/api/courses/{cid}", {"status": "review"})
    student.call("GET", f"/api/courses/{cid}", expect=404)
    ok("course metadata (slug, school, outcomes, tags, duration); retired keeps enrolled students, review hides")

    if ADMIN_PW:
        d = admin.call("POST", "/api/divisions", {"slug": "qa-school", "name": "QA School"})
        assert d["number"] == 51 and d["managed"] is False
        admin.call("POST", "/api/divisions", {"slug": "qa-school", "name": "Again"}, expect=400)
        teacher.call("POST", "/api/divisions", {"slug": "x", "name": "x"}, expect=403)
        e = admin.call("PATCH", f"/api/divisions/{divs[0]['id']}", {"summary": "Edited by the admin."})
        assert e["managed"] is False and e["summary"] == "Edited by the admin."
        ok("admin creates and edits schools; edited schools are protected from the import")

    teacher.call("DELETE", f"/api/courses/{cid}")
    teacher.call("GET", f"/api/courses/{cid}", expect=404)
    ok("course deleted")

    # Security: server-side sessions, failed-login limits, password reset.
    email = f"sec{uuid.uuid4().hex[:6]}@t.local"
    a, b = Client(), Client()
    a.call("POST", "/api/auth/register", {"name": "Sec", "email": email, "password": "long-enough-1"})
    b.call("POST", "/api/auth/login", {"email": email, "password": "long-enough-1"})
    assert len(a.call("GET", "/api/auth/sessions")["sessions"]) == 2
    a.call("POST", "/api/auth/sessions/others")
    assert b.call("GET", "/api/auth/me")["user"] is None and a.call("GET", "/api/auth/me")["user"]["email"] == email
    a.call("POST", "/api/auth/logout")
    assert a.call("GET", "/api/auth/me")["user"] is None
    bad = Client()
    for _ in range(10):
        bad.call("POST", "/api/auth/login", {"email": email, "password": "wrong-password"}, expect=401)
    bad.call("POST", "/api/auth/login", {"email": email, "password": "long-enough-1"}, expect=429)
    r1 = Client().call("POST", "/api/auth/forgot", {"email": email})
    r2 = Client().call("POST", "/api/auth/forgot", {"email": "nobody@t.local"})
    assert r1["message"] == r2["message"]
    Client().call("POST", "/api/auth/reset", {"token": "not-a-real-token-123", "password": "long-enough-2"}, expect=400)
    ok("sessions end on the server; failed logins are limited; reset never reveals accounts")

    # Learning paths, skills and prerequisites.
    paths = anon.call("GET", "/api/paths")["paths"]
    assert len(paths) >= 70 and all(p["steps_total"] >= 2 and p["area"] for p in paths)
    be = anon.call("GET", "/api/paths/backend-engineer")
    assert be["steps"][0]["course"]["slug"] == "computer-fundamentals" and be["skills"] and be["entry"] and be["related"]
    unbuilt = next(p["slug"] for p in paths if p["steps_open"] < p["steps_total"])
    steps = anon.call("GET", f"/api/paths/{unbuilt}")["steps"]
    assert any(s["state"] == "coming" or not (s["course"] or {}).get("enrollable") for s in steps)   # not-yet-built course
    anon.call("GET", "/api/paths/no-such-path", expect=404)
    anon.call("POST", "/api/paths/backend-engineer/follow", expect=401)
    if ADMIN_PW:
        boss = Client()
        boss.call("POST", "/api/auth/login", {"email": "admin@mati-tech.info", "password": ADMIN_PW})
        cf = anon.call("GET", "/api/paths/backend-engineer")["steps"][0]["course"]["id"]
        boss.call("PATCH", f"/api/courses/{cf}", {"status": "published", "publish_lessons": True})
        learner = Client()
        learner.call("POST", "/api/auth/register", {"name": "Path", "email": f"path{uuid.uuid4().hex[:6]}@t.local", "password": "long-enough-1"})
        assert learner.call("POST", "/api/paths/backend-engineer/follow")["following"]
        learner.call("POST", f"/api/courses/{cf}/enroll")
        lessons = [l for s in learner.call("GET", f"/api/courses/{cf}")["sections"] for l in s["lessons"]]
        for l in lessons:
            learner.call("POST", f"/api/lessons/{l['id']}/complete")
        dash = learner.call("GET", "/api/dashboard")
        mine = next(p for p in dash["paths"] if p["slug"] == "backend-engineer")
        assert mine["steps_done"] == 1 and mine["percent"] > 0 and dash["skills"]["earned_count"] >= 3
        linux = next(s for s in be["steps"] if s["course"] and s["course"]["slug"] == "linux-fundamentals")["course"]["id"]
        detail = learner.call("GET", f"/api/courses/{linux}")
        assert detail["prerequisites"][0]["done"] and detail["skills"] and detail["paths"]
        boss.call("PATCH", f"/api/courses/{cf}", {"prerequisites": ["linux-fundamentals"]}, expect=400)   # loop
        boss.call("PATCH", f"/api/courses/{cf}", {"prerequisites": ["computer-fundamentals"]}, expect=400) # itself
        boss.call("PATCH", f"/api/courses/{linux}", {"prerequisites": ["no-such-course"]}, expect=400)
        boss.call("PATCH", f"/api/courses/{linux}", {"prerequisites": ["computer-fundamentals", "networking-fundamentals"]})
        assert boss.call("GET", f"/api/courses/{linux}")["prerequisite_slugs"] == ["computer-fundamentals", "networking-fundamentals"]
        learner.call("DELETE", "/api/paths/backend-engineer/follow")
        assert not learner.call("GET", "/api/dashboard")["paths"]
    ok("learning paths, follow and progress, skills earned, prerequisite loops refused")
    print("\nAll checks passed.")


if __name__ == "__main__":
    main()
