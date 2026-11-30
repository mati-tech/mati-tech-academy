"""Settings, read from environment variables (or a .env file next to run.py)."""
import os
import secrets
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def _load_dotenv() -> None:
    env = ROOT / ".env"
    if not env.exists():
        return
    for line in env.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, v = line.split("=", 1)
        os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))


_load_dotenv()

APP_NAME = os.getenv("APP_NAME", "mati-tech Academy")
DATA_DIR = Path(os.getenv("DATA_DIR", ROOT / "data"))
DATA_DIR.mkdir(parents=True, exist_ok=True)

# sqlite:///path/to.db (default) or postgresql://user:pass@host:5432/dbname
DATABASE_URL = os.getenv("DATABASE_URL", f"sqlite:///{DATA_DIR / 'academy.db'}")

UPLOAD_DIR = Path(os.getenv("UPLOAD_DIR", DATA_DIR / "uploads"))
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
MAX_UPLOAD_MB = int(os.getenv("MAX_UPLOAD_MB", "20"))

# Where uploaded files live: "db" (inside the database — survives redeploys on hosts
# like Render whose disk is wiped) or "disk" (UPLOAD_DIR). Default: db on PostgreSQL.
FILE_STORAGE = os.getenv("FILE_STORAGE", "db" if DATABASE_URL.startswith(("postgres://", "postgresql://")) else "disk")
ON_RENDER = bool(os.getenv("RENDER"))

# Load /curriculum into the database on start (idempotent; skips anything edited in the app).
CATALOG_AUTO_IMPORT = os.getenv("CATALOG_AUTO_IMPORT", "true").lower() in ("1", "true", "yes")
ALLOW_SIGNUP = os.getenv("ALLOW_SIGNUP", "true").lower() in ("1", "true", "yes")
COOKIE_SECURE = os.getenv("COOKIE_SECURE", "false").lower() in ("1", "true", "yes")
SESSION_DAYS = int(os.getenv("SESSION_DAYS", "14"))


def _secret() -> str:
    if os.getenv("SECRET_KEY"):
        return os.environ["SECRET_KEY"]
    f = DATA_DIR / ".secret_key"
    if not f.exists():
        f.write_text(secrets.token_urlsafe(48), encoding="utf-8")
    return f.read_text(encoding="utf-8").strip()


SECRET_KEY = _secret()

ADMIN_EMAIL = os.getenv("ADMIN_EMAIL", "admin@mati-tech.info")
ADMIN_PASSWORD = os.getenv("ADMIN_PASSWORD", "")  # empty = generate one and print it on first start
