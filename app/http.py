"""The small framework every feature module uses.

    from ..http import Router, Ctx, bad, not_found
    r = Router()

    @r.get("/api/things/{id:int}", auth="user")
    def get_thing(ctx: Ctx):
        return ctx.db.one("SELECT * FROM things WHERE id = ?", ctx.params["id"]) or not_found()

Handlers are plain (synchronous) functions. They run in a worker thread with
their own database connection, which commits when they return. Returning a
dict or list sends JSON; returning a Starlette Response sends it as is.

auth: None (public, user may still be logged in), "user", "teacher" (teacher or
admin) or "admin".
"""
from __future__ import annotations

from typing import Any, Callable, Type, TypeVar

from pydantic import BaseModel, ValidationError
from starlette.concurrency import run_in_threadpool
from starlette.requests import Request
from starlette.responses import JSONResponse, Response
from starlette.routing import Route

from . import config
from .db import db
from .security import COOKIE, create_session, load_session, revoke_session

M = TypeVar("M", bound=BaseModel)


class ApiError(Exception):
    def __init__(self, status: int, message: str):
        super().__init__(message)
        self.status = status
        self.message = message


def bad(message: str) -> Any:
    raise ApiError(400, message)


def not_found(what: str = "This item") -> Any:
    raise ApiError(404, f"{what} was not found. It may have been deleted.")


def forbidden(message: str = "You don't have access to this.") -> Any:
    raise ApiError(403, message)


class Upload:
    def __init__(self, filename: str, content_type: str, data: bytes):
        self.filename = filename
        self.content_type = content_type
        self.data = data


class Ctx:
    def __init__(self, request: Request, body: dict, uploads: dict[str, Upload]):
        self.request = request
        self.params = dict(request.path_params)
        self.query = dict(request.query_params)
        self.body = body
        self.uploads = uploads
        self.user: dict | None = None
        self.db = None
        self.session: dict | None = None      # the current server-side session row
        self.login_user: dict | None = None   # set to log a user in (starts a new session)
        self.logout = False                   # set to end the current session
        self.session_token: str | None = None # new cookie value, set by the framework

    def parse(self, model: Type[M]) -> M:
        try:
            return model.model_validate(self.body or {})
        except ValidationError as e:
            err = e.errors()[0]
            field = ".".join(str(x) for x in err.get("loc", ())) or "request"
            raise ApiError(422, f"{field}: {err.get('msg', 'is not valid')}")

    def fields(self, model: Type[BaseModel]) -> dict:
        """For PATCH: only the fields the client actually sent, validated."""
        m = self.parse(model)
        return m.model_dump(exclude_unset=True)

    @property
    def uid(self) -> int:
        return int(self.user["id"]) if self.user else 0

    @property
    def is_admin(self) -> bool:
        return bool(self.user and self.user["role"] == "admin")


def _public_user(u: dict) -> dict:
    return {k: u[k] for k in ("id", "email", "name", "role", "bio", "is_active", "created_at")}


def _load_user(conn, token: str | None) -> tuple[dict | None, dict | None]:
    found = load_session(conn, token)
    return found if found else (None, None)


class Router:
    def __init__(self) -> None:
        self.routes: list[Route] = []

    def add(self, method: str, path: str, auth: str | None = None) -> Callable:
        def deco(fn: Callable[[Ctx], Any]) -> Callable:
            async def endpoint(request: Request) -> Response:
                try:
                    if method != "GET" and request.headers.get("x-requested-with") != "mt":
                        raise ApiError(403, "Missing request header. Reload the page and try again.")
                    body, uploads = await _read_body(request)
                    ctx = Ctx(request, body, uploads)
                    result = await run_in_threadpool(_run, fn, ctx, request, auth)
                except ApiError as e:
                    return JSONResponse({"error": e.message}, status_code=e.status)
                except ValidationError as e:
                    err = e.errors()[0]
                    field = ".".join(str(x) for x in err.get("loc", ())) or "value"
                    return JSONResponse({"error": f"{field}: {err.get('msg', 'is not valid')}"}, status_code=422)
                if isinstance(result, Response):
                    resp = result
                else:
                    resp = JSONResponse({"ok": True} if result is None else result)
                if ctx.session_token:
                    resp.set_cookie(COOKIE, ctx.session_token, max_age=config.SESSION_DAYS * 86400,
                                    httponly=True, samesite="lax", secure=config.COOKIE_SECURE, path="/")
                elif ctx.logout:
                    resp.delete_cookie(COOKIE, path="/")
                return resp

            self.routes.append(Route(path, endpoint, methods=[method], name=f"{method} {path}"))
            return fn
        return deco

    def get(self, path, auth=None): return self.add("GET", path, auth)
    def post(self, path, auth=None): return self.add("POST", path, auth)
    def put(self, path, auth=None): return self.add("PUT", path, auth)
    def patch(self, path, auth=None): return self.add("PATCH", path, auth)
    def delete(self, path, auth=None): return self.add("DELETE", path, auth)


def _run(fn, ctx: Ctx, request: Request, auth: str | None):
    with db.connect() as conn:
        ctx.db = conn
        ctx.user, ctx.session = _load_user(conn, request.cookies.get(COOKIE))
        if auth and not ctx.user:
            raise ApiError(401, "Please log in to continue.")
        if auth == "teacher" and ctx.user["role"] not in ("teacher", "admin"):
            raise ApiError(403, "Only teachers can do this.")
        if auth == "admin" and ctx.user["role"] != "admin":
            raise ApiError(403, "Only the platform admin can do this.")
        result = fn(ctx)
        if (ctx.logout or ctx.login_user) and ctx.session:
            revoke_session(conn, ctx.session["id"])   # logging in again also replaces the old session
        if ctx.login_user:
            ctx.session_token = create_session(conn, ctx.login_user["id"], request)
        return result


async def _read_body(request: Request) -> tuple[dict, dict[str, Upload]]:
    if request.method in ("GET", "HEAD"):
        return {}, {}
    ctype = request.headers.get("content-type", "")
    if ctype.startswith("multipart/form-data"):
        limit = config.MAX_UPLOAD_MB * 1024 * 1024
        form = await request.form(max_files=10, max_fields=50)
        body: dict = {}
        uploads: dict[str, Upload] = {}
        for key, val in form.multi_items():
            if hasattr(val, "read"):
                data = await val.read(limit + 1)
                if len(data) > limit:
                    raise ApiError(413, f"The file is larger than {config.MAX_UPLOAD_MB} MB.")
                uploads[key] = Upload(val.filename or "file", val.content_type or "application/octet-stream", data)
            else:
                body[key] = val
        return body, uploads
    raw = await request.body()
    if not raw:
        return {}, {}
    try:
        import json
        data = json.loads(raw)
    except ValueError:
        raise ApiError(400, "The request body is not valid JSON.")
    if not isinstance(data, dict):
        raise ApiError(400, "The request body must be a JSON object.")
    return data, {}


public_user = _public_user
