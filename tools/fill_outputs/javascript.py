"""Run each ```javascript block with node (as .mjs); replace following ```text @@RUN@@ block with output."""
import re, subprocess, sys, tempfile, os
def run(code):
    with tempfile.NamedTemporaryFile("w", suffix=".mjs", delete=False) as f:
        f.write(code); p = f.name
    r = subprocess.run(["node", p], capture_output=True, text=True, timeout=60); os.unlink(p); return r
for path in sys.argv[1:]:
    s = open(path).read()
    pat = re.compile(r"```javascript\n((?:(?!```).)*?)```(\s*\n(?:[^\n`]*\n){0,3}?)```text\n@@RUN@@\n```", re.S)
    def sub(m):
        r = run(m.group(1))
        if r.returncode:
            print("ERROR in", path, r.stderr[-600:]); sys.exit(1)
        return f"```javascript\n{m.group(1)}```{m.group(2)}```text\n{r.stdout.rstrip()}\n```"
    s2 = pat.sub(sub, s)
    if "@@RUN@@" in s2: print("note: other @@RUN@@ blocks left for another filler in", path)
    open(path, "w").write(s2); print("ok", path)
