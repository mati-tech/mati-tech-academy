---
title: The box model and typography
module: 3
position: 2
minutes: 30
objectives:
  - Explain content, padding, border and margin
  - Use box-sizing border-box to make sizes predictable
  - Use units such as px, rem, em and percent
  - Style text for readability with fonts, sizes, line height and contrast
skills: [css-styling]
sources:
  - title: "MDN: The box model"
    url: https://developer.mozilla.org/en-US/docs/Learn_web_development/Core/Styling_basics/Box_model
  - title: "MDN: Fundamental text and font styling"
    url: https://developer.mozilla.org/en-US/docs/Learn_web_development/Core/Text_styling/Fundamentals
  - title: "MDN: CSS values and units"
    url: https://developer.mozilla.org/en-US/docs/Learn_web_development/Core/Styling_basics/Values_and_units
---

## Why this matters

Almost every layout problem ("why is this box too wide?", "why is there a gap here?") comes from the **box model**. And most of what makes a page pleasant to read is **typography**: the right font size, line length, spacing and contrast. Get these two right and even a simple page looks professional.

## Every element is a box

The browser draws every element as a rectangle made of four layers:

| Layer | Property | What it is |
| --- | --- | --- |
| **Content** | `width`, `height` | The text or image itself |
| **Padding** | `padding` | Space **inside** the border, around the content (takes the background colour) |
| **Border** | `border` | A line around the padding |
| **Margin** | `margin` | Space **outside** the border, pushing other elements away (always transparent) |

```css
.card {
  width: 300px;
  padding: 16px;
  border: 2px solid #cccccc;
  margin: 24px;
  background: #fafafa;
}
```

### Shorthand values

`padding` and `margin` take one to four values, going clockwise from the top:

| Written | Means |
| --- | --- |
| `padding: 16px;` | 16px on all four sides |
| `padding: 8px 16px;` | 8px top and bottom, 16px left and right |
| `padding: 8px 16px 24px 32px;` | top, right, bottom, left |

`margin: 0 auto;` with a `width` or `max-width` centres a block horizontally.

### box-sizing: border-box

By default, `width` sets only the **content** width. The `.card` above is actually 300 + 16 + 16 + 2 + 2 = **336px** wide, which surprises everyone. With `box-sizing: border-box`, `width` includes padding and border, so the card is exactly 300px. Almost every modern stylesheet starts with:

```css
*,
*::before,
*::after {
  box-sizing: border-box;
}
```

### Block and inline

- **Block** elements (`<p>`, `<h1>`, `<div>`, `<section>`) start on a new line and take the full available width.
- **Inline** elements (`<a>`, `<strong>`, `<span>`) sit inside a line of text; `width`, `height` and top and bottom margins don't apply to them.

The `display` property changes this, for example `display: block` on a link, or `display: inline-block` to keep an element in the line but allow width and padding. (Flexbox and Grid, in the next lesson, are also values of `display`.)

## Units

| Unit | Relative to | Use for |
| --- | --- | --- |
| `px` | A fixed small size | Borders, small details |
| `rem` | The root (`html`) font size, usually 16px | Font sizes and spacing; respects the user's browser font setting |
| `em` | The current element's font size | Spacing that should grow with the text |
| `%` | The parent's size | Widths |
| `vw` / `vh` | 1% of the viewport's width / height | Full-screen sections |

`1.5rem` is usually 24px. Using `rem` for font sizes means users who set a larger default font in their browser get bigger text, which matters for accessibility.

## Typography

```css
body {
  font-family: "Inter", system-ui, -apple-system, "Segoe UI", sans-serif;
  font-size: 1rem;
  line-height: 1.6;
  color: #1f2328;
  background: #ffffff;
}

h1 {
  font-size: 2.25rem;
  line-height: 1.2;
  font-weight: 700;
}

main {
  max-width: 70ch;
  margin: 0 auto;
  padding: 0 1rem;
}
```

| Property | What it controls | Good starting point |
| --- | --- | --- |
| `font-family` | The typeface, with fallbacks; the browser uses the first one available | Your font, then `system-ui, sans-serif` |
| `font-size` | Text size | Body text at least `1rem` (16px) |
| `line-height` | Space between lines, as a multiple of the font size | About 1.5–1.7 for body text, about 1.2 for big headings |
| `font-weight` | Thickness | 400 normal, 700 bold |
| `max-width` with `ch` | Line length (`ch` is the width of the "0" character) | About 60–75 characters per line |
| `text-align` | Alignment | Left for most text in left-to-right languages |

Very long lines are tiring to read, which is why `max-width: 70ch` on the main content helps so much.

### Contrast

Text must stand out from its background. The Web Content Accessibility Guidelines (WCAG) ask for a contrast ratio of at least **4.5:1** for normal text. Light grey text on white often fails. Chrome's DevTools shows the ratio when you click a colour in the Styles panel.

### Web fonts

You can load fonts from a service such as Google Fonts with a `<link>` it gives you, then use the font name in `font-family`. Each font file adds download time: use one or two families at most.

## Example: a readable article

```css
*,
*::before,
*::after {
  box-sizing: border-box;
}

body {
  margin: 0;
  font-family: system-ui, sans-serif;
  line-height: 1.6;
  color: #1f2328;
}

article {
  max-width: 68ch;
  margin: 2rem auto;
  padding: 0 1rem;
}

article h1 {
  font-size: 2rem;
  line-height: 1.2;
  margin-bottom: 0.5em;
}

article p {
  margin: 0 0 1em;
}

.note {
  padding: 1rem 1.25rem;
  border-left: 4px solid #2f6feb;
  background: #eef4ff;
}
```

## Try it

Style your "about me" page: add the `box-sizing` reset, centre the main content with a `max-width` around 70ch, set a comfortable `line-height`, make section headings stand out, and turn your contact section into a card with padding, a border, rounded corners (`border-radius`) and a margin. Inspect the card in DevTools and find its box model diagram.

## Summary

- Every element is a box: content, padding, border, margin.
- `box-sizing: border-box` makes `width` include padding and border.
- Block elements stack and fill the width; inline elements sit in text.
- Use `rem` for font sizes and spacing, `%` and `max-width` for widths.
- Readable text: at least 1rem, line height around 1.6, lines of 60–75 characters, contrast of at least 4.5:1.

## Key terms

- **Box model:** The content, padding, border and margin that make up every element's box.
- **Padding:** Space between the content and the border.
- **Margin:** Space outside the border, separating elements.
- **rem:** A unit relative to the root font size.
- **Line height:** The vertical space taken by each line of text.
- **Contrast ratio:** How much text stands out from its background; at least 4.5:1 for normal text.
