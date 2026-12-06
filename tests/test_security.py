"""Security behaviour against a real server on a temporary SQLite database:
login rate limits, server-side sessions, password reset and the quiz time limit."""
from __future__ import annotations

import http.cookiejar
import json
import os
import socket
import sqlite3
import subprocess
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
ADMIN_PW = "test-admin-pass-1"


class Client:
    def __init__(self, base: str):
        self.base = base
        self.jar = http.cookiejar.CookieJar()
        self.op = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(self.jar))

    def call(self, method, path, body=None, expect=200):
        data = json.dumps(body).encode() if body is not None else None
        req = urllib.request.Request(self.base + path, data=data, method=method)
        req.add_header("X-Requested-With", "mt")
        if data is not None:
            req.add_header("Content-Type", "application/json")
        try:
            with self.op.open(req) as r:
                status, payload = r.status, r.read()
        except urllib.error.HTTPError as e:
            status, payload = e.code, e.read()
        assert status == expect, f"{method} {path} -> {status} (expected {expect}): {payload[:300]!r}"
        return json.loads(payload) if payload else None

    def login(self, email, password, expect=200):
        return self.call("POST", "/api/auth/login", {"email": email, "password": password}, expect=expect)

    def me(self):
        return self.call("GET", "/api/auth/me")["user"]

    def cookie(self):
        return next((c.value for c in self.jar if c.name == "mt_session"), None)

    def me_with_cookie(self, value):
        """Ask who is logged in, sending only the given cookie value (like a copied or stolen cookie)."""
        req = urllib.request.Request(self.base + "/api/auth/me", headers={"Cookie": f"mt_session={value}"})
        with urllib.request.urlopen(req) as r:
            return json.loads(r.read())["user"]


@pytest.fixture(scope="module")
def server(tmp_path_factory):
    data = tmp_path_factory.mktemp("sec")
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        port = s.getsockname()[1]
    env = {**os.environ, "DATA_DIR": str(data), "DATABASE_URL": f"sqlite:///{data / 'academy.db'}",
           "ADMIN_PASSWORD": ADMIN_PW, "CATALOG_AUTO_IMPORT": "false"}
    proc = subprocess.Popen([sys.executable, "run.py", "--demo", "--port", str(port)], cwd=ROOT, env=env,
                            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    base = f"http://127.0.0.1:{port}"
    for _ in range(100):
        try:
            urllib.request.urlopen(base + "/api/meta", timeout=1)
            break
        except OSError:
            time.sleep(0.2)
    else:
        proc.kill()
        raise RuntimeError("server did not start")
    yield base, data / "academy.db"
    proc.terminate()
    proc.wait(timeout=10)


def sql(dbfile, query, *args):
    con = sqlite3.connect(dbfile)
    try:
        rows = con.execute(query, args).fetchall()
        con.commit()
        return rows
    finally:
        con.close()


def register(base, email, password="long-enough-1"):
    c = Client(base)
    c.call("POST", "/api/auth/register", {"name": "Test", "email": email, "password": password})
    return c


def test_logout_ends_the_session_on_the_server(server):
    base, dbfile = server
    a = register(base, "logout@t.local")
    stolen = a.cookie()
    assert stolen and a.me()["email"] == "logout@t.local"
    assert sql(dbfile, "SELECT COUNT(*) FROM sessions WHERE token_hash = ?", stolen) == [(0,)]   # only the hash is stored
    assert Client(base).me_with_cookie(stolen)["email"] == "logout@t.local"   # control: a copied cookie works...
    a.call("POST", "/api/auth/logout")
    assert Client(base).me_with_cookie(stolen) is None                         # ...until logout ends it on the server
    assert Client(base).me_with_cookie("made-up-token") is None


def test_password_change_signs_out_other_devices(server):
    base, _ = server
    phone = register(base, "devices@t.local")
    laptop = Client(base)
    laptop.login("devices@t.local", "long-enough-1")
    sessions = laptop.call("GET", "/api/auth/sessions")["sessions"]
    assert len(sessions) == 2 and sum(s["current"] for s in sessions) == 1
    laptop.call("PATCH", "/api/auth/me", {"current_password": "long-enough-1", "new_password": "another-pass-2"})
    assert laptop.me() is not None                # the device that changed it stays logged in
    assert phone.me() is None                     # every other device is logged out
    phone.login("devices@t.local", "long-enough-1", expect=401)
    phone.login("devices@t.local", "another-pass-2")
    laptop.call("POST", "/api/auth/sessions/others")
    assert phone.me() is None and laptop.me() is not None


def test_failed_logins_are_rate_limited_per_account(server):
    base, _ = server
    register(base, "limit@t.local")
    c = Client(base)
    for _ in range(10):
        r = c.login("limit@t.local", "wrong-password", expect=401)
        assert r["error"] == "The email or password is wrong."
    blocked = c.login("limit@t.local", "long-enough-1", expect=429)   # even the right password waits
    assert "Try again in" in blocked["error"] and "reset your password" in blocked["error"]
    # An unknown email gets exactly the same answer as a wrong password.
    assert Client(base).login("nobody@t.local", "whatever-1", expect=401)["error"] == "The email or password is wrong."


def test_password_reset_link_is_single_use_and_logs_out_old_sessions(server):
    base, dbfile = server
    user = register(base, "reset@t.local")
    admin = Client(base)
    admin.login("admin@mati-tech.info", ADMIN_PW)
    uid = sql(dbfile, "SELECT id FROM users WHERE email = 'reset@t.local'")[0][0]
    link = admin.call("POST", f"/api/users/{uid}/reset-link")["link"]
    token = link.split("token=", 1)[1]
    assert "#/reset?token=" in link and len(token) > 30
    # Asking for a reset never reveals whether an account exists.
    a = Client(base).call("POST", "/api/auth/forgot", {"email": "reset@t.local"})
    b = Client(base).call("POST", "/api/auth/forgot", {"email": "ghost@t.local"})
    assert a["message"] == b["message"]
    fresh = Client(base)
    fresh.call("POST", "/api/auth/reset", {"token": token, "password": "brand-new-pass-3"})
    assert fresh.me()["email"] == "reset@t.local"
    assert user.me() is None                                                  # old sessions ended
    Client(base).call("POST", "/api/auth/reset", {"token": token, "password": "again-pass-4"}, expect=400)  # single use
    Client(base).login("reset@t.local", "long-enough-1", expect=401)
    Client(base).login("reset@t.local", "brand-new-pass-3")


def test_turning_an_account_off_ends_its_sessions(server):
    base, dbfile = server
    user = register(base, "off@t.local")
    admin = Client(base)
    admin.login("admin@mati-tech.info", ADMIN_PW)
    uid = sql(dbfile, "SELECT id FROM users WHERE email = 'off@t.local'")[0][0]
    admin.call("PATCH", f"/api/users/{uid}", {"is_active": False})
    assert user.me() is None
    open_sessions = sql(dbfile, "SELECT COUNT(*) FROM sessions WHERE user_id = ? AND revoked_at IS NULL", uid)
    assert open_sessions == [(0,)]


def test_quiz_time_limit_is_enforced_by_the_server(server):
    base, dbfile = server
    student = Client(base)
    student.login("student@demo.local", "demo-student-1")
    qid = sql(dbfile, "SELECT id FROM quizzes WHERE title = 'Variables check'")[0][0]
    sql(dbfile, "UPDATE quizzes SET time_limit_min = 5, max_attempts = 0 WHERE id = ?", qid)
    att = student.call("POST", f"/api/quizzes/{qid}/attempts")
    assert 290 <= att["seconds_left"] <= 300                     # the server's count, not the browser's clock

    # Within the limit: graded normally.
    res = student.call("POST", f"/api/attempts/{att['id']}/submit", {"answers": {}})
    assert res["timed_out"] is False

    # Started 10 minutes ago with a 5-minute limit: the answers don't count.
    att = student.call("POST", f"/api/quizzes/{qid}/attempts")
    old = (datetime.now(timezone.utc) - timedelta(minutes=10)).replace(microsecond=0).isoformat()
    sql(dbfile, "UPDATE quiz_attempts SET started_at = ? WHERE id = ?", old, att["id"])
    qs = sql(dbfile, "SELECT id, answer FROM questions WHERE quiz_id = ?", qid)
    perfect = {str(i): json.loads(a) for i, a in qs}
    late = student.call("POST", f"/api/attempts/{att['id']}/submit", {"answers": perfect})
    assert late["timed_out"] is True and late["score"] == 0 and late["passed"] is False

    # An expired open attempt can't be reopened; starting again closes it and gives a new one.
    att = student.call("POST", f"/api/quizzes/{qid}/attempts")
    sql(dbfile, "UPDATE quiz_attempts SET started_at = ? WHERE id = ?", old, att["id"])
    again = student.call("POST", f"/api/quizzes/{qid}/attempts")
    assert again["id"] != att["id"] and again["seconds_left"] > 0
    closed = sql(dbfile, "SELECT timed_out, submitted_at IS NOT NULL FROM quiz_attempts WHERE id = ?", att["id"])
    assert closed == [(1, 1)]

    # One minute of grace for slow networks: 30 seconds over the limit still counts.
    nearly = (datetime.now(timezone.utc) - timedelta(minutes=5, seconds=30)).replace(microsecond=0).isoformat()
    sql(dbfile, "UPDATE quiz_attempts SET started_at = ? WHERE id = ?", nearly, again["id"])
    ok = student.call("POST", f"/api/attempts/{again['id']}/submit", {"answers": perfect})
    assert ok["timed_out"] is False and ok["passed"] is True


def test_static_files_get_new_addresses_on_every_deploy(server):
    base, _ = server
    with urllib.request.urlopen(base + "/") as r:
        assert r.headers["Cache-Control"] == "no-cache"           # the page itself is always re-checked
        page = r.read().decode()
    import re
    found = re.findall(r'"(/static/v/([0-9a-f]{12})/(?:js/app\.js|css/app\.css))"', page)
    assert len(found) == 2 and len({v for _, v in found}) == 1
    for path, _ in found:                                         # current version: cache for a year
        with urllib.request.urlopen(base + path) as r:
            assert "immutable" in r.headers["Cache-Control"]
    version = found[0][1]
    # Modules import each other with relative paths, so they inherit the versioned prefix.
    with urllib.request.urlopen(f"{base}/static/v/{version}/js/theme.js") as r:
        assert "immutable" in r.headers["Cache-Control"]
    # Plain and outdated addresses still work but must be re-checked; unchanged files give a cheap 304.
    for path in ("/static/js/app.js", "/static/v/000000000000/js/app.js"):
        with urllib.request.urlopen(base + path) as r:
            assert r.headers["Cache-Control"] == "no-cache"
            etag = r.headers["ETag"]
        try:
            urllib.request.urlopen(urllib.request.Request(base + path, headers={"If-None-Match": etag}))
            raise AssertionError("expected 304 Not Modified")
        except urllib.error.HTTPError as e:
            assert e.code == 304
    with pytest.raises(urllib.error.HTTPError):                    # no escaping the web folder
        urllib.request.urlopen(f"{base}/static/v/{version}/../../app/config.py")
