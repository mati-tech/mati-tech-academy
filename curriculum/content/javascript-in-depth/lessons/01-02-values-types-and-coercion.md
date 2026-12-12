---
title: Values, types and coercion
module: 1
position: 2
minutes: 30
objectives:
  - Distinguish primitives from objects
  - Predict implicit type coercion and equality results
  - Handle numbers, BigInt, null and undefined correctly
skills: [js-language-core]
sources:
  - title: "MDN: JavaScript data types and data structures"
    url: https://developer.mozilla.org/en-US/docs/Web/JavaScript/Data_structures
  - title: "MDN: Equality comparisons and sameness"
    url: https://developer.mozilla.org/en-US/docs/Web/JavaScript/Equality_comparisons_and_sameness
  - title: "MDN: Number"
    url: https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Global_Objects/Number
---

## Why this matters

Many JavaScript bugs come from values silently changing type: `"5" + 1` is `"51"`, an empty form field compares equal to `0`, `0.1 + 0.2` isn't `0.3`. Knowing the rules lets you avoid the traps and read other people's code confidently.

## Seven primitives and objects

| Type | Examples | `typeof` |
| --- | --- | --- |
| string | `"hi"`, `` `x=${x}` `` | "string" |
| number | `42`, `3.14`, `NaN`, `Infinity` | "number" |
| bigint | `9007199254740993n` | "bigint" |
| boolean | `true` | "boolean" |
| undefined | missing value | "undefined" |
| null | intentional "no value" | **"object"** (a historic bug) |
| symbol | `Symbol("id")` | "symbol" |
| **object** | `{}`, `[]`, functions, dates, maps | "object" / "function" |

**Primitives are immutable and compared by value.** **Objects are compared by reference**: two different objects with the same contents are not equal.

```javascript
const a = { x: 1 }, b = { x: 1 }, c = a;
console.log(a === b, a === c);
c.x = 99;
console.log(a.x);                 // a and c point to the same object
console.log(typeof null, Array.isArray([]), typeof [], typeof (() => {}));
```

```text
false true
99
object true object function
```

## Numbers

All `number`s are 64-bit floating point (IEEE 754): integers are exact only up to `Number.MAX_SAFE_INTEGER` (2^53 − 1). Use **BigInt** beyond that, and integer cents (or a decimal library) for money.

```javascript
console.log(0.1 + 0.2, 0.1 + 0.2 === 0.3);
console.log(Math.abs(0.1 + 0.2 - 0.3) < Number.EPSILON);
console.log(2 ** 53 + 1, 2n ** 53n + 1n);
console.log(Number("42px"), parseInt("42px", 10), Number(""), NaN === NaN, Number.isNaN(NaN));
```

```text
0.30000000000000004 false
true
9007199254740992 9007199254740993n
NaN 42 0 false true
```

## Coercion

JavaScript converts types implicitly in some operations:

- `+` with any string concatenates: `"5" + 1` → `"51"`; other arithmetic converts to numbers: `"5" * 2` → `10`.
- **Truthiness:** the falsy values are `false`, `0`, `-0`, `0n`, `""`, `null`, `undefined`, `NaN`. Everything else is truthy, including `"0"`, `"false"`, `[]` and `{}`.
- **`==`** converts types with complex rules (`"" == 0` is true, `null == undefined` is true, `null == 0` is false). **`===`** compares without conversion. Use `===` always; the one common exception is `x == null` to check for both null and undefined.

```javascript
console.log("5" + 1, "5" - 1, true + 1, [] + [], [1, 2] + [3]);
console.log("" == 0, "0" == false, null == undefined, null === undefined);
console.log(Boolean("0"), Boolean([]), Boolean(""));
```

```text
51 4 2  1,23
true true true false
true true false
```

Convert **explicitly** instead: `Number(input)`, `String(n)`, `Boolean(x)`, and validate (`Number.isFinite(n)`).

## null, undefined and the modern operators

- `undefined`: not set (missing property, parameter not passed). `null`: deliberately empty.
- **Optional chaining** `user?.address?.city` returns `undefined` instead of throwing.
- **Nullish coalescing** `value ?? default` uses the default only for `null`/`undefined`, unlike `||`, which also replaces `0` and `""`.

```javascript
const settings = { volume: 0, theme: "" };
console.log(settings.volume || 50, settings.volume ?? 50);
console.log(settings.user?.name, JSON.stringify(settings.theme ?? "dark"));
```

```text
50 0
undefined ""
```

`??` kept `theme: ""` because an empty string isn't null or undefined.

## Common mistakes

- **Using `==`** and getting surprising matches.
- **`||` for defaults** when 0 or "" are valid values.
- **Floating-point money**.
- **`typeof x === "object"`** to detect objects (null passes too); check `x !== null` as well.

## Try it

Predict, then run: `[10, 1, 3].sort()`, `"3" > "12"`, `3 > "12"`.

Possible answers: `[1, 10, 3]` (default sort compares strings; use `sort((a, b) => a - b)`); `true` (string comparison, "3" > "1"); `false` (the string is converted to the number 12).

## Summary

- Seven primitive types plus objects; primitives compare by value, objects by reference.
- Numbers are floating point: beware precision and safe integer limits; use BigInt or integer cents.
- Prefer explicit conversion and `===`; know the falsy values; use `?.` and `??`.

## Key terms

- **Primitive:** An immutable value that isn't an object.
- **Coercion:** Automatic conversion between types.
- **Strict equality (===):** Comparison without type conversion.
- **Falsy:** Values treated as false in conditions.
- **Nullish coalescing (??):** Default only for null or undefined.
