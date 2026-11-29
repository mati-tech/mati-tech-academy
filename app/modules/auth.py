"""Sign up, log in, log out, profile — and team management for the admin."""
from __future__ import annotations

from typing import Literal, Optional

from pydantic import BaseModel, Field, field_validator

from .. import config
from ..db import now
from ..http import ApiError, Ctx, Router, bad, not_found, public_user
from ..security import hash_password, verify_password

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


@r.post("/api/auth/register")
def register(ctx: Ctx):
    if not config.ALLOW_SIGNUP:
        raise ApiError(403, "Sign-up is closed. Ask the Academy for an invitation.")
    data = ctx.parse(RegisterIn)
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
    user = ctx.db.one("SELECT * FROM users WHERE email = ?", data.email.strip().lower())
    if not user or not verify_password(data.password, user["password_hash"]):
        raise ApiError(401, "The email or password is wrong.")
    if not user["is_active"]:
        raise ApiError(403, "This account is turned off. Contact the Academy admin.")
    ctx.login_user = user
    return {"user": public_user(user)}


@r.post("/api/auth/logout")
def logout(ctx: Ctx):
    ctx.logout = True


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
    user = ctx.db.one("SELECT * FROM users WHERE id = ?", ctx.uid)
    if "password_hash" in changes:
        ctx.login_user = user  # refresh the session cookie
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
    return {"user": public_user(ctx.db.one("SELECT * FROM users WHERE id = ?", uid))}
