"""mati-tech Academy — application entry point.  Run:  python run.py"""
from __future__ import annotations

import secrets
from contextlib import asynccontextmanager

from starlette.applications import Starlette
from starlette.concurrency import run_in_threadpool
from starlette.middleware import Middleware
from starlette.middleware.gzip import GZipMiddleware
from starlette.responses import FileResponse, JSONResponse
from starlette.routing import Mount, Route
from starlette.staticfiles import StaticFiles

from . import blocks, config, mail
from .db import db, now
from .modules import ALL
from .security import hash_password

WEB = config.ROOT / "web"

CSP = ("default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline' https://fonts.googleapis.com; "
       "font-src 'self' https://fonts.gstatic.com; img-src 'self' data: https:; media-src 'self' https:; "
       "frame-src https://www.youtube-nocookie.com https://player.vimeo.com https://rutube.ru; "
       "connect-src 'self'; frame-ancestors 'self'; base-uri 'self'; form-action 'self'")


class SecurityHeaders:
    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http":
            return await self.app(scope, receive, send)

        async def send_wrapper(message):
            if message["type"] == "http.response.start":
                headers = message.setdefault("headers", [])
                headers += [(b"content-security-policy", CSP.encode()), (b"x-frame-options", b"SAMEORIGIN"),
                            (b"referrer-policy", b"strict-origin-when-cross-origin"),
                            (b"x-content-type-options", b"nosniff")]
            await send(message)
        await self.app(scope, receive, send_wrapper)


def ensure_admin() -> None:
    with db.connect() as c:
        if c.value("SELECT COUNT(*) AS n FROM users WHERE role = 'admin'"):
            return
        password = config.ADMIN_PASSWORD or secrets.token_urlsafe(10)
        c.insert("users", email=config.ADMIN_EMAIL.lower(), name="Admin", role="admin",
                 password_hash=hash_password(password), created_at=now())
        print("\n" + "=" * 60)
        print(f"  Admin account created: {config.ADMIN_EMAIL}")
        if not config.ADMIN_PASSWORD:
            print(f"  Password: {password}")
            print("  Change it after your first login (Profile page).")
        print("=" * 60 + "\n")


@asynccontextmanager
async def lifespan(app):
    if config.ON_RENDER and not db.is_pg:
        print("WARNING: running on Render with SQLite. The database and uploads are wiped on every deploy. "
              "Set DATABASE_URL to a Render PostgreSQL database.")
    db.migrate()
    ensure_admin()
    if config.CATALOG_AUTO_IMPORT:
        from .curriculum import CatalogError, import_catalog
        try:
            await run_in_threadpool(import_catalog)
        except CatalogError as e:
            print("WARNING: curriculum catalogue not imported:\n" + str(e))
    yield


class RevalidatingStatic(StaticFiles):
    """Static files that browsers must re-check on every visit.

    The check is cheap: an unchanged file comes back as 304 Not Modified
    (ETag / Last-Modified), and a changed file is downloaded straight away,
    so a new deploy shows up without a hard refresh."""

    def file_response(self, *args, **kwargs):
        response = super().file_response(*args, **kwargs)
        response.headers["Cache-Control"] = "no-cache"
        return response


async def meta(request):
    return JSONResponse({"app_name": config.APP_NAME, "allow_signup": config.ALLOW_SIGNUP,
                         "max_upload_mb": config.MAX_UPLOAD_MB, "block_types": blocks.catalog(),
                         "reset_email": mail.enabled()})


async def spa(request):
    return FileResponse(WEB / "index.html", headers={"Cache-Control": "no-cache"})


async def api_404(request):
    return JSONResponse({"error": "Unknown API address."}, status_code=404)


def create_app() -> Starlette:
    routes = [Route("/api/meta", meta)]
    for module in ALL:
        routes += module.r.routes
    routes += [
        Route("/api/{rest:path}", api_404, methods=["GET", "POST", "PUT", "PATCH", "DELETE"]),
        Mount("/static", RevalidatingStatic(directory=WEB), name="static"),
        Route("/", spa),
    ]
    return Starlette(routes=routes, lifespan=lifespan,
                     middleware=[Middleware(SecurityHeaders), Middleware(GZipMiddleware, minimum_size=800)])


app = create_app()
