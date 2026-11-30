---
title: Flexbox and Grid
module: 3
position: 3
minutes: 45
objectives:
  - Arrange items in a row or column with Flexbox and align them
  - Build two-dimensional layouts with CSS Grid
  - Choose between Flexbox and Grid for a layout
  - "Build common patterns: a navigation bar, a card grid and a page layout"
skills: [css-layout-responsive]
sources:
  - title: "MDN: Flexbox"
    url: https://developer.mozilla.org/en-US/docs/Learn_web_development/Core/CSS_layout/Flexbox
  - title: "MDN: CSS grid layout"
    url: https://developer.mozilla.org/en-US/docs/Learn_web_development/Core/CSS_layout/Grids
  - title: "MDN: gap property"
    url: https://developer.mozilla.org/en-US/docs/Web/CSS/gap
---

## Why this matters

Placing things side by side, centring them, and building grids of cards used to need tricks that broke easily. Modern CSS has two layout systems designed for exactly this: **Flexbox**, for arranging items in one line (a row or a column), and **Grid**, for rows and columns at the same time. Together they handle nearly every layout you'll build.

## Flexbox: one direction

Put `display: flex` on a **container**, and its direct children become **flex items** laid out in a row:

```html
<!doctype html>
<html lang="en">
  <head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>Flexbox navigation</title>
    <style>
      .site-header {
        display: flex;
        justify-content: space-between;
        align-items: center;
        padding: 1rem;
        background: #1f2328;
      }

      .site-header a {
        color: white;
        text-decoration: none;
      }

      .menu {
        display: flex;
        gap: 1.5rem;
        list-style: none;
        margin: 0;
        padding: 0;
      }
    </style>
  </head>
  <body>
    <header class="site-header">
      <a href="/">mati-tech</a>
      <nav>
        <ul class="menu">
          <li><a href="/courses.html">Courses</a></li>
          <li><a href="/about.html">About</a></li>
          <li><a href="/contact.html">Contact</a></li>
        </ul>
      </nav>
    </header>
  </body>
</html>
```

The logo sits on the left, the menu on the right, everything vertically centred. (Here the CSS is in a `<style>` element in the head so the example fits in one file; in your projects keep it in `style.css`.)

### Main axis and cross axis

Flexbox works along two directions:

- The **main axis** follows `flex-direction`: `row` (the default, left to right) or `column` (top to bottom).
- The **cross axis** is perpendicular to it.

| Property (on the container) | Does | Common values |
| --- | --- | --- |
| `flex-direction` | Sets the main axis | `row`, `column` |
| `justify-content` | Aligns items **along the main axis** | `flex-start`, `center`, `space-between`, `space-around` |
| `align-items` | Aligns items **along the cross axis** | `stretch` (default), `center`, `flex-start`, `flex-end` |
| `gap` | Space between items | `1rem` |
| `flex-wrap` | Lets items move to a new line when there's no room | `wrap` |

### Growing and shrinking items

On an item, `flex: 1` means "take a share of the free space":

```css
.search-bar {
  display: flex;
  gap: 0.5rem;
}

.search-bar input {
  flex: 1;
}
```

The input stretches to fill the row; the button next to it keeps its natural width.

### Centring anything

The classic hard problem in CSS is now three lines:

```css
.hero {
  display: flex;
  justify-content: center;
  align-items: center;
  min-height: 60vh;
}
```

## Grid: rows and columns

`display: grid` with `grid-template-columns` defines columns; items fill the cells in order:

```css
.cards {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 1.5rem;
}
```

- `1fr` is one **fraction** of the free space: `1fr 1fr 1fr` (the same as `repeat(3, 1fr)`) makes three equal columns; `2fr 1fr` makes the first twice as wide.
- `gap` sets the space between rows and columns.

### A card grid that adapts by itself

```css
.cards {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(240px, 1fr));
  gap: 1.5rem;
}
```

This creates **as many columns as fit**, each at least 240px wide: four on a wide screen, two on a tablet, one on a phone, with no media queries. It's one of the most useful lines in CSS.

### Placing items and named areas

Items can span several columns with `grid-column`, or you can name areas and draw the layout:

```css
.page {
  display: grid;
  grid-template-columns: 220px 1fr;
  grid-template-areas:
    "header header"
    "sidebar main"
    "footer footer";
  gap: 1rem;
  min-height: 100vh;
}

.page > header { grid-area: header; }
.page > aside { grid-area: sidebar; }
.page > main { grid-area: main; }
.page > footer { grid-area: footer; }

.wide {
  grid-column: 1 / 3;
}
```

`grid-column: 1 / 3` means "from grid line 1 to grid line 3", spanning two columns.

## Flexbox or Grid?

| Use Flexbox when… | Use Grid when… |
| --- | --- |
| items go in **one line**: a menu, a toolbar, buttons, a form row | you need **rows and columns**: a card grid, a gallery, a page layout |
| the content decides the sizes | the layout decides the sizes |

They work well together: a Grid page layout whose header uses Flexbox inside.

## Example: a course card grid

```html
<!doctype html>
<html lang="en">
  <head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>Courses</title>
    <style>
      *, *::before, *::after { box-sizing: border-box; }
      body { margin: 0; font-family: system-ui, sans-serif; line-height: 1.5; }
      main { max-width: 1100px; margin: 0 auto; padding: 2rem 1rem; }

      .cards {
        display: grid;
        grid-template-columns: repeat(auto-fit, minmax(240px, 1fr));
        gap: 1.5rem;
        list-style: none;
        padding: 0;
      }

      .card {
        display: flex;
        flex-direction: column;
        padding: 1.25rem;
        border: 1px solid #d0d7de;
        border-radius: 12px;
      }

      .card h2 { margin: 0 0 0.5rem; font-size: 1.25rem; }
      .card p { flex: 1; margin: 0 0 1rem; }
      .card a { align-self: flex-start; font-weight: 600; }
    </style>
  </head>
  <body>
    <main>
      <h1>Courses</h1>
      <ul class="cards">
        <li class="card">
          <h2>Computer Fundamentals</h2>
          <p>How computers, the internet and operating systems work.</p>
          <a href="#">View course</a>
        </li>
        <li class="card">
          <h2>Programming with Python</h2>
          <p>Write, test and publish your first real programs.</p>
          <a href="#">View course</a>
        </li>
        <li class="card">
          <h2>Web Foundations</h2>
          <p>Build accessible, responsive websites with HTML, CSS and JavaScript.</p>
          <a href="#">View course</a>
        </li>
      </ul>
    </main>
  </body>
</html>
```

Grid places the cards; inside each card, a column Flexbox with `flex: 1` on the paragraph pushes every link to the bottom, so the links line up even when the descriptions have different lengths.

> [!TIP]
> In Chrome's DevTools, elements with `display: flex` or `grid` show a small **flex** or **grid** badge in the Elements panel. Click it to draw the lines and gaps over the page.

## Try it

1. Build a header with your name on the left and three links on the right using Flexbox.
2. Build a grid of six coloured boxes that shows three columns on a wide screen and one column on a phone, using `repeat(auto-fit, minmax(…, 1fr))`. Resize the browser window to watch it change.
3. Centre a single box in the middle of the screen.

## Summary

- `display: flex` lays children out in a row (or a column with `flex-direction: column`).
- `justify-content` aligns along the main axis, `align-items` along the cross axis, `gap` adds space.
- `display: grid` with `grid-template-columns` builds rows and columns; `fr` shares free space.
- `repeat(auto-fit, minmax(240px, 1fr))` makes a grid that adapts to any screen width.
- Flexbox for one line of items, Grid for two-dimensional layouts; combine them freely.

## Key terms

- **Flexbox:** A layout system for arranging items in one direction.
- **Flex container / flex item:** The element with `display: flex` and its direct children.
- **Main axis:** The direction flex items are laid out in.
- **Grid:** A layout system for rows and columns.
- **fr unit:** A fraction of the free space in a grid.
- **gap:** The space between flex or grid items.
