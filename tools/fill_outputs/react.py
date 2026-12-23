"""Run each ```jsx or ```tsx block with tsx (React 19, react-jsx transform) and replace the following
```text @@RUN@@ block with its output. Needs `tsx`, `react` and `react-dom` installed globally or in NODE_PATH.
Examples render with react-dom/server (renderToString / renderToStaticMarkup); there is no browser DOM."""
import os, re, shutil, subprocess, sys, tempfile

TSCONFIG = '{"compilerOptions":{"jsx":"react-jsx","module":"esnext","target":"es2022","moduleResolution":"node"}}'


def node_path():
    paths = [os.environ.get("NODE_PATH", "")]
    try:
        paths.append(subprocess.run(["npm", "root", "-g"], capture_output=True, text=True).stdout.strip())
    except FileNotFoundError:
        pass
    paths.append("/opt/npm-tools/node_modules")
    return ":".join(p for p in paths if p)


def run(code):
    d = tempfile.mkdtemp()
    open(os.path.join(d, "tsconfig.json"), "w").write(TSCONFIG)
    f = os.path.join(d, "example.tsx")
    open(f, "w").write(code)
    env = {**os.environ, "NODE_PATH": node_path()}
    r = subprocess.run(["tsx", "--tsconfig", os.path.join(d, "tsconfig.json"), f], capture_output=True, text=True,
                       timeout=60, env=env, cwd=d)
    shutil.rmtree(d)
    return r


for path in sys.argv[1:]:
    s = open(path).read()
    pat = re.compile(r"```(jsx|tsx)\n((?:(?!```).)*?)```(\s*\n(?:[^\n`]*\n){0,3}?)```text\n@@RUN@@\n```", re.S)

    def sub(m):
        r = run(m.group(2))
        if r.returncode:
            print("ERROR in", path, r.stderr[-800:])
            sys.exit(1)
        return f"```{m.group(1)}\n{m.group(2)}```{m.group(3)}```text\n{r.stdout.rstrip()}\n```"

    s2 = pat.sub(sub, s)
    if "@@RUN@@" in s2: print("note: other @@RUN@@ blocks left for another filler in", path)
    open(path, "w").write(s2)
    print("ok", path)
