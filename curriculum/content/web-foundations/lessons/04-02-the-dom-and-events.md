---
title: The DOM and events
module: 4
position: 2
minutes: 35
objectives:
  - Find elements on the page with querySelector
  - Change text, classes and styles from JavaScript
  - Create and remove elements
  - Respond to clicks, typing and form submissions with addEventListener
skills: [javascript-dom]
sources:
  - title: "MDN: DOM scripting introduction"
    url: https://developer.mozilla.org/en-US/docs/Learn_web_development/Core/Scripting/DOM_scripting
  - title: "MDN: Introduction to events"
    url: https://developer.mozilla.org/en-US/docs/Learn_web_development/Core/Scripting/Events
  - title: "MDN: Element.classList"
    url: https://developer.mozilla.org/en-US/docs/Web/API/Element/classList
---

## Why this matters

This is where JavaScript meets the page. The browser turns your HTML into a tree of objects called the **DOM** (Document Object Model), and JavaScript can read and change that tree: update text, show and hide things, add items to a list, react to clicks. Every interactive feature on the web, from a dark-mode switch to a shopping cart, works this way.

## The DOM

When the browser reads this HTML:

```html
<body>
  <h1>Shopping list</h1>
  <ul id="list">
    <li>Milk</li>
  </ul>
</body>
```

it builds a tree: `body` contains `h1` and `ul`, and `ul` contains an `li`. Each element is an object JavaScript can work with. The Elements panel in DevTools shows this live tree, which is why it changes when your script changes the page.

## Finding elements

```javascript
const heading = document.querySelector("h1");
const list = document.querySelector("#list");
const items = document.querySelectorAll("li");
```

- `document.querySelector(selector)` returns the **first** element matching a CSS selector (the same selectors as in CSS), or `null` if there's none.
- `document.querySelectorAll(selector)` returns **all** matches, which you can loop over with `for...of`.

## Changing elements

```javascript
const heading = document.querySelector("h1");
heading.textContent = "My shopping list";

const box = document.querySelector(".message");
box.classList.add("visible");
box.classList.remove("error");
box.classList.toggle("dark");

const photo = document.querySelector("img");
photo.src = "cat.jpg";
photo.alt = "A ginger cat";
```

| To change… | Use |
| --- | --- |
| Text | `element.textContent = "…"` |
| CSS classes | `element.classList.add/remove/toggle("name")` |
| An attribute | `element.src = "…"`, `element.setAttribute("aria-expanded", "true")` |
| A style directly | `element.style.color = "red"` (prefer classes) |
| A form field's value | `input.value` |

Prefer **classes** over inline styles: put the look in CSS (`.hidden { display: none; }`) and switch the class in JavaScript.

> [!WARNING]
> Use `textContent` for text that comes from users or other sites. `innerHTML` interprets the text as HTML, so a "name" like `<img src=x onerror=…>` would run someone else's code on your page. This attack is called **cross-site scripting (XSS)**.

## Creating and removing elements

```javascript
const list = document.querySelector("#list");

const item = document.createElement("li");
item.textContent = "Bread";
list.append(item);

const first = list.querySelector("li");
first.remove();
```

`createElement` makes a new element, `append` adds it at the end of a parent, and `remove` deletes an element.

## Events

An **event** is something that happens: a click, a key press, a form being submitted. `addEventListener` runs a function when it happens:

```javascript
const button = document.querySelector("#theme");

button.addEventListener("click", () => {
  document.body.classList.toggle("dark");
});
```

Common events:

| Event | Fires when |
| --- | --- |
| `click` | An element is clicked (or activated with Enter or Space on a button) |
| `input` | The value of a field changes as the user types |
| `change` | A select, checkbox or field's value is committed |
| `submit` | A form is submitted |
| `keydown` | A key is pressed |

The function receives an **event object** with details, such as `event.target` (the element that fired the event) or `event.key` (which key).

### Handling a form

By default, submitting a form loads a new page. To handle it in JavaScript, call `event.preventDefault()`:

```javascript
const form = document.querySelector("#add-form");
const input = document.querySelector("#item");
const list = document.querySelector("#list");

form.addEventListener("submit", (event) => {
  event.preventDefault();
  const text = input.value.trim();
  if (text === "") {
    return;
  }
  const li = document.createElement("li");
  li.textContent = text;
  list.append(li);
  input.value = "";
  input.focus();
});
```

Using a real `<form>` (rather than a click on a button alone) means pressing **Enter** in the field works too, and the HTML validation from the forms lesson still applies.

## Example: a shopping list

`index.html`:

```html
<!doctype html>
<html lang="en">
  <head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>Shopping list</title>
    <style>
      body { font-family: system-ui, sans-serif; max-width: 30rem; margin: 2rem auto; padding: 0 1rem; }
      .done { text-decoration: line-through; color: #6e7781; }
      li { padding: 0.25rem 0; cursor: pointer; }
    </style>
    <script src="script.js" defer></script>
  </head>
  <body>
    <h1>Shopping list</h1>
    <form id="add-form">
      <label for="item">New item</label>
      <input id="item" name="item" required>
      <button type="submit">Add</button>
    </form>
    <p id="count">0 items</p>
    <ul id="list"></ul>
  </body>
</html>
```

`script.js`:

```javascript
const form = document.querySelector("#add-form");
const input = document.querySelector("#item");
const list = document.querySelector("#list");
const count = document.querySelector("#count");

function updateCount() {
  const n = list.querySelectorAll("li").length;
  count.textContent = n === 1 ? "1 item" : `${n} items`;
}

form.addEventListener("submit", (event) => {
  event.preventDefault();
  const text = input.value.trim();
  if (!text) return;
  const li = document.createElement("li");
  li.textContent = text;
  list.append(li);
  input.value = "";
  updateCount();
});

list.addEventListener("click", (event) => {
  if (event.target.matches("li")) {
    event.target.classList.toggle("done");
  }
});
```

Clicking an item crosses it out. One listener on the `<ul>` handles clicks on every `<li>`, even ones added later, because clicks **bubble up** from the item to its parents. This technique is called **event delegation**.

## Try it

1. Add a "Clear done items" button to the shopping list that removes every `li` with the class `done`. (Hint: `list.querySelectorAll(".done")` and `remove()` in a loop, then `updateCount()`.)
2. Build a character counter: a `<textarea maxlength="200">` and a paragraph that shows `Characters left: 200`, updated on the `input` event.

## Summary

- The DOM is the browser's live tree of the page; JavaScript can read and change it.
- Find elements with `querySelector` and `querySelectorAll`.
- Change `textContent`, `classList`, attributes and `value`; prefer classes to inline styles; avoid `innerHTML` with user text.
- Create with `createElement` and `append`; delete with `remove`.
- React to events with `addEventListener`; call `preventDefault()` to handle a form submission yourself.

## Key terms

- **DOM:** The browser's tree of objects representing the page.
- **querySelector:** A method that finds the first element matching a CSS selector.
- **Event:** Something that happens on the page, such as a click or a form submission.
- **Event listener:** A function that runs when a particular event happens.
- **preventDefault:** A method that stops the browser's default action for an event.
- **Event delegation:** Handling events for many children with one listener on their parent.
