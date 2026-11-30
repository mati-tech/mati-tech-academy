---
title: A data dashboard from a public API
kind: homework
submit: [file, link, text]
points: 20
minutes: 90
---

## Task

Build `dashboard.html` with `style.css` and `script.js` that loads data from JSONPlaceholder (`https://jsonplaceholder.typicode.com`) and displays it nicely.

1. Load `/users` and show each user as a **card** in a responsive grid: name, email, city and company name.
2. Show a **loading** message while waiting, and a friendly **error** message if the request fails (test it by breaking the URL). Use `role="status"` on the message.
3. Add a **search field** that filters the cards by name as the user types, without fetching again.
4. When a card's "Show to-dos" button is clicked, load `/todos?userId=<id>` for that user and show how many of their to-dos are completed and how many aren't.
5. Use `textContent` (not `innerHTML`) for all data from the API.

## What to hand in

Your files or a link, and screenshots of the loaded cards, the search in use, a user's to-do counts, and the error message.

## How it's graded

| Criterion | Points |
| --- | --- |
| Users loaded with fetch and async/await, shown as cards | 5 |
| Loading and error states, with response.ok checked | 4 |
| Search filters the cards as you type | 4 |
| To-do counts loaded on demand for the chosen user | 4 |
| Responsive grid; textContent used for API data | 3 |

## Hints

Keep the loaded users in an array (`let allUsers = [];`) and write a `render(users)` function that clears the grid (`grid.replaceChildren()`) and draws the given users. The search then calls `render` with a filtered array.
