---
title: An accessible registration form
kind: homework
submit: [file, text]
points: 15
minutes: 45
---

## Task

Build `register.html`: a registration form for an event of your choice (a hackathon, a workshop, a sports day).

Required:

1. A complete page skeleton with `<main>` and an `<h1>`.
2. Fields for: full name, email, phone (`type="tel"`), age (number, with sensible `min` and `max`), and a date or a choice of session.
3. A `<select>` with at least four options.
4. A `<fieldset>` with a `<legend>` containing at least three radio buttons, and another group of at least two checkboxes.
5. A `<textarea>` with a `maxlength`.
6. A required "I agree" checkbox and a submit button with descriptive text.
7. Every field has a correctly connected label. Use `required` on the fields that really are required, and `autocomplete` on name, email and phone.

Then test it:

- Submit it empty: which messages appear?
- Fill it in using **only the keyboard**. Write down anything that was hard to reach or unclear.
- Validate the HTML with the W3C validator.

## What to hand in

`register.html`, the validator result, and a few sentences on your keyboard test.

## How it's graded

| Criterion | Points |
| --- | --- |
| All required field types present | 4 |
| Every field has a connected label; groups use fieldset and legend | 4 |
| Sensible validation attributes and autocomplete | 3 |
| Valid HTML | 2 |
| Keyboard test described | 2 |
