---
title: Selectors and the cascade
module: 3
position: 1
minutes: 30
objectives:
  - Link a stylesheet to a page and write CSS rules
  - Select elements by type, class, ID, attribute, state and position
  - Explain which rule wins using the cascade, specificity and source order
  - Explain which properties are inherited
skills: [css-styling]
sources:
  - title: "MDN: CSS styling basics"
    url: https://developer.mozilla.org/en-US/docs/Learn_web_development/Core/Styling_basics
  - title: "MDN: Handling conflicts (cascade, specificity, inheritance)"
    url: https://developer.mozilla.org/en-US/docs/Learn_web_development/Core/Styling_basics/Handling_conflicts
---

## Why this matters

HTML says what things are; **CSS** (Cascading Style Sheets) says how they look: colours, fonts, spacing, layout. The hardest part of CSS for beginners isn't remembering properties, it's understanding **why a style doesn't apply**. The answer is almost always the cascade and specificity, which this lesson explains.

## Linking a stylesheet

Put your CSS in a separate file, `style.css`, next to your HTML, and link it in the `<head>`:

```html
<!doctype html>
<html lang="en">
  <head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>Styled page</title>
    <link rel="stylesheet" href="style.css">
  </head>
  <body>
    <h1>Hello, CSS!</h1>
    <p class="intro">This paragraph is styled by style.css.</p>
  </body>
</html>
```

One stylesheet can style every page of your site: change it once and the whole site updates.

## Anatomy of a rule

```css
p {
  color: #333333;
  line-height: 1.6;
}
```

- `p` is the **selector**: which elements the rule applies to.
- `color: #333333;` is a **declaration**: a **property** and a **value**, ending with a semicolon.
- `/* comments look like this */`

Colours can be written as names (`tomato`), hex codes (`#ff6347`), or `rgb(255 99 71)`.

## Selectors

| Selector | Selects | Example |
| --- | --- | --- |
| `p` | Every element of that **type** | `h2 { … }` |
| `.intro` | Every element with that **class** | `<p class="intro">` |
| `#signup` | The one element with that **ID** | `<form id="signup">` |
| `a:hover` | An element in a **state** (pseudo-class) | `button:focus`, `li:first-child` |
| `nav a` | `a` elements **inside** a `nav` (descendant) | |
| `ul > li` | `li` elements that are **direct children** of a `ul` | |
| `h1, h2` | **Both** (a list) | |
| `input[type="email"]` | Elements with a matching **attribute** | |

**Classes** are the workhorse of CSS: you can put the same class on many elements, and an element can have several classes, `class="card featured"`.

```css
.card {
  border: 1px solid #dddddd;
  border-radius: 8px;
}

.card.featured {
  border-color: gold;
}

nav a {
  text-decoration: none;
}

a:hover,
a:focus-visible {
  text-decoration: underline;
}

li:nth-child(odd) {
  background: #f5f5f5;
}
```

`.card.featured` (no space) means "has both classes". `:focus-visible` styles an element focused with the keyboard: always give keyboard users a visible focus style.

## The cascade: when rules conflict

Often two rules set the same property on the same element:

```css
p {
  color: blue;
}

.intro {
  color: green;
}
```

`<p class="intro">` is green. The browser decides using these steps, in order:

1. **Importance:** `!important` declarations beat normal ones (avoid `!important`; it makes styles very hard to change later).
2. **Specificity:** the more specific selector wins.
3. **Source order:** if specificity is equal, the rule that comes **later** wins.

### Specificity

Specificity is a score in three columns, compared from left to right:

| Column | Counts | Example selector | Score |
| --- | --- | --- | --- |
| IDs | each `#id` | `#main` | 1-0-0 |
| Classes | each `.class`, `:pseudo-class`, `[attribute]` | `.card.featured` | 0-2-0 |
| Types | each element name | `nav ul li` | 0-0-3 |

Examples:

- `.intro` (0-1-0) beats `p` (0-0-1).
- `nav .link` (0-1-1) beats `.link` (0-1-0).
- `#header a` (1-0-1) beats `.nav .menu a` (0-2-1): one ID beats any number of classes.
- Styles in an HTML `style="…"` attribute beat all selectors.

> [!TIP]
> Style mostly with **classes** and keep selectors short. Avoid IDs and `!important` for styling: their high specificity makes later changes painful. When a style doesn't apply, inspect the element in DevTools: overridden declarations are shown crossed out, with the rule that won above them.

## Inheritance

Some properties are passed down from a parent to its children: mostly **text** properties such as `color`, `font-family`, `font-size` and `line-height`. That's why you can set the font once on `body`:

```css
body {
  font-family: system-ui, sans-serif;
  color: #222222;
}
```

Every paragraph, heading and list inherits them. **Box** properties such as `margin`, `padding`, `border`, `width` and `background` are **not** inherited (imagine every child getting its parent's border!).

## Example: why isn't my link red?

```css
#nav a {
  color: white;
}

.danger {
  color: red;
}
```

`<a class="danger">` inside `<nav id="nav">` stays white: `#nav a` scores 1-0-1, `.danger` only 0-1-0. Fix it by lowering the first selector's specificity (`.nav a`, using a class on the nav) or making the second more specific (`.nav .danger`).

## Try it

Link a `style.css` to your "about me" page. Set a font and text colour on `body`, a different colour for `h1` and `h2`, give your links a hover and focus style, and give one paragraph a class with a background colour. Then inspect an element in DevTools and find which of your rules apply to it.

## Summary

- Link CSS with `<link rel="stylesheet" href="style.css">` in the head.
- A rule is a selector plus declarations (`property: value;`).
- Select by type, `.class`, `#id`, `:state`, descendant, child and attribute.
- Conflicts are decided by importance, then specificity (IDs > classes > types), then source order.
- Text properties are inherited; box properties are not.

## Key terms

- **CSS:** The language that describes how HTML elements look.
- **Selector:** The part of a rule that chooses which elements it applies to.
- **Declaration:** A property and value pair, like `color: red;`.
- **Class:** A reusable name given to elements with the class attribute, selected with `.name`.
- **Cascade:** The rules that decide which declaration wins when several apply.
- **Specificity:** A score that makes more specific selectors win over general ones.
- **Inheritance:** Children taking certain property values from their parent.
