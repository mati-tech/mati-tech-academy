---
title: Node.js programs
module: 5
position: 2
minutes: 30
objectives:
  - Read and write files with fs/promises and streams
  - Build an HTTP server and call APIs with fetch
  - Handle environment variables, processes and signals
skills: [js-professional-practice, js-async-programming]
sources:
  - title: "Node.js: File system"
    url: https://nodejs.org/api/fs.html
  - title: "Node.js: Stream"
    url: https://nodejs.org/api/stream.html
  - title: "Node.js: HTTP"
    url: https://nodejs.org/api/http.html
---

## Why this matters

Node.js runs web servers, command-line tools, build systems and automation scripts. With built-in modules alone you can read files, serve HTTP, call APIs and process gigabytes of data. Knowing them helps you understand frameworks like Express and Fastify, and write small tools without dependencies.

## Built-in modules

Import them with the `node:` prefix: `node:fs/promises`, `node:path`, `node:http`, `node:stream`, `node:crypto`, `node:child_process`, `node:os`, `node:util`, `node:test`.

## Files

```javascript
import { mkdtemp, writeFile, readFile, readdir, rm } from "node:fs/promises";
import { join } from "node:path";
import { tmpdir } from "node:os";

const dir = await mkdtemp(join(tmpdir(), "demo-"));
const file = join(dir, "orders.csv");
await writeFile(file, "id,total\n1,120\n2,40\n3,75\n", "utf8");

const text = await readFile(file, "utf8");
const rows = text.trim().split("\n").slice(1).map(line => line.split(","));
const total = rows.reduce((sum, [, t]) => sum + Number(t), 0);
console.log(await readdir(dir), "rows:", rows.length, "total:", total);
await rm(dir, { recursive: true });
```

```text
[ 'orders.csv' ] rows: 3 total: 235
```

Use `path.join` (not string concatenation) for portable paths and `import.meta.dirname` (or `fileURLToPath(import.meta.url)`) for the current module's folder.

## Streams for big data

`readFile` loads the whole file into memory. For large files, **streams** process data in chunks with constant memory; `pipeline` connects them and handles errors and back-pressure:

```text
import { createReadStream, createWriteStream } from "node:fs";
import { createGzip } from "node:zlib";
import { pipeline } from "node:stream/promises";
import readline from "node:readline";

await pipeline(createReadStream("access.log"), createGzip(), createWriteStream("access.log.gz"));

const lines = readline.createInterface({ input: createReadStream("access.log") });
let errors = 0;
for await (const line of lines) if (line.includes(" 500 ")) errors++;
```

## HTTP server and client

```javascript
import http from "node:http";

const todos = [{ id: 1, title: "Learn streams", done: false }];
const server = http.createServer(async (req, res) => {
  const url = new URL(req.url, "http://localhost");
  const send = (status, body) => {
    res.writeHead(status, { "content-type": "application/json" });
    res.end(JSON.stringify(body));
  };
  try {
    if (req.method === "GET" && url.pathname === "/todos") return send(200, todos);
    if (req.method === "POST" && url.pathname === "/todos") {
      let raw = "";
      for await (const chunk of req) raw += chunk;
      const { title } = JSON.parse(raw);
      if (typeof title !== "string" || !title.trim()) return send(400, { error: "title required" });
      const todo = { id: todos.length + 1, title, done: false };
      todos.push(todo);
      return send(201, todo);
    }
    send(404, { error: "not found" });
  } catch {
    send(400, { error: "invalid JSON" });
  }
});

await new Promise(r => server.listen(0, r));             // port 0 = any free port
const base = `http://localhost:${server.address().port}`;
const created = await fetch(`${base}/todos`, { method: "POST", body: JSON.stringify({ title: "Write tests" }) });
console.log(created.status, await created.json());
const bad = await fetch(`${base}/todos`, { method: "POST", body: "{oops" });
console.log(bad.status, await bad.json());
console.log((await (await fetch(`${base}/todos`)).json()).map(t => t.title));
server.close();
```

```text
201 { id: 2, title: 'Write tests', done: false }
400 { error: 'invalid JSON' }
[ 'Learn streams', 'Write tests' ]
```

In real projects, frameworks (Express, Fastify, Hono) add routing, middleware and validation; the request/response ideas are the same. `fetch` is built into Node.js 18+.

## Processes, configuration and signals

- **Arguments:** `process.argv.slice(2)`, or `util.parseArgs` for flags.
- **Environment variables** for configuration and secrets: `process.env.DATABASE_URL`; `node --env-file=.env app.js` loads a `.env` file (never commit it).
- **Exit codes:** `process.exitCode = 1` on failure so scripts and CI notice.
- **Graceful shutdown:** on `SIGTERM` (sent by Docker, Kubernetes, systemd), stop accepting requests, finish in-flight ones, close the database, then exit.

```text
process.on("SIGTERM", () => {
  server.close(() => { db.end(); process.exit(0); });
  setTimeout(() => process.exit(1), 10_000).unref();   // force exit if stuck
});
```

- **Child processes:** `execFile`/`spawn` from `node:child_process` (avoid `exec` with user input: shell injection).
- **Worker threads** for CPU-heavy work.

## Common mistakes

- **Sync APIs (`readFileSync`) inside request handlers**, blocking all clients.
- **Reading huge files into memory** instead of streaming.
- **Hard-coded secrets** instead of environment variables.
- **Ignoring SIGTERM**, so deployments cut off requests.

## Try it

Write a CLI `node count.js <file> <word>` that prints how many lines contain the word, streaming the file and exiting with code 1 if the file doesn't exist.

Possible answer: parse `process.argv.slice(2)`; check with `fs.promises.access` inside try/catch and set `process.exitCode = 1` with a message on failure; use `readline.createInterface({ input: createReadStream(file) })` and `for await` to count lines where `line.includes(word)`; print the count.

## Summary

- Use `node:` built-ins: fs/promises for files, streams and pipeline for large data, path for paths.
- `node:http` builds servers; `fetch` calls APIs; frameworks build on the same model.
- Configure with environment variables, set exit codes, shut down gracefully on SIGTERM, avoid blocking calls.

## Key terms

- **fs/promises:** Promise-based file system API.
- **Stream:** Data processed in chunks.
- **Back-pressure:** Slowing a producer when the consumer can't keep up.
- **Environment variable:** Configuration passed to a process.
- **SIGTERM:** Signal asking a process to shut down gracefully.
