---
title: Forms and accessibility
module: 2
position: 3
minutes: 35
objectives:
  - Build forms with text, email, number, select, radio, checkbox and textarea fields
  - Connect every field to a label and group related options with fieldset and legend
  - Use built-in validation attributes such as required, min and maxlength
  - Check a page for basic accessibility
skills: [html-semantic-accessible]
sources:
  - title: "MDN: Your first form"
    url: https://developer.mozilla.org/en-US/docs/Learn_web_development/Extensions/Forms/Your_first_form
  - title: "MDN: HTML, a good basis for accessibility"
    url: https://developer.mozilla.org/en-US/docs/Learn_web_development/Core/Accessibility/HTML
  - title: "MDN: Client-side form validation"
    url: https://developer.mozilla.org/en-US/docs/Learn_web_development/Extensions/Forms/Form_validation
---

## Why this matters

Forms are how people talk back to a website: signing up, logging in, searching, paying, sending a message. A badly built form is frustrating for everyone and impossible for some: without labels, a screen reader just says "edit text, edit text" and the user has no idea what to type. Good forms are a large part of what makes a site **accessible**: usable by everyone, including people with disabilities.

## A first form

```html
<form action="/subscribe" method="post">
  <label for="name">Your name</label>
  <input type="text" id="name" name="name" required>

  <label for="email">Email</label>
  <input type="email" id="email" name="email" required>

  <button type="submit">Subscribe</button>
</form>
```

- `<form>` wraps the fields. `action` is the URL the data is sent to and `method` is the HTTP method (lesson 1 of module 1). In module 4 you'll handle forms with JavaScript instead.
- `<input>` is a field. `type` decides what kind; `name` is the key the value is sent under.
- `<button type="submit">` sends the form.

### Labels: the most important part

Every field needs a `<label>`. Its `for` attribute must match the field's `id`:

```html
<label for="phone">Phone number</label>
<input type="tel" id="phone" name="phone">
```

This connection does two things: screen readers read "Phone number" when the field is focused, and **clicking the label** puts the cursor in the field, which gives everyone a bigger target. A placeholder text inside the field is **not** a replacement for a label: it disappears as soon as you type.

## Field types

| Element | For | Example |
| --- | --- | --- |
| `<input type="text">` | Short text | Name, city |
| `<input type="email">` | Email address, checked automatically | `anna@example.com` |
| `<input type="password">` | Hidden text | Password |
| `<input type="number">` | Numbers, with optional `min`, `max` and `step` | Age, quantity |
| `<input type="date">` | A date picker | Date of birth |
| `<input type="tel">` | Phone numbers (shows a number pad on phones) | Phone |
| `<textarea>` | Several lines of text | A message |
| `<select>` with `<option>` | Choose one from a list | Country |
| `<input type="radio">` | Choose exactly one of a few options | Delivery method |
| `<input type="checkbox">` | Yes/no, or several of a few options | "I agree", interests |

On phones, the right `type` also shows the right keyboard: an `@` key for email, numbers for `tel` and `number`.

## Grouping options: fieldset and legend

Radio buttons and checkboxes that belong together go in a `<fieldset>`, with a `<legend>` as the group's question. All radio buttons in a group share the same `name`, so only one can be selected:

```html
<fieldset>
  <legend>Delivery method</legend>

  <input type="radio" id="courier" name="delivery" value="courier" checked>
  <label for="courier">Courier</label>

  <input type="radio" id="pickup" name="delivery" value="pickup">
  <label for="pickup">Pick up from a store</label>
</fieldset>
```

A screen reader announces "Delivery method, Courier, radio button, 1 of 2". Without the legend, the user would hear just "Courier", with no question.

## Built-in validation

HTML can check input before the form is sent, with no JavaScript:

| Attribute | Rule |
| --- | --- |
| `required` | Can't be empty |
| `type="email"`, `type="url"` | Must look like an email address or URL |
| `min`, `max`, `step` | Number or date limits |
| `minlength`, `maxlength` | Text length limits |
| `pattern` | Must match a pattern, for example `pattern="[0-9]{6}"` for a 6-digit postcode |

If a rule fails, the browser stops the submission and shows a message next to the field.

> [!WARNING]
> Browser validation is for convenience only: anyone can switch it off. A real website must **check the data again on the server** before using it.

## A complete example

```html
<!doctype html>
<html lang="en">
  <head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>Course sign-up</title>
  </head>
  <body>
    <main>
      <h1>Sign up for a free trial lesson</h1>
      <form action="/signup" method="post">
        <p>
          <label for="full-name">Full name</label>
          <input type="text" id="full-name" name="full_name" autocomplete="name" required>
        </p>
        <p>
          <label for="email">Email</label>
          <input type="email" id="email" name="email" autocomplete="email" required>
        </p>
        <p>
          <label for="age">Age</label>
          <input type="number" id="age" name="age" min="14" max="99">
        </p>
        <p>
          <label for="course">Course</label>
          <select id="course" name="course" required>
            <option value="">Choose a course</option>
            <option value="python">Programming with Python</option>
            <option value="web">Web Foundations</option>
          </select>
        </p>
        <fieldset>
          <legend>Preferred time</legend>
          <input type="radio" id="morning" name="time" value="morning">
          <label for="morning">Morning</label>
          <input type="radio" id="evening" name="time" value="evening" checked>
          <label for="evening">Evening</label>
        </fieldset>
        <p>
          <label for="message">Anything we should know? (optional)</label>
          <textarea id="message" name="message" rows="4" maxlength="500"></textarea>
        </p>
        <p>
          <input type="checkbox" id="terms" name="terms" required>
          <label for="terms">I agree to be contacted about the trial lesson</label>
        </p>
        <button type="submit">Book my lesson</button>
      </form>
    </main>
  </body>
</html>
```

`autocomplete` tells the browser which saved details it can fill in, saving users typing.

## An accessibility checklist

Use this for every page you build:

- Every image has a meaningful `alt` (or `alt=""` if it's decorative).
- Headings form a logical outline: one `<h1>`, then `<h2>`, `<h3>`.
- Every form field has a connected `<label>`; groups use `<fieldset>` and `<legend>`.
- Links and buttons have text that makes sense on its own: "Download the timetable", not "click here".
- Everything works with the keyboard alone (Tab, Shift + Tab, Enter, Space, arrow keys).
- `<html lang>` is set.
- Text has enough contrast with its background (you'll check this in the CSS module).

## Try it

Add a contact form to your "about me" page with a name, an email, a subject chosen from a `<select>`, a message `<textarea>` and a submit button. Make name, email and message required. Then use only the keyboard to fill it in and submit it, and try submitting it empty to see the validation messages.

## Summary

- Forms use `<form>`, fields (`<input>`, `<select>`, `<textarea>`) and a submit `<button>`.
- Every field needs a `<label for="id">`; placeholders aren't labels.
- Group radio buttons and checkboxes in `<fieldset>` with a `<legend>`; radios in a group share a `name`.
- `required`, `min`, `max`, `minlength`, `maxlength` and `pattern` validate in the browser, but servers must check again.
- Check every page against the accessibility checklist.

## Key terms

- **Form:** A set of fields for the user to fill in and send.
- **Label:** Text connected to a field, read by screen readers and clickable.
- **fieldset and legend:** An element that groups related fields, and its caption.
- **Validation:** Checking that input follows the rules before using it.
- **Accessibility:** Making a website usable by everyone, including people with disabilities.
