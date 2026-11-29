"""File uploads: lesson materials (visible to the course) and homework files (private)."""
from __future__ import annotations

import mimetypes
import secrets
from pathlib import Path
from urllib.parse import quote

from starlette.responses import FileResponse, Response

from .. import config
from ..db import now
from ..http import Ctx, Router, bad, forbidden, not_found
from ..perm import STAFF, course_role, require_editor

r = Router()

INLINE = {"image/png", "image/jpeg", "image/gif", "image/webp", "application/pdf", "video/mp4", "audio/mpeg"}
BLOCKED = {".exe", ".bat", ".cmd", ".com", ".msi", ".scr", ".ps1", ".vbs", ".jar", ".apk", ".dll"}


@r.post("/api/files", auth="user")
def upload(ctx: Ctx):
    up = ctx.uploads.get("file")
    if not up or not up.data:
        bad("Choose a file to upload.")
    name = Path(up.filename).name[:200] or "file"
    ext = Path(name).suffix.lower()
    if ext in BLOCKED:
        bad("This file type can't be uploaded. Zip it first.")
    scope = ctx.body.get("scope", "course")
    course_id = int(ctx.body.get("course_id") or 0)
    if scope == "course":
        require_editor(ctx, course_id)
    elif scope == "submission":
        if course_role(ctx, course_id) is None:
            forbidden("Enroll in this course to upload homework.")
    else:
        bad("Unknown upload type.")
    mime = up.content_type if up.content_type != "application/octet-stream" else (mimetypes.guess_type(name)[0] or up.content_type)
    extra = {}
    if config.FILE_STORAGE == "db":
        stored = ""
        extra["content"] = up.data
    else:
        stored = secrets.token_hex(16) + ext
        (config.UPLOAD_DIR / stored).write_bytes(up.data)
    fid = ctx.db.insert("files", owner_id=ctx.uid, course_id=course_id, scope=scope, name=name, stored_name=stored,
                        mime=mime, size=len(up.data), created_at=now(), **extra)
    return {"id": fid, "name": name, "mime": mime, "size": len(up.data)}


@r.get("/api/files/{id:int}", auth="user")
def download(ctx: Ctx):
    f = ctx.db.one("SELECT * FROM files WHERE id = ?", ctx.params["id"]) or not_found("This file")
    role = course_role(ctx, f["course_id"]) if f["course_id"] else None
    if f["scope"] == "submission":
        if f["owner_id"] != ctx.uid and role not in STAFF:
            forbidden()
    elif role is None and not ctx.db.one(
            "SELECT 1 AS x FROM lessons l JOIN courses c ON c.id = l.course_id "
            "WHERE l.course_id = ? AND l.is_preview = 1 AND c.status = 'published'", f["course_id"]):
        forbidden("Enroll in this course to download its files.")
    inline = f["mime"] in INLINE
    media = f["mime"] if inline else "application/octet-stream"
    headers = {"X-Content-Type-Options": "nosniff", "Cache-Control": "private, max-age=3600"}
    if f.get("content") is not None:
        quoted = quote(f["name"])
        headers["Content-Disposition"] = f"{'inline' if inline else 'attachment'}; filename*=utf-8''{quoted}"
        return Response(bytes(f["content"]), media_type=media, headers=headers)
    path = config.UPLOAD_DIR / f["stored_name"]
    if not f["stored_name"] or not path.exists():
        not_found("This file")
    return FileResponse(path, media_type=media, filename=f["name"],
                        content_disposition_type="inline" if inline else "attachment", headers=headers)
