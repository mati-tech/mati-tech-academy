"""Passwords (PBKDF2-SHA256, standard library), server-side sessions, rate limits and reset tokens.

Sessions: the cookie holds a random token; the database keeps only its SHA-256 hash, so a
leaked database can't be used to log in, and a session can be ended on the server at any time
(log out, password change, account turned off).
"""
from __future__ import annotations

import hashlib
import hmac
import secrets
from datetime import datetime, timedelta, timezone

from . import config

COOKIE = "mt_session"
_ITER = 310_000
_SEEN_EVERY = timedelta(minutes=5)   # how often last_seen_at is refreshed


# ---- passwords -------------------------------------------------------------------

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


_DUMMY_HASH = hash_password(secrets.token_hex(8))


def burn_password_time(password: str) -> None:
    """Spend as long as a real check, so response times don't reveal which emails exist."""
    verify_password(password, _DUMMY_HASH)


# ---- time and tokens -----------------------------------------------------------------

def utcnow() -> datetime:
    return datetime.now(timezone.utc).replace(microsecond=0)


def iso(dt: datetime) -> str:
    return dt.isoformat()


def new_token() -> str:
    return secrets.token_urlsafe(32)


def token_hash(token: str) -> str:
    return hashlib.sha256(token.encode()).hexdigest()


def client_ip(request) -> str:
    """The visitor's address. Behind a proxy (Render), the first X-Forwarded-For entry.
    It can be faked, so per-IP limits are only a second layer after per-account limits."""
    if config.TRUST_PROXY:
        fwd = request.headers.get("x-forwarded-for", "")
        if fwd:
            return fwd.split(",")[0].strip()[:64]
    return (request.client.host if request.client else "")[:64]


# ---- sessions ----------------------------------------------------------------------

def create_session(conn, user_id: int, request) -> str:
    token = new_token()
    t = utcnow()
    conn.insert("sessions", token_hash=token_hash(token), user_id=user_id, created_at=iso(t), last_seen_at=iso(t),
                expires_at=iso(t + timedelta(days=config.SESSION_DAYS)), ip=client_ip(request),
                user_agent=(request.headers.get("user-agent") or "")[:300])
    conn.run("DELETE FROM sessions WHERE expires_at < ?", iso(t - timedelta(days=30)))   # keep the table small
    return token


def load_session(conn, token: str | None) -> tuple[dict, dict] | None:
    """(user, session) for a valid cookie, else None."""
    if not token or len(token) > 200:
        return None
    s = conn.one("SELECT * FROM sessions WHERE token_hash = ?", token_hash(token))
    t = utcnow()
    if not s or s["revoked_at"] or s["expires_at"] <= iso(t):
        return None
    u = conn.one("SELECT * FROM users WHERE id = ?", s["user_id"])
    if not u or not u["is_active"]:
        return None
    if s["last_seen_at"] <= iso(t - _SEEN_EVERY):
        conn.run("UPDATE sessions SET last_seen_at = ? WHERE id = ?", iso(t), s["id"])
    return u, s


def revoke_session(conn, session_id: int) -> None:
    conn.run("UPDATE sessions SET revoked_at = ? WHERE id = ? AND revoked_at IS NULL", iso(utcnow()), session_id)


def revoke_user_sessions(conn, user_id: int, keep_id: int | None = None) -> None:
    t = iso(utcnow())
    if keep_id:
        conn.run("UPDATE sessions SET revoked_at = ? WHERE user_id = ? AND revoked_at IS NULL AND id <> ?", t, user_id, keep_id)
    else:
        conn.run("UPDATE sessions SET revoked_at = ? WHERE user_id = ? AND revoked_at IS NULL", t, user_id)


# ---- rate limits -------------------------------------------------------------------

def record_event(conn, kind: str, key: str) -> None:
    t = utcnow()
    conn.insert("auth_events", kind=kind, key=key.lower()[:200], created_at=iso(t))
    conn.run("DELETE FROM auth_events WHERE created_at < ?", iso(t - timedelta(days=1)))


def retry_after(conn, kind: str, key: str, limit: int, window_min: int) -> int:
    """0 if allowed, otherwise the number of minutes until another try is allowed."""
    t = utcnow()
    since = iso(t - timedelta(minutes=window_min))
    rows = conn.all("SELECT created_at FROM auth_events WHERE kind = ? AND key = ? AND created_at >= ? ORDER BY created_at",
                    kind, key.lower()[:200], since)
    if len(rows) < limit:
        return 0
    oldest = datetime.fromisoformat(rows[len(rows) - limit]["created_at"])
    wait = (oldest + timedelta(minutes=window_min) - t).total_seconds()
    return max(1, int(wait // 60) + 1)


def clear_events(conn, kind: str, key: str) -> None:
    conn.run("DELETE FROM auth_events WHERE kind = ? AND key = ?", kind, key.lower()[:200])


# ---- password reset tokens ---------------------------------------------------------

RESET_HOURS = 2


def create_reset(conn, user_id: int, created_by: int | None = None) -> str:
    token = new_token()
    t = utcnow()
    conn.run("UPDATE password_resets SET used_at = ? WHERE user_id = ? AND used_at IS NULL", iso(t), user_id)  # one live link at a time
    conn.insert("password_resets", token_hash=token_hash(token), user_id=user_id, created_at=iso(t),
                expires_at=iso(t + timedelta(hours=RESET_HOURS)), created_by=created_by)
    return token


def find_reset(conn, token: str | None) -> dict | None:
    if not token or len(token) > 200:
        return None
    r = conn.one("SELECT * FROM password_resets WHERE token_hash = ?", token_hash(token))
    if not r or r["used_at"] or r["expires_at"] <= iso(utcnow()):
        return None
    return r
