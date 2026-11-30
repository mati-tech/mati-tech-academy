---
title: An interactive FAQ and theme switch
kind: homework
submit: [file, link, text]
points: 15
minutes: 60
---

## Task

Build `faq.html` with `style.css` and `script.js`:

1. **FAQ accordion:** at least four questions. Each question is a `<button>`; its answer is in a paragraph below it, hidden at first with a `.hidden` class. Clicking a question shows or hides its answer. Update the button's `aria-expanded` attribute to `"true"` or `"false"` so screen readers know whether it's open.
2. **Theme switch:** a button that toggles a `dark` class on `<body>`. In CSS, `.dark` changes the background and text colours (keep the contrast readable). The button's text changes between "Dark mode" and "Light mode".
3. **Search:** a text field that filters the FAQ as the user types (`input` event): hide questions that don't contain the typed text (ignore upper and lower case with `.toLowerCase()`), and show "No matching questions" when nothing matches.

Everything must work with the keyboard alone.

## What to hand in

Your three files (or a link) and a short screen recording or screenshots showing each feature.

## How it's graded

| Criterion | Points |
| --- | --- |
| Accordion opens and closes, aria-expanded updated | 5 |
| Theme switch works, button text updates, contrast readable | 4 |
| Search filters as you type, with a "no matches" message | 4 |
| Works with the keyboard; uses classes rather than inline styles | 2 |

## Hints

`button.nextElementSibling` gives the element right after the button, which is handy for finding its answer. `text.includes(query)` checks whether a string contains another.
