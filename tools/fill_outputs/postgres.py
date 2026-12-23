"""Run each ```sql block of a lesson in a scratch PostgreSQL database, in order (state carries over between
blocks), and replace the next ```text @@RUN@@ block with psql's real output.

Needs a local PostgreSQL you can reach with psql, set through the usual libpq variables, for example:
    PGHOST=/home/pgrun/db PGPORT=5433 PGUSER=postgres python tools/fill_outputs/postgres.py lesson.md
Never point it at the production database: it drops and recreates the database named in LESSON_DB.
"""
import os, re, subprocess, sys

DB = os.environ.get("LESSON_DB", "lesson_scratch")

def psql(sql, db):
    r = subprocess.run(["psql", "-X", "-q", "-v", "ON_ERROR_STOP=1", "-P", "pager=off", "-d", db],
                       input=sql, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, timeout=300)
    if r.returncode:
        print("ERROR:", r.stdout[-800:]); sys.exit(1)
    return re.sub(r"^psql:<stdin>:\d+: ", "", r.stdout, flags=re.M)   # keep error messages, drop psql's line prefix

for path in sys.argv[1:]:
    psql(f"DROP DATABASE IF EXISTS {DB};\nCREATE DATABASE {DB};\n", "postgres")
    s = open(path).read()
    pat = re.compile(r"```sql\n((?:(?!```).)*?)```(\s*\n(?:[^\n`]*\n){0,3}?)(```text\n@@RUN@@\n```)?", re.S)
    out, pos = [], 0
    for m in pat.finditer(s):
        result = psql(m.group(1), DB)
        out.append(s[pos:m.start()])
        block = f"```sql\n{m.group(1)}```{m.group(2)}"
        if m.group(3):
            block += f"```text\n{result.rstrip()}\n```"
        out.append(block)
        pos = m.end()
    out.append(s[pos:])
    s2 = "".join(out)
    assert "@@RUN@@" not in s2, path
    open(path, "w").write(s2)
    print("ok", path)
