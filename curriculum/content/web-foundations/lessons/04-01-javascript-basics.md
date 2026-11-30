---
title: JavaScript basics
module: 4
position: 1
minutes: 35
objectives:
  - Add JavaScript to a page and print to the Console
  - Use let and const, strings, numbers, booleans, arrays and objects
  - Write conditions with === and loops with for...of
  - Write and call functions, including arrow functions
skills: [javascript-dom]
sources:
  - title: "MDN: What is JavaScript?"
    url: https://developer.mozilla.org/en-US/docs/Learn_web_development/Core/Scripting/What_is_JavaScript
  - title: "MDN: JavaScript Guide"
    url: https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide
  - title: "MDN: Equality comparisons and sameness"
    url: https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide/Equality_comparisons_and_sameness
---

## Why this matters

HTML gives a page structure and CSS gives it style, but **JavaScript** makes it do things: show and hide menus, check forms, load new content without reloading, build whole applications in the browser. It's the only programming language every browser runs, which makes it one of the most used languages in the world. This lesson covers the core language; the next ones connect it to the page.

## Adding JavaScript to a page

Put your code in a file, `script.js`, and load it from the `<head>` with `defer`:

```html
<!doctype html>
<html lang="en">
  <head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>JavaScript basics</title>
    <script src="script.js" defer></script>
  </head>
  <body>
    <h1>Open the Console (F12) to see the output</h1>
  </body>
</html>
```

`defer` tells the browser to run the script after the HTML has been read, so your code can find the page's elements. It also works when you open the file directly from your computer.

```javascript
console.log("Hello from JavaScript!");
console.log(2 + 3);
```

`console.log()` prints to the browser Console (lesson 3 of module 1), like Python's `print()`. Every statement can end with a semicolon; this course always writes them.

## Variables: let and const

```javascript
const siteName = "mati-tech";
let visits = 0;
visits = visits + 1;
console.log(siteName, visits);
```

- `const` is for values that won't be reassigned. **Use it by default.**
- `let` is for values that will change.
- Names use **camelCase**: `totalPrice`, `userName`. (You may see `var` in old code; don't use it.)

## Types

| Type | Examples |
| --- | --- |
| String | `"hello"`, `'hello'`, `` `hello` `` |
| Number | `42`, `3.14`, `-7` (one type for whole and decimal numbers) |
| Boolean | `true`, `false` |
| `null` / `undefined` | "no value" / "not set yet" |
| Array | `["HTML", "CSS", "JS"]` |
| Object | `{ name: "Anna", age: 21 }` |

### Template literals

Backticks let you put values into text with `${}`:

```javascript
const name = "Anna";
const lessons = 12;
console.log(`${name} has finished ${lessons} lessons.`);
console.log(`That's ${lessons * 20} minutes of study.`);
```

### Numbers and strings

`+` adds numbers but **joins** strings, and if either side is a string, it joins:

```javascript
console.log(2 + 3);        // 5
console.log("2" + 3);      // "23"
console.log(Number("2") + 3); // 5
```

Text from inputs and forms is always a string; convert it with `Number()` before calculating.

## Conditions

```javascript
const score = 74;

if (score >= 90) {
  console.log("Excellent");
} else if (score >= 60) {
  console.log("Passed");
} else {
  console.log("Try again");
}
```

Conditions go in brackets and blocks in curly braces. Indentation is for readability only.

- `===` and `!==` mean equal and not equal (comparing value **and** type).
- `<`, `>`, `<=` and `>=` compare.
- `&&` means and, `||` means or, `!` means not.

> [!WARNING]
> Always use `===`, not `==`. The double version converts types first, so `"5" == 5` is `true`, which hides bugs. `"5" === 5` is `false`, as it should be.

## Arrays and loops

```javascript
const skills = ["HTML", "CSS"];
skills.push("JavaScript");       // add to the end
console.log(skills.length);      // 3
console.log(skills[0]);          // "HTML" (indexes start at 0)

for (const skill of skills) {
  console.log(`I know ${skill}`);
}

for (let i = 1; i <= 3; i++) {
  console.log(`Round ${i}`);
}
```

`for...of` goes through every item. The classic `for (let i = 1; i <= 3; i++)` counts: start at 1, continue while `i <= 3`, add 1 each time (`i++`).

Arrays have useful methods that take a function:

```javascript
const prices = [120, 45, 300, 80];
const expensive = prices.filter((p) => p > 100);
const withVat = prices.map((p) => p * 1.2);
console.log(expensive);   // [120, 300]
console.log(withVat);     // [144, 54, 360, 96]
```

## Objects

An **object** groups named values (like a Python dictionary):

```javascript
const course = {
  title: "Web Foundations",
  lessons: 15,
  free: true,
};

console.log(course.title);        // "Web Foundations"
course.lessons = 16;              // change a value
console.log(`${course.title}: ${course.lessons} lessons`);
```

Arrays of objects are how most data looks in JavaScript, including data from APIs (lesson 3).

## Functions

```javascript
function addVat(amount, rate = 20) {
  return amount * (100 + rate) / 100;
}

const square = (n) => n * n;

console.log(addVat(1000));     // 1200
console.log(addVat(1000, 10)); // 1100
console.log(square(7));        // 49
```

- `function name(parameters) { … }` declares a function; `return` sends a value back.
- `(n) => n * n` is an **arrow function**, a short form used everywhere in modern JavaScript, especially when passing a function to another one, as with `filter` and `map`.

## Example: a small grade report

```javascript
const students = [
  { name: "Anna", score: 87 },
  { name: "Ivan", score: 52 },
  { name: "Olga", score: 95 },
];

function grade(score) {
  if (score >= 90) return "A";
  if (score >= 70) return "B";
  if (score >= 50) return "C";
  return "F";
}

let total = 0;
for (const s of students) {
  console.log(`${s.name}: ${s.score} (${grade(s.score)})`);
  total += s.score;
}
console.log(`Average: ${(total / students.length).toFixed(1)}`);
```

```text
Anna: 87 (B)
Ivan: 52 (C)
Olga: 95 (A)
Average: 78.0
```

`toFixed(1)` formats a number with one decimal place.

## Try it

Create `index.html` and `script.js` and in the script:

1. Make an array of three film titles and print each with `for...of`.
2. Write `isEven(n)` that returns `true` or `false`, and test it with `console.log`.
3. Make an object for a book (title, author, year) and print a sentence about it with a template literal.

## Summary

- Load scripts with `<script src="script.js" defer></script>` in the head; print with `console.log()`.
- `const` by default, `let` when a value changes.
- Strings, numbers, booleans, arrays `[…]` and objects `{…}` are the core types; template literals use `${}`.
- Use `===` and `!==` for comparisons; convert strings with `Number()`.
- `for...of` loops over arrays; `filter` and `map` transform them.
- Functions: `function name() {}` or arrow functions `(x) => …`.

## Key terms

- **JavaScript:** The programming language that runs in web browsers.
- **const / let:** Keywords that declare variables that can't / can be reassigned.
- **Template literal:** A string in backticks that can contain `${}` expressions.
- **Array:** An ordered list of values.
- **Object:** A collection of named values.
- **Arrow function:** A short way to write a function: `(x) => x * 2`.
