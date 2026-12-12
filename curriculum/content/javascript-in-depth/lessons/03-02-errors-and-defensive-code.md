---
title: Errors and defensive code
module: 3
position: 2
minutes: 25
objectives:
  - Throw and catch errors with useful information
  - Create custom error classes and use error causes
  - Validate input at boundaries
skills: [js-language-core, js-professional-practice]
sources:
  - title: "MDN: Control flow and error handling"
    url: https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide/Control_flow_and_error_handling
  - title: "MDN: Error cause"
    url: https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Global_Objects/Error/cause
  - title: "Zod documentation"
    url: https://zod.dev/
---

## Why this matters

Programs meet bad input, failed network calls and missing files every day. Good error handling makes failures visible, informative and recoverable; bad handling hides them ("catch and ignore") or crashes users' sessions with "undefined is not a function".

## Throwing and catching

```text
try {
  const config = JSON.parse(text);
} catch (err) {
  // handle or rethrow
} finally {
  // always runs: close files, hide spinners
}
```

- Throw **Error objects**, not strings: they carry a `message`, `name` and `stack` trace.
- Built-in types: `TypeError` (wrong type), `RangeError` (value out of range), `SyntaxError` (bad JSON/code), `ReferenceError`, `AggregateError` (several errors).
- Catch only where you can do something useful: retry, show a message, use a default, or **add context and rethrow**.

## Custom errors and causes

```javascript
class ValidationError extends Error {
  constructor(field, message, options) {
    super(message, options);
    this.name = "ValidationError";
    this.field = field;
  }
}

function parseAge(input) {
  const n = Number(input);
  if (!Number.isInteger(n) || n < 0 || n > 150) throw new ValidationError("age", `invalid age: ${JSON.stringify(input)}`);
  return n;
}

function loadProfile(json) {
  try {
    const data = JSON.parse(json);
    return { name: String(data.name), age: parseAge(data.age) };
  } catch (err) {
    throw new Error("could not load profile", { cause: err });   // keep the original
  }
}

for (const input of ['{"name":"Ada","age":36}', '{"name":"Bob","age":"old"}', "{bad json"]) {
  try {
    console.log("ok:", loadProfile(input));
  } catch (err) {
    const c = err.cause;
    console.log(`${err.message} <- ${c.name}${c.field ? ` (${c.field})` : ""}: ${c.message.split("\n")[0]}`);
  }
}
```

```text
ok: { name: 'Ada', age: 36 }
could not load profile <- ValidationError (age): invalid age: "old"
could not load profile <- SyntaxError: Expected property name or '}' in JSON at position 1 (line 1 column 2)
```

Check error types with `instanceof` (`err instanceof ValidationError`) to handle expected problems differently from bugs.

## Validate at the boundaries

Data from users, files, APIs and `localStorage` can be anything. Validate it once where it enters your program, then trust it inside. Schema libraries such as **Zod**, Valibot or Ajv (JSON Schema) do this declaratively:

```text
import { z } from "zod";
const Profile = z.object({ name: z.string().min(1), age: z.number().int().min(0).max(150) });
const result = Profile.safeParse(JSON.parse(body));
if (!result.success) return res.status(400).json(result.error.issues);
```

Inside the program, use **guard clauses** (return or throw early) and assertions for things that "can't happen" (`node:assert` in Node.js).

## Global handlers and async errors

- Errors in promises need `.catch()` or `try/await` (module 4); unhandled rejections crash Node.js by default.
- Browser: `window.addEventListener("error", ...)` and `"unhandledrejection"` for logging to a monitoring tool (Sentry etc.).
- Node.js: `process.on("uncaughtException")` should log and exit, not continue in an unknown state.

## Expected failures as values

For expected outcomes (not found, invalid input) some code returns result objects instead of throwing, for example `{ ok: false, error }` (like Zod's `safeParse`). Pick one style per module and be consistent.

## Common mistakes

- **Empty `catch {}`** that hides bugs.
- **Throwing strings** (no stack trace).
- **Losing the original error** when wrapping (use `{ cause }`).
- **Showing raw error messages to users** (may leak internals); log details, show a friendly message.

## Try it

Write `safeJson(text, fallback)` that returns parsed JSON or the fallback, but rethrows anything that isn't a `SyntaxError`.

Possible answer: `function safeJson(text, fallback) { try { return JSON.parse(text); } catch (e) { if (e instanceof SyntaxError) return fallback; throw e; } }`

## Summary

- Throw Error objects (built-in or custom subclasses), catch where you can act, use finally for cleanup.
- Wrap errors with context using `{ cause }`; distinguish expected errors with instanceof.
- Validate external input at boundaries (Zod and similar); handle async and global errors.

## Key terms

- **Stack trace:** The call path where an error was created.
- **Custom error:** A subclass of Error for a specific problem.
- **Error cause:** The original error attached to a new one.
- **Guard clause:** An early return or throw for invalid conditions.
- **Schema validation:** Checking data against a declared shape.
