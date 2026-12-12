---
title: Collections and immutable data
module: 3
position: 1
minutes: 30
objectives:
  - Use Map, Set, WeakMap and WeakRef appropriately
  - Destructure, spread and copy data safely
  - Work with JSON and structuredClone
skills: [js-language-core]
sources:
  - title: "MDN: Keyed collections"
    url: https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide/Keyed_collections
  - title: "MDN: structuredClone()"
    url: https://developer.mozilla.org/en-US/docs/Web/API/Window/structuredClone
  - title: "MDN: Destructuring"
    url: https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Operators/Destructuring
---

## Why this matters

Plain objects and arrays do a lot, but they're not always the right tool: object keys are always strings, checking membership in an array is slow, and copying nested data wrongly creates bugs where changing one thing changes another. Choosing the right collection and copying correctly prevents a whole class of errors.

## Map and Set

- **Map:** key-value pairs where **keys can be any type** (objects too), insertion order is kept, `size` is built in, and there are no inherited keys like `toString`. Use it for dictionaries that change often or use non-string keys.
- **Set:** unique values with fast `has()`. Newer methods: `union`, `intersection`, `difference`, `isSubsetOf`.

```javascript
const visits = new Map();
for (const page of ["/", "/about", "/", "/blog", "/"]) visits.set(page, (visits.get(page) ?? 0) + 1);
console.log(visits, visits.size, [...visits].sort((a, b) => b[1] - a[1])[0]);

const tags = new Set(["js", "web", "js", "node"]);
const wanted = new Set(["node", "rust"]);
console.log(tags.has("js"), [...tags], [...tags.intersection(wanted)], [...new Set([3, 1, 3, 2])]);
```

```text
Map(3) { '/' => 3, '/about' => 1, '/blog' => 1 } 3 [ '/', 3 ]
true [ 'js', 'web', 'node' ] [ 'node' ] [ 3, 1, 2 ]
```

**WeakMap / WeakSet:** keys must be objects and are held **weakly**: if nothing else references the key object, it can be garbage-collected with its entry. Use them to attach data to objects you don't own (for example caching per DOM element) without leaking memory. **WeakRef** and **FinalizationRegistry** exist for advanced caches; avoid unless needed.

## Destructuring and spread

```javascript
const user = { name: "Ada", address: { city: "London" }, roles: ["admin", "dev"] };
const { name, address: { city }, roles: [firstRole, ...otherRoles], age = 30 } = user;
console.log(name, city, firstRole, otherRoles, age);

const merged = { ...user, name: "Ada L." };       // copy and override
const [a, b] = [1, 2]; const [x, y] = [b, a];     // swap
console.log(merged.name, user.name, x, y);
```

```text
Ada London admin [ 'dev' ] 30
Ada L. Ada 2 1
```

## Shallow vs deep copies

Spread (`{...obj}`, `[...arr]`), `Object.assign` and `Array.from` make **shallow** copies: nested objects are still **shared**.

```javascript
const original = { name: "Team", members: [{ name: "Ada" }] };
const shallow = { ...original };
const deep = structuredClone(original);
shallow.members[0].name = "Changed";
console.log(original.members[0].name, deep.members[0].name);

const event = { at: new Date("2026-01-02T03:04:05Z"), tags: new Set(["a"]) };
console.log(JSON.parse(JSON.stringify(event)), structuredClone(event).at instanceof Date);
```

```text
Changed Ada
{ at: '2026-01-02T03:04:05.000Z', tags: {} } true
```

`structuredClone` deep-copies most data (Dates, Maps, Sets, nested objects, cycles) but not functions or class prototypes. The old trick `JSON.parse(JSON.stringify(x))` loses Dates (become strings), Maps/Sets (become `{}`), `undefined` and functions.

## Immutability

Treating data as immutable (create new versions instead of modifying) makes changes visible and predictable; it's how React and Redux state work.

```text
const next = { ...state, todos: state.todos.map(t => t.id === id ? { ...t, done: true } : t) };
```

`Object.freeze` prevents changes but only at the top level (shallow). Libraries such as Immer let you write mutation-style code that produces immutable updates.

## JSON

`JSON.stringify(value, replacer, indent)` and `JSON.parse(text, reviver)`. JSON supports strings, numbers, booleans, null, arrays and plain objects only. Always wrap `JSON.parse` of external input in `try/catch` and validate the shape (lesson 3.2).

## Common mistakes

- **Using objects as dictionaries with user-provided keys** (`__proto__`, `constructor` problems; lesson 6.2): use `Map` or `Object.create(null)`.
- **Shallow copying nested state** and mutating shared parts.
- **Using arrays for membership checks** in large loops instead of `Set`.
- **Object keys silently converted to strings** (`obj[1]` and `obj["1"]` are the same).

## Try it

Remove duplicate users (same `email`, case-insensitive) from an array, keeping the first occurrence.

Possible answer: `const seen = new Set(); const unique = users.filter(u => { const k = u.email.toLowerCase(); if (seen.has(k)) return false; seen.add(k); return true; });` or `[...new Map(users.toReversed().map(u => [u.email.toLowerCase(), u])).values()].reverse()`.

## Summary

- Map for flexible keys and frequent updates, Set for uniqueness and fast membership, WeakMap for per-object metadata without leaks.
- Destructuring and spread unpack and combine data; spread copies are shallow.
- Use structuredClone for deep copies, treat state as immutable, and validate JSON.

## Key terms

- **Map / Set:** Keyed and unique-value collections.
- **WeakMap:** Map with weakly held object keys.
- **Shallow copy:** Copies the top level only.
- **structuredClone:** Built-in deep copy.
- **Immutability:** Creating new values instead of changing existing ones.
