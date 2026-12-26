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
    assert s1["paths_added"] >= 5 and s1["skills_added"] >= 40 and s1["skill_links_added"] > 100
    assert s2["paths_added"] == s2["paths_updated"] == s2["skills_added"] == s2["skill_links_added"] == 0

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


# ---- authored content --------------------------------------------------------------------

from app.content import md_to_blocks  # noqa: E402
from app.curriculum import load_all  # noqa: E402


def test_markdown_becomes_blocks():
    body = (
        "## Idea\nSome **text**.\n\n"
        "> [!WARNING]\n> Be careful.\n\n"
        "```python\nprint('hi')\n```\n\n"
        "https://www.youtube.com/watch?v=abc123\n\n"
        "## Key terms\n\n- **CPU:** The processor.\n- **RAM:** Working memory.\n"
    )
    types = [t for t, _ in md_to_blocks(body)]
    assert types == ["text", "callout", "code", "video", "text", "flashcards"]
    blocks = dict((t, d) for t, d in md_to_blocks(body))
    assert blocks["callout"] == {"style": "warning", "md": "Be careful."}
    assert blocks["code"]["language"] == "python" and blocks["code"]["code"] == "print('hi')"
    assert blocks["flashcards"]["cards"][1] == {"front": "RAM", "back": "Working memory."}


def test_real_content_is_valid():
    _, _, contents, _ = load_all()
    cf = contents["computer-fundamentals"]
    assert len(cf.lessons) == 15 and all(l.quiz for l in cf.lessons) and cf.capstone
    py = contents["programming-fundamentals-python"]
    assert len(py.lessons) == 21 and all(l.quiz for l in py.lessons) and py.capstone
    web = contents["web-foundations"]
    assert len(web.lessons) == 15 and all(l.quiz for l in web.lessons) and web.capstone
    net = contents["networking-fundamentals"]
    assert len(net.lessons) == 17 and all(l.quiz for l in net.lessons) and net.capstone
    linux = contents["linux-fundamentals"]
    assert len(linux.lessons) == 16 and all(l.quiz for l in linux.lessons) and linux.capstone
    sql = contents["sql-database-fundamentals"]
    assert len(sql.lessons) == 17 and all(l.quiz for l in sql.lessons) and sql.capstone
    cyber = contents["introduction-to-cybersecurity"]
    assert len(cyber.lessons) == 16 and all(l.quiz for l in cyber.lessons) and cyber.capstone
    git = contents["git-development-workflow"]
    assert len(git.lessons) == 13 and all(l.quiz for l in git.lessons) and git.capstone
    c = contents["c-programming"]
    assert len(c.lessons) == 18 and all(l.quiz for l in c.lessons) and c.capstone
    assert sum(1 for l in c.lessons if l.practice) == 8
    comms = contents["communication-and-teamwork-for-engineers"]
    assert len(comms.lessons) == 16 and all(l.quiz for l in comms.lessons) and comms.capstone
    assert sum(1 for l in comms.lessons if l.practice) == 10
    testing = contents["software-testing-fundamentals"]
    assert len(testing.lessons) == 18 and all(l.quiz for l in testing.lessons) and testing.capstone
    assert sum(1 for l in testing.lessons if l.practice) == 8
    for slug in ("linear-algebra-for-computing", "machine-learning-foundations"):
        course = contents[slug]
        assert len(course.lessons) == 18 and all(l.quiz for l in course.lessons) and course.capstone
        assert sum(1 for l in course.lessons if l.practice) == 7
    docker = contents["containers-with-docker"]
    assert len(docker.lessons) == 18 and all(l.quiz for l in docker.lessons) and docker.capstone
    assert sum(1 for l in docker.lessons if l.practice) == 6
    netsec = contents["network-security-and-monitoring"]
    assert len(netsec.lessons) == 18 and all(l.quiz for l in netsec.lessons) and netsec.capstone
    assert sum(1 for l in netsec.lessons if l.practice) == 6
    mathml = contents["mathematics-for-machine-learning"]
    assert len(mathml.lessons) == 18 and all(l.quiz for l in mathml.lessons) and mathml.capstone
    assert sum(1 for l in mathml.lessons if l.practice) == 6
    cloud = contents["cloud-fundamentals"]
    assert len(cloud.lessons) == 18 and all(l.quiz for l in cloud.lessons) and cloud.capstone
    assert sum(1 for l in cloud.lessons if l.practice) == 6
    emb = contents["embedded-systems-programming"]
    assert len(emb.lessons) == 18 and all(l.quiz for l in emb.lessons) and emb.capstone
    assert sum(1 for l in emb.lessons if l.practice) == 6
    arch = contents["computer-architecture-and-assembly"]
    assert len(arch.lessons) == 18 and all(l.quiz for l in arch.lessons) and arch.capstone
    assert sum(1 for l in arch.lessons if l.practice) == 6
    api = contents["web-apis-with-python-and-fastapi"]
    assert len(api.lessons) == 18 and all(l.quiz for l in api.lessons) and api.capstone
    assert sum(1 for l in api.lessons if l.practice) == 6
    sh = contents["shell-scripting-and-automation"]
    assert len(sh.lessons) == 18 and all(l.quiz for l in sh.lessons) and sh.capstone
    assert sum(1 for l in sh.lessons if l.practice) == 6
    dl = contents["deep-learning"]
    assert len(dl.lessons) == 18 and all(l.quiz for l in dl.lessons) and dl.capstone
    assert sum(1 for l in dl.lessons if l.practice) == 6
    iac = contents["infrastructure-as-code"]
    assert len(iac.lessons) == 18 and all(l.quiz for l in iac.lessons) and iac.capstone
    assert sum(1 for l in iac.lessons if l.practice) == 6
    win = contents["windows-and-active-directory-administration"]
    assert len(win.lessons) == 18 and all(l.quiz for l in win.lessons) and win.capstone
    assert sum(1 for l in win.lessons if l.practice) == 6
    k8s = contents["kubernetes-fundamentals"]
    assert len(k8s.lessons) == 18 and all(l.quiz for l in k8s.lessons) and k8s.capstone
    assert sum(1 for l in k8s.lessons if l.practice) == 6
    obs = contents["monitoring-and-observability"]
    assert len(obs.lessons) == 18 and all(l.quiz for l in obs.lessons) and obs.capstone
    assert sum(1 for l in obs.lessons if l.practice) == 6
    sd = contents["system-design"]
    assert len(sd.lessons) == 18 and all(l.quiz for l in sd.lessons) and sd.capstone
    assert sum(1 for l in sd.lessons if l.practice) == 6
    cicd = contents["ci-cd-pipelines"]
    assert len(cicd.lessons) == 18 and all(l.quiz for l in cicd.lessons) and cicd.capstone
    assert sum(1 for l in cicd.lessons if l.practice) == 6
    ca = contents["cloud-architecture-and-design"]
    assert len(ca.lessons) == 18 and all(l.quiz for l in ca.lessons) and ca.capstone
    assert sum(1 for l in ca.lessons if l.practice) == 6
    cs = contents["cloud-security"]
    assert len(cs.lessons) == 18 and all(l.quiz for l in cs.lessons) and cs.capstone
    assert sum(1 for l in cs.lessons if l.practice) == 6
    pc = contents["pc-hardware-and-troubleshooting"]
    assert len(pc.lessons) == 18 and all(l.quiz for l in pc.lessons) and pc.capstone
    assert sum(1 for l in pc.lessons if l.practice) == 6
    rs = contents["routing-and-switching"]
    assert len(rs.lessons) == 18 and all(l.quiz for l in rs.lessons) and rs.capstone
    assert sum(1 for l in rs.lessons if l.practice) == 6
    js = contents["javascript-in-depth"]
    assert len(js.lessons) == 18 and all(l.quiz for l in js.lessons) and js.capstone
    assert sum(1 for l in js.lessons if l.practice) == 6
    csx = contents["csharp-programming"]
    assert len(csx.lessons) == 18 and all(l.quiz for l in csx.lessons) and csx.capstone
    assert sum(1 for l in csx.lessons if l.practice) == 6
    av = contents["ai-video-creation"]
    assert len(av.lessons) == 18 and all(l.quiz for l in av.lessons) and av.capstone
    assert sum(1 for l in av.lessons if l.practice) == 6
    llmapps = contents["building-applications-with-llms"]
    assert len(llmapps.lessons) == 18 and all(l.quiz for l in llmapps.lessons) and llmapps.capstone
    assert sum(1 for l in llmapps.lessons if l.practice) == 6
    dataviz = contents["data-visualisation-and-dashboards"]
    assert len(dataviz.lessons) == 18 and all(l.quiz for l in dataviz.lessons) and dataviz.capstone
    assert sum(1 for l in dataviz.lessons if l.practice) == 6
    agilesc = contents["agile-and-scrum-in-practice"]
    assert len(agilesc.lessons) == 18 and all(l.quiz for l in agilesc.lessons) and agilesc.capstone
    assert sum(1 for l in agilesc.lessons if l.practice) == 6
    cppc = contents["cpp-programming"]
    assert len(cppc.lessons) == 18 and all(l.quiz for l in cppc.lessons) and cppc.capstone
    assert sum(1 for l in cppc.lessons if l.practice) == 6
    digel = contents["digital-electronics"]
    assert len(digel.lessons) == 18 and all(l.quiz for l in digel.lessons) and digel.capstone
    assert sum(1 for l in digel.lessons if l.practice) == 6
    iamc = contents["identity-and-access-management"]
    assert len(iamc.lessons) == 18 and all(l.quiz for l in iamc.lessons) and iamc.capstone
    assert sum(1 for l in iamc.lessons if l.practice) == 6
    resmeth = contents["research-methods-and-scientific-writing"]
    assert len(resmeth.lessons) == 18 and all(l.quiz for l in resmeth.lessons) and resmeth.capstone
    assert sum(1 for l in resmeth.lessons if l.practice) == 6
    socir = contents["security-operations-and-incident-response"]
    assert len(socir.lessons) == 18 and all(l.quiz for l in socir.lessons) and socir.capstone
    assert sum(1 for l in socir.lessons if l.practice) == 6
    statsda = contents["statistics-for-data-analysis"]
    assert len(statsda.lessons) == 18 and all(l.quiz for l in statsda.lessons) and statsda.capstone
    assert sum(1 for l in statsda.lessons if l.practice) == 6
    itpm = contents["it-project-management"]
    assert len(itpm.lessons) == 18 and all(l.quiz for l in itpm.lessons) and itpm.capstone
    assert sum(1 for l in itpm.lessons if l.practice) == 6
    advdb = contents["advanced-database-design-and-performance"]
    assert len(advdb.lessons) == 18 and all(l.quiz for l in advdb.lessons) and advdb.capstone
    assert sum(1 for l in advdb.lessons if l.practice) == 6
    gamedev = contents["game-development-with-a-game-engine"]
    assert len(gamedev.lessons) == 18 and all(l.quiz for l in gamedev.lessons) and gamedev.capstone
    assert sum(1 for l in gamedev.lessons if l.practice) == 6
    ood = contents["object-oriented-design"]
    assert len(ood.lessons) == 18 and all(l.quiz for l in ood.lessons) and ood.capstone
    assert sum(1 for l in ood.lessons if l.practice) == 6
    revfund = contents["reverse-engineering-fundamentals"]
    assert len(revfund.lessons) == 18 and all(l.quiz for l in revfund.lessons) and revfund.capstone
    assert sum(1 for l in revfund.lessons if l.practice) == 6
    appsec = contents["secure-coding-and-application-security"]
    assert len(appsec.lessons) == 18 and all(l.quiz for l in appsec.lessons) and appsec.capstone
    assert sum(1 for l in appsec.lessons if l.practice) == 6
    swarch = contents["software-architecture"]
    assert len(swarch.lessons) == 18 and all(l.quiz for l in swarch.lessons) and swarch.capstone
    assert sum(1 for l in swarch.lessons if l.practice) == 6
    storbak = contents["storage-backup-and-data-centres"]
    assert len(storbak.lessons) == 18 and all(l.quiz for l in storbak.lessons) and storbak.capstone
    assert sum(1 for l in storbak.lessons if l.practice) == 6
    reactapps = contents["building-apps-with-react"]
    assert len(reactapps.lessons) == 18 and all(l.quiz for l in reactapps.lessons) and reactapps.capstone
    assert sum(1 for l in reactapps.lessons if l.practice) == 6
    pandasda = contents["data-analysis-with-pandas"]
    assert len(pandasda.lessons) == 18 and all(l.quiz for l in pandasda.lessons) and pandasda.capstone
    assert sum(1 for l in pandasda.lessons if l.practice) == 6
    helpdesk = contents["help-desk-practice-and-itsm"]
    assert len(helpdesk.lessons) == 18 and all(l.quiz for l in helpdesk.lessons) and helpdesk.capstone
    assert sum(1 for l in helpdesk.lessons if l.practice) == 6
    iotedge = contents["iot-systems-and-edge-computing"]
    assert len(iotedge.lessons) == 18 and all(l.quiz for l in iotedge.lessons) and iotedge.capstone
    assert sum(1 for l in iotedge.lessons if l.practice) == 6
    endpointmgmt = contents["managing-devices-and-endpoints"]
    assert len(endpointmgmt.lessons) == 18 and all(l.quiz for l in endpointmgmt.lessons) and endpointmgmt.capstone
    assert sum(1 for l in endpointmgmt.lessons if l.practice) == 6
    netsvc = contents["network-services-and-troubleshooting"]
    assert len(netsvc.lessons) == 18 and all(l.quiz for l in netsvc.lessons) and netsvc.capstone
    assert sum(1 for l in netsvc.lessons if l.practice) == 6
    scipycourse = contents["scientific-computing-with-python"]
    assert len(scipycourse.lessons) == 18 and all(l.quiz for l in scipycourse.lessons) and scipycourse.capstone
    assert sum(1 for l in scipycourse.lessons if l.practice) == 6
    grccourse = contents["security-governance-risk-and-compliance"]
    assert len(grccourse.lessons) == 18 and all(l.quiz for l in grccourse.lessons) and grccourse.capstone
    assert sum(1 for l in grccourse.lessons if l.practice) == 6
    solarch = contents["solutions-architecture"]
    assert len(solarch.lessons) == 18 and all(l.quiz for l in solarch.lessons) and solarch.capstone
    assert sum(1 for l in solarch.lessons if l.practice) == 6
    techlead = contents["technical-leadership"]
    assert len(techlead.lessons) == 18 and all(l.quiz for l in techlead.lessons) and techlead.capstone
    assert sum(1 for l in techlead.lessons if l.practice) == 6
    tpmcourse = contents["technology-product-management"]
    assert len(tpmcourse.lessons) == 18 and all(l.quiz for l in tpmcourse.lessons) and tpmcourse.capstone
    assert sum(1 for l in tpmcourse.lessons if l.practice) == 6
    secarchcourse = contents["security-architecture"]
    assert len(secarchcourse.lessons) == 18 and all(l.quiz for l in secarchcourse.lessons) and secarchcourse.capstone
    assert sum(1 for l in secarchcourse.lessons if l.practice) == 6
    cvcourse = contents["computer-vision"]
    assert len(cvcourse.lessons) == 18 and all(l.quiz for l in cvcourse.lessons) and cvcourse.capstone
    assert sum(1 for l in cvcourse.lessons if l.practice) == 6
    malwarecourse = contents["malware-analysis-in-a-safe-lab"]
    assert len(malwarecourse.lessons) == 18 and all(l.quiz for l in malwarecourse.lessons) and malwarecourse.capstone
    assert sum(1 for l in malwarecourse.lessons if l.practice) == 6
    hpccourse = contents["parallel-and-high-performance-computing"]
    assert len(hpccourse.lessons) == 18 and all(l.quiz for l in hpccourse.lessons) and hpccourse.capstone
    assert sum(1 for l in hpccourse.lessons if l.practice) == 6
    perfcourse = contents["performance-testing-and-tuning"]
    assert len(perfcourse.lessons) == 18 and all(l.quiz for l in perfcourse.lessons) and perfcourse.capstone
    assert sum(1 for l in perfcourse.lessons if l.practice) == 6
    gfxcourse = contents["computer-graphics-and-rendering"]
    assert len(gfxcourse.lessons) == 18 and all(l.quiz for l in gfxcourse.lessons) and gfxcourse.capstone
    assert sum(1 for l in gfxcourse.lessons if l.practice) == 6
    dsacourse = contents["data-structures-and-algorithms"]
    assert len(dsacourse.lessons) == 18 and all(l.quiz for l in dsacourse.lessons) and dsacourse.capstone
    assert sum(1 for l in dsacourse.lessons if l.practice) == 6
    dbacourse = contents["database-administration-with-postgresql"]
    assert len(dbacourse.lessons) == 18 and all(l.quiz for l in dbacourse.lessons) and dbacourse.capstone
    assert sum(1 for l in dbacourse.lessons if l.practice) == 6
    forensicscourse = contents["digital-forensics"]
    assert len(forensicscourse.lessons) == 18 and all(l.quiz for l in forensicscourse.lessons) and forensicscourse.capstone
    assert sum(1 for l in forensicscourse.lessons if l.practice) == 6
    pentestcourse = contents["ethical-hacking-in-authorised-labs"]
    assert len(pentestcourse.lessons) == 18 and all(l.quiz for l in pentestcourse.lessons) and pentestcourse.capstone
    assert sum(1 for l in pentestcourse.lessons if l.practice) == 6
    mlopscourse = contents["mlops-deploying-machine-learning"]
    assert len(mlopscourse.lessons) == 18 and all(l.quiz for l in mlopscourse.lessons) and mlopscourse.capstone
    assert sum(1 for l in mlopscourse.lessons if l.practice) == 6
    nlpcourse = contents["natural-language-processing"]
    assert len(nlpcourse.lessons) == 18 and all(l.quiz for l in nlpcourse.lessons) and nlpcourse.capstone
    assert sum(1 for l in nlpcourse.lessons if l.practice) == 6
    roscourse = contents["robotics-fundamentals-with-ros-2"]
    assert len(roscourse.lessons) == 18 and all(l.quiz for l in roscourse.lessons) and roscourse.capstone
    assert sum(1 for l in roscourse.lessons if l.practice) == 6
    testautocourse = contents["test-automation"]
    assert len(testautocourse.lessons) == 18 and all(l.quiz for l in testautocourse.lessons) and testautocourse.capstone
    assert sum(1 for l in testautocourse.lessons if l.practice) == 6
    virtcourse = contents["virtualization-fundamentals"]
    assert len(virtcourse.lessons) == 18 and all(l.quiz for l in virtcourse.lessons) and virtcourse.capstone
    assert sum(1 for l in virtcourse.lessons if l.practice) == 6
    arvrcourse = contents["ar-and-vr-development"]
    assert len(arvrcourse.lessons) == 18 and all(l.quiz for l in arvrcourse.lessons) and arvrcourse.capstone
    assert sum(1 for l in arvrcourse.lessons if l.practice) == 6
    androidcourse = contents["android-development"]
    assert len(androidcourse.lessons) == 18 and all(l.quiz for l in androidcourse.lessons) and androidcourse.capstone
    assert sum(1 for l in androidcourse.lessons if l.practice) == 6
    aicourse = contents["artificial-intelligence-foundations"]
    assert len(aicourse.lessons) == 18 and all(l.quiz for l in aicourse.lessons) and aicourse.capstone
    assert sum(1 for l in aicourse.lessons if l.practice) == 6
    autocourse = contents["automotive-software-systems"]
    assert len(autocourse.lessons) == 18 and all(l.quiz for l in autocourse.lessons) and autocourse.capstone
    assert sum(1 for l in autocourse.lessons if l.practice) == 6


def test_content_validation_errors(tmp_path):
    cat = copy_catalog(tmp_path)
    folder = cat / "content" / "computer-fundamentals"
    q = folder / "quizzes" / "01-01-computers-around-us.json"
    quiz = json.loads(q.read_text())
    quiz["questions"][1]["correct"] = 9
    q.write_text(json.dumps(quiz))
    (folder / "quizzes" / "09-09-no-such-lesson.json").write_text(json.dumps(quiz))
    lesson = folder / "lessons" / "01-03-input-and-output-devices.md"
    lesson.write_text(lesson.read_text() + "\n<script>alert(1)</script>\n")
    with pytest.raises(CatalogError) as e:
        load(cat)
    msg = str(e.value)
    assert "01-01-computers-around-us.json: questions.1" in msg
    assert "no lesson file lessons/09-09-no-such-lesson.md" in msg
    assert "raw HTML is not allowed" in msg


def test_content_import_builds_drafts_and_protects_edits(tmp_path):
    cat = copy_catalog(tmp_path)
    data_dir = tmp_path / "data"
    data_dir.mkdir()
    setup = (
        "from pathlib import Path; from app.db import db; from app.curriculum import import_catalog; db.migrate(); "
        f"root = Path({str(cat)!r}); "
    )
    count = ("\nwith db.connect() as c:\n"
             "    cid = c.value(\"SELECT id FROM courses WHERE slug = 'computer-fundamentals'\")\n"
             "    print(c.value('SELECT COUNT(*) AS n FROM lessons WHERE course_id = ?', cid),"
             " c.value(\"SELECT COUNT(*) AS n FROM lessons WHERE course_id = ? AND status = 'published'\", cid),"
             " c.value('SELECT COUNT(*) AS n FROM quizzes WHERE course_id = ?', cid),"
             " c.value('SELECT COUNT(*) AS n FROM assignments WHERE course_id = ?', cid),"
             " c.value(\"SELECT COUNT(*) AS n FROM blocks b JOIN lessons l ON l.id = b.lesson_id WHERE l.course_id = ? AND b.type = 'flashcards'\", cid),"
             " c.value(\"SELECT title FROM lessons WHERE course_id = ? ORDER BY section_id DESC, position DESC LIMIT 1\", cid))")
    run_py(setup + "import_catalog(root=root, verbose=False)", data_dir)
    out = run_py(setup + count, data_dir).split(" ", 5)
    assert out[:5] == ["16", "0", "15", "8", "14"], out      # 15 lessons + capstone, all drafts; 14 have key terms
    assert out[5].strip().startswith("Capstone")

    second = run_py(setup + "import json; print(json.dumps(import_catalog(root=root, verbose=False)))", data_dir)
    assert json.loads(second.strip().splitlines()[-1])["courses_updated"] == 0

    # A teacher edits a lesson in the app (require_editor bumps courses.updated_at); then the file changes.
    run_py(setup + "\nimport time; time.sleep(1.1)\nfrom app.db import now\nwith db.connect() as c: "
           "c.run(\"UPDATE courses SET updated_at = ? WHERE slug = 'computer-fundamentals'\", now())", data_dir)
    f = cat / "content" / "computer-fundamentals" / "lessons" / "01-01-computers-around-us.md"
    f.write_text(f.read_text().replace("title: Computers around us", "title: Computers all around us"))
    third = run_py(setup + "import json; print(json.dumps(import_catalog(root=root, verbose=False)))", data_dir)
    assert json.loads(third.strip().splitlines()[-1])["lessons_kept"] == 1
    titles = run_py(setup + "\nwith db.connect() as c: print(c.value(\"SELECT COUNT(*) AS n FROM lessons WHERE title = 'Computers all around us'\"))", data_dir)
    assert titles.strip() == "0"

    run_py(setup + "import_catalog(root=root, force=True, verbose=False)", data_dir)
    titles = run_py(setup + "\nwith db.connect() as c: print(c.value(\"SELECT COUNT(*) AS n FROM lessons WHERE title = 'Computers all around us'\"))", data_dir)
    assert titles.strip() == "1"


def test_reimport_request_rebuilds_a_published_course_once(tmp_path):
    cat = copy_catalog(tmp_path)
    data_dir = tmp_path / "data"
    data_dir.mkdir()
    setup = (
        "from pathlib import Path; from app.db import db, now; from app.curriculum import import_catalog, load_all, course_hash; "
        f"db.migrate(); root = Path({str(cat)!r}); "
    )
    imp = setup + "import json; print(json.dumps(import_catalog(root=root, verbose=False)))"
    stats = lambda out: json.loads(out.strip().splitlines()[-1])
    slug = "computer-fundamentals"
    q = lambda sql: run_py(setup + f"\nwith db.connect() as c: print(c.value({sql!r}))", data_dir).strip()
    run_py(setup + "import_catalog(root=root, verbose=False)", data_dir)

    # The owner publishes the course in the app: it becomes unmanaged and "edited". Then the files change.
    run_py(setup + "\nimport time; time.sleep(1.1)\nwith db.connect() as c: "
           f"c.run(\"UPDATE courses SET status = 'published', managed = 0, updated_at = ? WHERE slug = '{slug}'\", now())", data_dir)
    f = cat / "content" / slug / "lessons" / "01-01-computers-around-us.md"
    f.write_text(f.read_text().replace("title: Computers around us", "title: Computers all around us"))
    new_title = "SELECT COUNT(*) AS n FROM lessons WHERE title = 'Computers all around us'"
    assert stats(run_py(imp, data_dir))["courses_kept"] == 1
    assert q(new_title) == "0"

    # A request for a different content version is ignored.
    (cat / "reimport.json").write_text(json.dumps({slug: "0000000000000000"}))
    assert stats(run_py(imp, data_dir))["reimported"] == 0

    # The matching hash rebuilds it once, keeping the published status; lessons arrive as drafts.
    h = run_py(setup + f"_d, cs, ct, _w = load_all(root); print(course_hash(next(r for r in cs if r.slug == '{slug}'), ct))", data_dir).strip()
    (cat / "reimport.json").write_text(json.dumps({slug: h}))
    assert stats(run_py(imp, data_dir))["reimported"] == 1
    assert q(new_title) == "1"
    assert q(f"SELECT status FROM courses WHERE slug = '{slug}'") == "published"
    assert q(f"SELECT managed FROM courses WHERE slug = '{slug}'") == "0"
    assert q("SELECT COUNT(*) AS n FROM lessons l JOIN courses c ON c.id = l.course_id "
             f"WHERE c.slug = '{slug}' AND l.status = 'published'") == "0"

    # Running again changes nothing: the request has been used up.
    again = stats(run_py(imp, data_dir))
    assert again["reimported"] == 0 and again["courses_kept"] == 0

    # Never rebuilds a course people are enrolled in, even with a matching request.
    run_py(setup + "\nwith db.connect() as c:\n"
           "    uid = c.insert('users', email='s@example.com', name='S', password_hash='x', role='student', created_at=now())\n"
           f"    cid = c.value(\"SELECT id FROM courses WHERE slug = '{slug}'\")\n"
           "    c.run('INSERT INTO enrollments (course_id, user_id, enrolled_at) VALUES (?, ?, ?)', cid, uid, now())", data_dir)
    f.write_text(f.read_text().replace("title: Computers all around us", "title: Computers everywhere"))
    h2 = run_py(setup + f"_d, cs, ct, _w = load_all(root); print(course_hash(next(r for r in cs if r.slug == '{slug}'), ct))", data_dir).strip()
    (cat / "reimport.json").write_text(json.dumps({slug: h2}))
    blocked = stats(run_py(imp, data_dir))
    assert blocked["reimported"] == 0 and blocked["courses_kept"] == 1
    assert q("SELECT COUNT(*) AS n FROM lessons WHERE title = 'Computers everywhere'") == "0"


# ---- learning paths --------------------------------------------------------------------

def _paths_problems(tmp_path, edit) -> str:
    cat = copy_catalog(tmp_path)
    f = cat / "paths.json"
    data = json.loads(f.read_text())
    edit(data["paths"])
    f.write_text(json.dumps(data))
    with pytest.raises(CatalogError) as e:
        load(cat)
    return str(e.value)


def test_path_steps_must_follow_prerequisites(tmp_path):
    def swap(paths):
        steps = next(p for p in paths if p["slug"] == "cybersecurity-analyst")["steps"]
        steps[0], steps[3] = steps[3], steps[0]       # security before computer fundamentals
    assert "must come before" in _paths_problems(tmp_path, swap)


def test_path_step_needs_a_known_course_or_a_title(tmp_path):
    def bad(paths):
        paths[0]["steps"].append({"course": "no-such-course"})
        paths[0]["steps"].append({"course": "web-foundations", "title": "Both"})
        paths[0]["steps"].append({"title": "Somewhere", "division": "no-such-school"})
    msg = _paths_problems(tmp_path, bad)
    assert "not in the catalogue" in msg and "either a course slug" in msg and "unknown school" in msg


def test_find_cycle():
    from app.curriculum import find_cycle
    assert find_cycle({"a": ["b"], "b": ["c"], "c": []}) is None
    cyc = find_cycle({"a": ["b"], "b": ["c"], "c": ["a"]})
    assert cyc[0] == cyc[-1] and set(cyc) == {"a", "b", "c"}


def test_related_paths_must_exist(tmp_path):
    def bad(paths):
        paths[1]["related"] = ["no-such-path"]
    assert "related path 'no-such-path'" in _paths_problems(tmp_path, bad)


def test_blueprint_paths_are_all_present():
    from app.curriculum import ROOT, load_paths
    divisions, courses, _, _ = load_all()
    paths, problems = load_paths(ROOT, {c.slug for c in courses}, {d.slug for d in divisions},
                                 {c.slug: c.prerequisites for c in courses})
    assert not problems
    assert len(paths) == 77 and all(p.area and p.entry for p in paths)   # 76 career paths + "Start in tech"


def test_removed_path_is_retired_not_deleted(tmp_path):
    cat = copy_catalog(tmp_path)
    data_dir = tmp_path / "data"
    data_dir.mkdir()
    setup = ("from pathlib import Path; from app.db import db; from app.curriculum import import_catalog; db.migrate(); "
             f"root = Path({str(cat)!r}); ")
    run_py(setup + "import_catalog(root=root, verbose=False)", data_dir)
    f = cat / "paths.json"
    data = json.loads(f.read_text())
    data["paths"] = [p for p in data["paths"] if p["slug"] != "gis-developer"]
    for p in data["paths"]:
        p["related"] = [r for r in p["related"] if r != "gis-developer"]
    f.write_text(json.dumps(data))
    out = run_py(setup + "import json; print(json.dumps(import_catalog(root=root, verbose=False)))", data_dir)
    assert json.loads(out.strip().splitlines()[-1])["paths_retired"] == 1
    status = run_py(setup + "\nwith db.connect() as c: print(c.value(\"SELECT status FROM paths WHERE slug = 'gis-developer'\"))", data_dir)
    assert status.strip() == "retired"
