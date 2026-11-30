"""Curriculum catalogue tests: schema validation, cycle detection, idempotent import, update policy.

    python -m pytest tests/test_curriculum.py -q
"""
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from app.curriculum import CatalogError, load  # noqa: E402


def copy_catalog(tmp: Path) -> Path:
    dst = tmp / "curriculum"
    shutil.copytree(ROOT / "curriculum", dst)
    return dst


def run_py(code: str, data_dir: Path) -> str:
    env = {**os.environ, "DATA_DIR": str(data_dir), "DATABASE_URL": f"sqlite:///{data_dir / 'test.db'}"}
    out = subprocess.run([sys.executable, "-c", code], cwd=ROOT, env=env, capture_output=True, text=True)
    assert out.returncode == 0, out.stderr
    return out.stdout


def test_real_catalogue_is_valid():
    divisions, courses = load()
    assert len(divisions) == 50
    assert [d.number for d in divisions] == list(range(1, 51))
    assert len(courses) >= 8
    assert all(c.status in ("planned", "outline") for c in courses), "the import must never publish"


def test_validation_reports_bad_records(tmp_path):
    cat = copy_catalog(tmp_path)
    f = cat / "courses" / "linux-fundamentals.json"
    data = json.loads(f.read_text())
    data["division"] = "no-such-division"
    data["prerequisites"] = ["missing-course"]
    f.write_text(json.dumps(data))
    (cat / "courses" / "Bad Slug.json").write_text(json.dumps({"slug": "Bad Slug", "title": "x", "division": "cybersecurity"}))
    with pytest.raises(CatalogError) as e:
        load(cat)
    msg = str(e.value)
    assert "unknown division 'no-such-division'" in msg
    assert "prerequisite 'missing-course'" in msg
    assert "Bad Slug.json" in msg


def test_prerequisite_cycle_is_rejected(tmp_path):
    cat = copy_catalog(tmp_path)
    a = cat / "courses" / "computer-fundamentals.json"
    data = json.loads(a.read_text())
    data["prerequisites"] = ["linux-fundamentals"]          # linux already requires computer-fundamentals
    a.write_text(json.dumps(data))
    with pytest.raises(CatalogError, match="prerequisite cycle"):
        load(cat)


def test_import_is_idempotent_and_respects_manual_edits(tmp_path):
    cat = copy_catalog(tmp_path)
    data_dir = tmp_path / "data"
    data_dir.mkdir()
    setup = (
        "from pathlib import Path; from app.db import db; from app.curriculum import import_catalog; db.migrate(); "
        f"root = Path({str(cat)!r}); "
    )
    first = run_py(setup + "import json; print(json.dumps(import_catalog(root=root, verbose=False)))", data_dir)
    s1 = json.loads(first.strip().splitlines()[-1])
    assert s1["divisions_added"] == 50 and s1["courses_added"] >= 8

    second = run_py(setup + "import json; print(json.dumps(import_catalog(root=root, verbose=False)))", data_dir)
    s2 = json.loads(second.strip().splitlines()[-1])
    assert s2["divisions_added"] == s2["courses_added"] == s2["courses_updated"] == 0

    counts = run_py(setup + "\nwith db.connect() as c: "
                    "print(c.value('SELECT COUNT(*) AS n FROM divisions'), c.value('SELECT COUNT(*) AS n FROM courses'), "
                    "c.value(\"SELECT COUNT(*) AS n FROM courses WHERE slug = 'linux-fundamentals'\"))", data_dir)
    assert counts.split()[0] == "50" and counts.split()[2] == "1"

    # A teacher edits Linux Fundamentals by hand; the catalogue file also changes.
    run_py(setup + "from app.db import db as d\nwith d.connect() as c: c.run(\"UPDATE courses SET title = 'Linux (my version)', managed = 0 WHERE slug = 'linux-fundamentals'\")", data_dir)
    f = cat / "courses" / "linux-fundamentals.json"
    rec = json.loads(f.read_text())
    rec["title"] = "Linux Fundamentals, 2nd edition"
    f.write_text(json.dumps(rec))
    third = run_py(setup + "import json; print(json.dumps(import_catalog(root=root, verbose=False)))", data_dir)
    assert json.loads(third.strip().splitlines()[-1])["courses_kept"] == 1
    title = run_py(setup + "\nwith db.connect() as c: print(c.value(\"SELECT title FROM courses WHERE slug = 'linux-fundamentals'\"))", data_dir)
    assert title.strip() == "Linux (my version)"

    # --force overwrites it
    run_py(setup + "import_catalog(root=root, force=True, verbose=False)", data_dir)
    title = run_py(setup + "\nwith db.connect() as c: print(c.value(\"SELECT title FROM courses WHERE slug = 'linux-fundamentals'\"))", data_dir)
    assert title.strip() == "Linux Fundamentals, 2nd edition"
