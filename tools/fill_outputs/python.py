"""Run each ```python block in a lesson; if the next code block is ```text containing @@RUN@@, replace it with real output."""
import re, subprocess, sys
for path in sys.argv[1:]:
    s = open(path).read()
    pat = re.compile(r"```python\n((?:(?!```).)*?)```(\s*\n(?:[^\n`]*\n){0,3}?)```text\n@@RUN@@\n```", re.S)
    def sub(m):
        r = subprocess.run([sys.executable, "-c", m.group(1)], capture_output=True, text=True, timeout=60)
        if r.returncode:
            print("ERROR in", path, r.stderr[-500:]); sys.exit(1)
        return f"```python\n{m.group(1)}```{m.group(2)}```text\n{r.stdout.rstrip()}\n```"
    s2 = pat.sub(sub, s)
    assert "@@RUN@@" not in s2, path
    open(path, "w").write(s2)
    # also run all python blocks to catch errors
    for code in re.findall(r"```python\n(.*?)```", s2, re.S):
        r = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, timeout=60)
        if r.returncode and "MPLBACKEND" not in r.stderr:
            print("ERROR (plain block) in", path, r.stderr[-300:])
    print("ok", path)
