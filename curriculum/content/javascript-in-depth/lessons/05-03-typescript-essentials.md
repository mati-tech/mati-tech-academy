---
title: TypeScript essentials
module: 5
position: 3
minutes: 30
objectives:
  - Add types to functions, objects and unions
  - Use generics and type narrowing
  - Configure the TypeScript compiler for a project
skills: [js-professional-practice, js-language-core]
sources:
  - title: "TypeScript Handbook"
    url: https://www.typescriptlang.org/docs/handbook/intro.html
  - title: "TypeScript: Narrowing"
    url: https://www.typescriptlang.org/docs/handbook/2/narrowing.html
  - title: "Node.js: Running TypeScript natively"
    url: https://nodejs.org/en/learn/typescript/run-natively
---

## Why this matters

TypeScript adds static types to JavaScript. Your editor knows what every value is, so it autocompletes, catches typos and wrong arguments before you run the code, and makes large refactors safe. Most professional JavaScript projects (Angular, most React and Node.js codebases) now use it, and job ads ask for it.

## What TypeScript is

- A **superset** of JavaScript: valid JavaScript is (almost) valid TypeScript; you add types gradually.
- Types are checked by the compiler (`tsc`) or editor and then **erased**: at runtime it's plain JavaScript, so types don't validate external data by themselves (use Zod etc. at boundaries).
- Run it by compiling (`tsc`), with tools (`tsx`, Vite, Bun, Deno), or directly in recent Node.js versions, which strip type annotations.

## Basic types

```text
let title: string = "Report";
let count = 3;                         // inferred as number: annotate less than you think
const tags: string[] = ["a", "b"];
const pair: [string, number] = ["age", 36];   // tuple
let anything: unknown;                 // safer than any: must narrow before use

function total(prices: number[], discount = 0): number {
  return prices.reduce((s, p) => s + p, 0) * (1 - discount);
}
```

## Object types, unions and narrowing

```typescript
type Status = "draft" | "published" | "archived";      // union of literal types

interface Post {
  id: number;
  title: string;
  status: Status;
  tags?: string[];                                     // optional
  readonly createdAt: Date;
}

type Shape =                                           // discriminated union
  | { kind: "circle"; radius: number }
  | { kind: "rect"; width: number; height: number };

function area(s: Shape): number {
  switch (s.kind) {                                    // narrowing by the "kind" field
    case "circle": return Math.PI * s.radius ** 2;
    case "rect": return s.width * s.height;
    default: {
      const never: never = s;                          // compile error if a case is missing
      return never;
    }
  }
}

function label(value: string | number | null): string {
  if (value === null) return "none";
  if (typeof value === "number") return value.toFixed(2);   // value is number here
  return value.toUpperCase();                               // value is string here
}

const post: Post = { id: 1, title: "Hello", status: "draft", createdAt: new Date(0) };
console.log(area({ kind: "rect", width: 3, height: 4 }), label(2), label("ts"), label(null), post.status);
```

```text
12 2.00 TS none draft
```

If you wrote `status: "deleted"` or `area({ kind: "triangle" })`, the compiler would refuse it. Narrowing tools: `typeof`, `instanceof`, `in`, equality checks, discriminant fields and custom **type guards** (`function isPost(x: unknown): x is Post`).

## Generics

Generics keep types connected between inputs and outputs:

```typescript
function first<T>(items: T[]): T | undefined {
  return items[0];
}

interface ApiResult<T> { ok: boolean; data?: T; error?: string }

function groupBy<T, K extends PropertyKey>(items: T[], key: (item: T) => K): Record<K, T[]> {
  const out = {} as Record<K, T[]>;
  for (const item of items) (out[key(item)] ??= []).push(item);
  return out;
}

const n = first([10, 20]);                        // number | undefined
const res: ApiResult<string[]> = { ok: true, data: ["a"] };
const byLen = groupBy(["ab", "cd", "efg"], (w) => w.length);
console.log(n, res.data?.length, byLen);
```

```text
10 1 { '2': [ 'ab', 'cd' ], '3': [ 'efg' ] }
```

Utility types transform types: `Partial<T>`, `Required<T>`, `Pick<T, "a" | "b">`, `Omit<T, "id">`, `Record<K, V>`, `ReturnType<typeof fn>`, `Awaited<T>`.

## Project setup

```text
npm install -D typescript @types/node
npx tsc --init
```

Key `tsconfig.json` settings: `"strict": true` (always: enables null checks and more), `"target"` and `"module"` (`"nodenext"` for Node.js), `"noUncheckedIndexedAccess": true` (array access may be undefined), `"outDir"`. Run `tsc --noEmit` in CI to type-check. Types for JavaScript libraries come from the package or `@types/...`.

## Common mistakes

- **Using `any`** to silence errors (it switches checking off); use `unknown` and narrow.
- **Type assertions** (`as Post`) on unvalidated external data.
- **Over-annotating** what TypeScript already infers.
- **Turning off `strict`** to make errors go away.

## Try it

Define a type for an API response that is either `{ status: "ok", data: User[] }` or `{ status: "error", message: string }`, and write a function that returns the number of users or throws the message.

Possible answer: `type Res = { status: "ok"; data: User[] } | { status: "error"; message: string };` and `function countUsers(r: Res): number { if (r.status === "error") throw new Error(r.message); return r.data.length; }` (narrowing by the `status` discriminant).

## Summary

- TypeScript adds compile-time types that are erased at runtime; validate external data separately.
- Use inference, unions, discriminated unions and narrowing to model data precisely.
- Generics and utility types keep types connected; use strict mode and type-check in CI.

## Key terms

- **Type inference:** The compiler working out types automatically.
- **Union type:** A value that can be one of several types.
- **Discriminated union:** Union distinguished by a common literal field.
- **Narrowing:** Refining a type with checks.
- **Generic:** A type parameter that keeps types connected.
