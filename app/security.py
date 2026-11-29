"""Passwords (PBKDF2-SHA256, standard library) and session tokens (signed JWT in an httpOnly cookie)."""
from __future__ import annotations

import hashlib
import hmac
import secrets
import time

import jwt

from . import config

COOKIE = "mt_session"
_ITER = 310_000


def hash_password(password: str) -> str:
    salt = secrets.token_hex(16)
    dk = hashlib.pbkdf2_hmac("sha256", password.encode(), salt.encode(), _ITER)
    return f"pbkdf2_sha256${_ITER}${salt}${dk.hex()}"


def verify_password(password: str, stored: str) -> bool:
    try:
        algo, it, salt, digest = stored.split("$")
        if algo != "pbkdf2_sha256":
            return False
        dk = hashlib.pbkdf2_hmac("sha256", password.encode(), salt.encode(), int(it))
        return hmac.compare_digest(dk.hex(), digest)
    except (ValueError, TypeError):
        return False


def _pv(password_hash: str) -> str:
    # Changes whenever the password changes, so old sessions stop working.
    return hashlib.sha256(password_hash.encode()).hexdigest()[:12]


def make_token(user: dict) -> str:
    payload = {
        "sub": str(user["id"]),
        "pv": _pv(user["password_hash"]),
        "exp": int(time.time()) + config.SESSION_DAYS * 86400,
    }
    return jwt.encode(payload, config.SECRET_KEY, algorithm="HS256")


def read_token(token: str | None) -> dict | None:
    if not token:
        return None
    try:
        return jwt.decode(token, config.SECRET_KEY, algorithms=["HS256"])
    except jwt.PyJWTError:
        return None


def token_matches(payload: dict, user: dict) -> bool:
    return payload.get("pv") == _pv(user["password_hash"])
