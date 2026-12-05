"""Sign up, log in, log out, profile — and team management for the admin."""
from __future__ import annotations

from typing import Literal, Optional

from pydantic import BaseModel, Field, field_validator

from starlette.responses import JSONResponse

from .. import config, mail
from ..db import now
from ..http import ApiError, Ctx, Router, bad, not_found, public_user
from ..security import (RESET_HOURS, burn_password_time, clear_events, client_ip, create_reset, find_reset,
                        hash_password, record_event, retry_after, revoke_session, revoke_user_sessions, utcnow, iso,
                        verify_password)

r = Router()


def _email(v: str) -> str:
    v = v.strip().lower()
    if "@" not in v or "." not in v.split("@")[-1] or len(v) > 200:
        raise ValueError("enter a valid email address")
    return v


class RegisterIn(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    email: str
    password: str = Field(min_length=8, max_length=200)

    @field_validator("email")
    @classmethod
    def check_email(cls, v: str) -> str:
        return _email(v)


class LoginIn(BaseModel):
    email: str
    password: str


class ProfileIn(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=100)
    bio: Optional[str] = Field(None, max_length=1000)
    current_password: Optional[str] = None
    new_password: Optional[str] = Field(None, min_length=8, max_length=200)


# Rate limits: (events allowed, window in minutes)
LOGIN_PER_ACCOUNT = (10, 15)
LOGIN_PER_IP = (30, 15)
SIGNUP_PER_IP = (10, 60)
FORGOT_PER_ACCOUNT = (3, 60)
FORGOT_PER_IP = (10, 60)
RESET_FAILS_PER_IP = (20, 60)


def _limit(ctx: Ctx, kind: str, key: str, rule: tuple[int, int], message: str) -> None:
    wait = retry_after(ctx.db, kind, key, *rule)
    if wait:
        raise ApiError(429, message.format(wait=f"{wait} minute{'s' if wait != 1 else ''}"))


def _too_many(minutes: str) -> str:
    return "Too many attempts. Try again in {wait}" + minutes


@r.post("/api/auth/register")
def register(ctx: Ctx):
    if not config.ALLOW_SIGNUP:
        raise ApiError(403, "Sign-up is closed. Ask the Academy for an invitation.")
    data = ctx.parse(RegisterIn)
    ip = client_ip(ctx.request)
    _limit(ctx, "signup_ip", ip, SIGNUP_PER_IP, _too_many("."))
    record_event(ctx.db, "signup_ip", ip)
    if ctx.db.one("SELECT id FROM users WHERE email = ?", data.email):
        bad("An account with this email already exists. Log in instead.")
    uid = ctx.db.insert("users", email=data.email, name=data.name.strip(),
                        password_hash=hash_password(data.password), role="student", created_at=now())
    user = ctx.db.one("SELECT * FROM users WHERE id = ?", uid)
    ctx.login_user = user
    return {"user": public_user(user)}


@r.post("/api/auth/login")
def login(ctx: Ctx):
    data = ctx.parse(LoginIn)
    email = data.email.strip().lower()[:200]
    ip = client_ip(ctx.request)
    _limit(ctx, "login_fail", email, LOGIN_PER_ACCOUNT, _too_many(", or reset your password."))
    _limit(ctx, "login_fail_ip", ip, LOGIN_PER_IP, _too_many("."))
    user = ctx.db.one("SELECT * FROM users WHERE email = ?", email)
    if user:
        ok = verify_password(data.password, user["password_hash"])
    else:
        burn_password_time(data.password)
        ok = False
    if not ok:
        # Returned (not raised) so the failed attempt is saved: errors roll the request back.
        record_event(ctx.db, "login_fail", email)
        record_event(ctx.db, "login_fail_ip", ip)
        return JSONResponse({"error": "The email or password is wrong."}, status_code=401)
    if not user["is_active"]:
        raise ApiError(403, "This account is turned off. Contact the Academy admin.")
    clear_events(ctx.db, "login_fail", email)
    ctx.login_user = user
    return {"user": public_user(user)}


@r.post("/api/auth/logout")
def logout(ctx: Ctx):
    ctx.logout = True


# ---- sessions ------------------------------------------------------------------

def _device(ua: str) -> str:
    ua = ua or ""
    os_name = next((n for k, n in (("Android", "Android"), ("iPhone", "iPhone"), ("iPad", "iPad"), ("Windows", "Windows"),
                                   ("Mac OS", "macOS"), ("Linux", "Linux")) if k in ua), "Unknown device")
    browser = next((n for k, n in (("Edg/", "Edge"), ("OPR/", "Opera"), ("YaBrowser", "Yandex Browser"), ("Firefox/", "Firefox"),
                                   ("Chrome/", "Chrome"), ("Safari/", "Safari")) if k in ua), "")
    return f"{browser} on {os_name}" if browser else os_name


@r.get("/api/auth/sessions", auth="user")
def list_sessions(ctx: Ctx):
    rows = ctx.db.all("SELECT * FROM sessions WHERE user_id = ? AND revoked_at IS NULL AND expires_at > ? "
                      "ORDER BY last_seen_at DESC", ctx.uid, iso(utcnow()))
    return {"sessions": [{"id": s["id"], "device": _device(s["user_agent"]), "ip": s["ip"], "created_at": s["created_at"],
                          "last_seen_at": s["last_seen_at"], "current": s["id"] == ctx.session["id"]} for s in rows]}


@r.delete("/api/auth/sessions/{id:int}", auth="user")
def end_session(ctx: Ctx):
    s = ctx.db.one("SELECT * FROM sessions WHERE id = ? AND user_id = ?", ctx.params["id"], ctx.uid) or not_found("This session")
    if s["id"] == ctx.session["id"]:
        ctx.logout = True
    else:
        revoke_session(ctx.db, s["id"])
    return list_sessions(ctx)


@r.post("/api/auth/sessions/others", auth="user")
def end_other_sessions(ctx: Ctx):
    revoke_user_sessions(ctx.db, ctx.uid, keep_id=ctx.session["id"])
    return list_sessions(ctx)


# ---- password reset ------------------------------------------------------------

class ForgotIn(BaseModel):
    email: str = Field(max_length=200)


class ResetIn(BaseModel):
    token: str = Field(min_length=10, max_length=200)
    password: str = Field(min_length=8, max_length=200)


def _reset_link(token: str, base: str) -> str:
    return f"{base}/#/reset?token={token}"


@r.post("/api/auth/forgot")
def forgot_password(ctx: Ctx):
    email = ctx.parse(ForgotIn).email.strip().lower()
    ip = client_ip(ctx.request)
    _limit(ctx, "forgot_ip", ip, FORGOT_PER_IP, _too_many("."))
    record_event(ctx.db, "forgot_ip", ip)
    sent_message = {"ok": True, "email_enabled": mail.enabled(),
                    "message": f"If an account uses this email, a reset link is on its way. It works for {RESET_HOURS} hours."}
    if retry_after(ctx.db, "forgot", email, *FORGOT_PER_ACCOUNT):
        return sent_message           # don't reveal anything; just stop sending more emails
    record_event(ctx.db, "forgot", email)
    user = ctx.db.one("SELECT * FROM users WHERE email = ?", email)
    if user and user["is_active"] and mail.enabled():
        token = create_reset(ctx.db, user["id"])
        mail.send(user["email"], f"Reset your {config.APP_NAME} password",
                  f"Hello {user['name']},\n\nSomeone (hopefully you) asked to reset the password for your "
                  f"{config.APP_NAME} account. To choose a new password, open this link within {RESET_HOURS} hours:\n\n"
                  f"{_reset_link(token, config.PUBLIC_URL)}\n\nIf you didn't ask for this, ignore this email; "
                  f"your password stays the same.\n")
    return sent_message


@r.post("/api/auth/reset")
def reset_password(ctx: Ctx):
    data = ctx.parse(ResetIn)
    ip = client_ip(ctx.request)
    _limit(ctx, "reset_fail_ip", ip, RESET_FAILS_PER_IP, _too_many("."))
    rec = find_reset(ctx.db, data.token)
    user = ctx.db.one("SELECT * FROM users WHERE id = ?", rec["user_id"]) if rec else None
    if not rec or not user or not user["is_active"]:
        record_event(ctx.db, "reset_fail_ip", ip)
        return JSONResponse({"error": "This reset link is invalid, already used or expired. Ask for a new one."}, status_code=400)
    ctx.db.update("users", user["id"], password_hash=hash_password(data.password))
    ctx.db.run("UPDATE password_resets SET used_at = ? WHERE id = ?", now(), rec["id"])
    revoke_user_sessions(ctx.db, user["id"])          # log out every device that used the old password
    clear_events(ctx.db, "login_fail", user["email"])
    user = ctx.db.one("SELECT * FROM users WHERE id = ?", user["id"])
    ctx.login_user = user
    return {"user": public_user(user)}


@r.post("/api/users/{id:int}/reset-link", auth="admin")
def admin_reset_link(ctx: Ctx):
    user = ctx.db.one("SELECT * FROM users WHERE id = ?", ctx.params["id"]) or not_found("This person")
    token = create_reset(ctx.db, user["id"], created_by=ctx.uid)
    base = config.PUBLIC_URL or str(ctx.request.base_url).rstrip("/")
    return {"link": _reset_link(token, base), "hours": RESET_HOURS, "email": user["email"]}


@r.get("/api/auth/me")
def me(ctx: Ctx):
    return {"user": public_user(ctx.user) if ctx.user else None}


@r.patch("/api/auth/me", auth="user")
def update_me(ctx: Ctx):
    data = ctx.fields(ProfileIn)
    changes = {}
    if "name" in data and data["name"]:
        changes["name"] = data["name"].strip()
    if "bio" in data and data["bio"] is not None:
        changes["bio"] = data["bio"]
    if data.get("new_password"):
        if not verify_password(data.get("current_password") or "", ctx.user["password_hash"]):
            bad("Your current password is wrong.")
        changes["password_hash"] = hash_password(data["new_password"])
    ctx.db.update("users", ctx.uid, **changes)
    if "password_hash" in changes:
        revoke_user_sessions(ctx.db, ctx.uid, keep_id=ctx.session["id"])  # sign out other devices
    user = ctx.db.one("SELECT * FROM users WHERE id = ?", ctx.uid)
    return {"user": public_user(user)}


# ---- team (admin) -------------------------------------------------------------

class NewUserIn(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    email: str
    password: str = Field(min_length=8, max_length=200)
    role: Literal["admin", "teacher", "student"] = "teacher"

    @field_validator("email")
    @classmethod
    def check_email(cls, v: str) -> str:
        return _email(v)


class EditUserIn(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=100)
    role: Optional[Literal["admin", "teacher", "student"]] = None
    is_active: Optional[bool] = None
    password: Optional[str] = Field(None, min_length=8, max_length=200)


@r.get("/api/users", auth="teacher")
def list_users(ctx: Ctx):
    role = ctx.query.get("role")
    q = (ctx.query.get("q") or "").strip().lower()
    sql = "SELECT * FROM users WHERE 1=1"
    args: list = []
    if role in ("admin", "teacher", "student"):
        sql += " AND role = ?"
        args.append(role)
    if q:
        sql += " AND (LOWER(name) LIKE ? OR LOWER(email) LIKE ?)"
        args += [f"%{q}%", f"%{q}%"]
    sql += " ORDER BY role, name LIMIT 300"
    rows = ctx.db.all(sql, *args)
    if not ctx.is_admin:  # teachers may look people up (to add them to a course) but see less
        return {"users": [{"id": u["id"], "name": u["name"], "email": u["email"], "role": u["role"]} for u in rows]}
    out = []
    for u in rows:
        pu = public_user(u)
        pu["courses_teaching"] = ctx.db.value("SELECT COUNT(*) AS n FROM course_staff WHERE user_id = ?", u["id"])
        pu["courses_learning"] = ctx.db.value("SELECT COUNT(*) AS n FROM enrollments WHERE user_id = ?", u["id"])
        out.append(pu)
    return {"users": out}


@r.post("/api/users", auth="admin")
def create_user(ctx: Ctx):
    data = ctx.parse(NewUserIn)
    if ctx.db.one("SELECT id FROM users WHERE email = ?", data.email):
        bad("Someone already uses this email.")
    uid = ctx.db.insert("users", email=data.email, name=data.name.strip(), role=data.role,
                        password_hash=hash_password(data.password), created_at=now())
    return {"user": public_user(ctx.db.one("SELECT * FROM users WHERE id = ?", uid))}


@r.patch("/api/users/{id:int}", auth="admin")
def edit_user(ctx: Ctx):
    uid = ctx.params["id"]
    user = ctx.db.one("SELECT * FROM users WHERE id = ?", uid) or not_found("This person")
    data = ctx.fields(EditUserIn)
    if uid == ctx.uid and (data.get("role") not in (None, "admin") or data.get("is_active") is False):
        bad("You can't remove your own admin access. Ask another admin.")
    changes = {}
    for k in ("name", "role"):
        if data.get(k):
            changes[k] = data[k]
    if data.get("is_active") is not None:
        changes["is_active"] = 1 if data["is_active"] else 0
    if data.get("password"):
        changes["password_hash"] = hash_password(data["password"])
    ctx.db.update("users", user["id"], **changes)
    if "password_hash" in changes or changes.get("is_active") == 0:
        revoke_user_sessions(ctx.db, user["id"])   # a new password or a turned-off account ends every session
    return {"user": public_user(ctx.db.one("SELECT * FROM users WHERE id = ?", uid))}
