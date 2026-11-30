---
title: Fetch and async
module: 4
position: 3
minutes: 35
objectives:
  - Explain what an API and JSON are
  - Load data with fetch, async and await
  - Check the response status and handle errors with try and catch
  - Show loading and error states on the page
skills: [javascript-fetch-async]
sources:
  - title: "MDN: Using the Fetch API"
    url: https://developer.mozilla.org/en-US/docs/Web/API/Fetch_API/Using_Fetch
  - title: "MDN: Making network requests with JavaScript"
    url: https://developer.mozilla.org/en-US/docs/Learn_web_development/Core/Scripting/Network_requests
  - title: "MDN: Working with JSON"
    url: https://developer.mozilla.org/en-US/docs/Learn_web_development/Core/Scripting/JSON
  - title: "JSONPlaceholder: free fake API for testing"
    url: https://jsonplaceholder.typicode.com/
---

## Why this matters

Modern websites load data while you use them: new messages appear, a weather widget updates, search results show up as you type, all without reloading the page. They do it by requesting data from an **API** with JavaScript. This lesson shows you how, and it's the same technique that front-end developers use to connect a page to a back end.

## APIs and JSON

An **API** (application programming interface) on the web is a URL that returns **data** instead of a web page. The data usually comes as **JSON** (JavaScript Object Notation), text that looks exactly like JavaScript arrays and objects:

```text
[
  { "id": 1, "name": "Leanne Graham", "email": "Sincere@april.biz" },
  { "id": 2, "name": "Ervin Howell", "email": "Shanna@melissa.tv" }
]
```

In this lesson we use **JSONPlaceholder**, a free practice API with fake data. Open `https://jsonplaceholder.typicode.com/users` in your browser to see the JSON it returns.

## Why "async"?

Getting data over the network takes time: milliseconds on a good connection, seconds on a bad one. JavaScript doesn't freeze the page while it waits. Instead, `fetch` returns a **promise**: an object that says "the result will arrive later". The keywords `async` and `await` let you write code that waits for promises in a way that reads top to bottom:

```javascript
async function loadUsers() {
  const response = await fetch("https://jsonplaceholder.typicode.com/users");
  const users = await response.json();
  console.log(users.length, "users loaded");
  console.log(users[0].name);
}

loadUsers();
```

- `async` before a function allows `await` inside it.
- `await fetch(url)` sends a GET request and waits for the **response**.
- `await response.json()` waits for the body and turns the JSON text into JavaScript arrays and objects.

While the function waits, the rest of the page keeps working.

## Checking for errors

Two different things can go wrong:

1. **The request fails completely** (no internet, wrong domain): `fetch` throws an error.
2. **The server answers with an error status**, like `404` or `500`: `fetch` does **not** throw. You must check `response.ok`, which is `true` only for status codes 200–299.

Handle both with `try` and `catch`:

```javascript
async function loadUsers() {
  try {
    const response = await fetch("https://jsonplaceholder.typicode.com/users");
    if (!response.ok) {
      throw new Error(`Server responded with ${response.status}`);
    }
    const users = await response.json();
    console.log(`Loaded ${users.length} users`);
  } catch (error) {
    console.error("Could not load users:", error.message);
  }
}

loadUsers();
```

`throw new Error(…)` jumps to the `catch` block, so one place handles both kinds of failure.

## Showing data on the page

Combine fetch with the DOM from the last lesson. Always tell the user what's happening: **loading**, **error**, or the data.

`index.html`:

```html
<!doctype html>
<html lang="en">
  <head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>Team directory</title>
    <script src="script.js" defer></script>
  </head>
  <body>
    <main>
      <h1>Team directory</h1>
      <p id="status" role="status">Loading…</p>
      <ul id="people"></ul>
    </main>
  </body>
</html>
```

`script.js`:

```javascript
const statusText = document.querySelector("#status");
const list = document.querySelector("#people");

async function showPeople() {
  try {
    const response = await fetch("https://jsonplaceholder.typicode.com/users");
    if (!response.ok) {
      throw new Error(`HTTP ${response.status}`);
    }
    const people = await response.json();

    for (const person of people) {
      const li = document.createElement("li");
      li.textContent = `${person.name} (${person.email}), ${person.address.city}`;
      list.append(li);
    }
    statusText.textContent = `${people.length} people`;
  } catch (error) {
    statusText.textContent = "Sorry, the directory couldn't be loaded. Please try again later.";
    console.error(error);
  }
}

showPeople();
```

`role="status"` makes screen readers announce the text when it changes, so users who can't see the page hear "Loading…" and then the result. Notice the use of `textContent`: data from an API is text from someone else's server, so never put it into `innerHTML`.

> [!NOTE]
> Fetching a **local** file such as `data.json` doesn't work when you open your page by double-clicking it (the address starts with `file://`); browsers block it for security. Fetching from a public API over `https://` works. To fetch local files, run a small local server, for example the **Live Server** extension in VS Code, or `python -m http.server` in the project folder, then open `http://localhost:8000`.

## Sending data: POST

`fetch` can also send data. Pass an options object with the method, headers and a JSON body:

```javascript
async function createPost() {
  const response = await fetch("https://jsonplaceholder.typicode.com/posts", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ title: "Hello", body: "My first post", userId: 1 }),
  });
  const created = await response.json();
  console.log(response.status, created);
}
```

`JSON.stringify` turns a JavaScript object into JSON text. (JSONPlaceholder pretends to save the post and returns it with a new `id`; nothing is really stored.)

## Try it

1. Change the directory to show each person's company name too (`person.company.name`; look at the JSON to find it).
2. Load `https://jsonplaceholder.typicode.com/todos?userId=1` and show only the to-dos where `completed` is `false`. (Hint: `filter`.)
3. Break the URL on purpose (for example `/userz`) and check that your error message appears.

## Summary

- An API returns data, usually as JSON; `response.json()` turns it into arrays and objects.
- `fetch` returns a promise; `async` functions can `await` it so code reads top to bottom.
- `fetch` only throws for network failures; check `response.ok` for HTTP errors.
- Wrap the request in `try`/`catch` and show loading, error and success states on the page.
- Use `textContent` for API data; local files need a local server.

## Key terms

- **API:** A URL (or set of URLs) that programs use to get or send data.
- **JSON:** A text format for data that looks like JavaScript objects and arrays.
- **fetch:** The browser function that makes HTTP requests from JavaScript.
- **Promise:** An object representing a result that will be available later.
- **async / await:** Keywords for writing code that waits for promises.
- **response.ok:** True when the HTTP status code is between 200 and 299.
