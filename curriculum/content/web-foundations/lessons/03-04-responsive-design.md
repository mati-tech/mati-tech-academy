---
title: Responsive design
module: 3
position: 4
minutes: 30
objectives:
  - Explain why pages need the viewport meta tag
  - Write mobile-first CSS and add media queries for wider screens
  - Make images and layouts flexible
  - Test a page at different screen sizes
skills: [css-layout-responsive]
sources:
  - title: "MDN: Responsive web design"
    url: https://developer.mozilla.org/en-US/docs/Learn_web_development/Core/CSS_layout/Responsive_Design
  - title: "MDN: Media query fundamentals"
    url: https://developer.mozilla.org/en-US/docs/Learn_web_development/Core/CSS_layout/Media_queries
---

## Why this matters

Many of your visitors will use a phone, others a laptop or a large monitor. A **responsive** page adapts to the screen it's on: one column on a phone, more on a desktop, text that's always readable and nothing that needs sideways scrolling. Search engines also favour pages that work well on mobile. It's not an extra feature anymore; it's the default expectation.

## Step 1: the viewport meta tag

Without this line in the `<head>`, phones pretend to be a desktop-width screen (around 980px wide) and shrink the whole page, so text is tiny:

```html
<meta name="viewport" content="width=device-width, initial-scale=1">
```

Put it in every page. (It's already in the skeleton you've been using.)

## Step 2: flexible by default

Most responsiveness comes from not fixing sizes:

- Use `max-width` instead of `width` for containers: `max-width: 1100px` lets the box shrink on small screens.
- Use the layouts from the last lesson: Flexbox with `flex-wrap: wrap`, and `repeat(auto-fit, minmax(…, 1fr))` grids adapt on their own.
- Make media fit their container:

```css
img,
video {
  max-width: 100%;
  height: auto;
}
```

An image is now never wider than its container, and keeps its proportions.

## Step 3: media queries

A **media query** applies CSS only when a condition is true, usually a minimum screen width:

```css
.layout {
  display: grid;
  gap: 1.5rem;
}

@media (min-width: 48rem) {
  .layout {
    grid-template-columns: 2fr 1fr;
  }
}
```

On screens narrower than 48rem (768px with the default font size) the layout is one column; from 48rem upwards, two columns. The width where the layout changes is called a **breakpoint**.

### Mobile first

Write the CSS for **small screens first**, with no media query, then add `min-width` queries that enhance the layout as space grows:

```css
/* Phones: the base styles */
.nav {
  display: flex;
  flex-direction: column;
  gap: 0.5rem;
}

h1 {
  font-size: 1.75rem;
}

/* Tablets and wider */
@media (min-width: 40rem) {
  .nav {
    flex-direction: row;
    gap: 1.5rem;
  }
}

/* Desktops */
@media (min-width: 64rem) {
  h1 {
    font-size: 2.5rem;
  }
}
```

Mobile-first CSS is usually simpler: the small-screen version is the plain one, and wider screens add columns.

> [!TIP]
> Choose breakpoints where **your content** starts to look wrong, not by device model. Make the browser window narrower and wider and add a breakpoint where the layout breaks.

## Step 4: test it

- Use the **device toolbar** in DevTools (**Ctrl + Shift + M**, or **Cmd + Shift + M** on a Mac) to check common phone sizes, down to about 360px wide.
- Drag the window edge slowly from narrow to wide and watch for problems.
- Look for a **horizontal scrollbar**: on a phone it means something is too wide. Common culprits are fixed `width` values, long words or URLs, wide images and tables.
- Check on a real phone when you can.

Buttons and links on touch screens need room: make tap targets at least about 44×44 pixels, with space between them.

## Example: a responsive profile page

```html
<!doctype html>
<html lang="en">
  <head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>Anna Petrova</title>
    <style>
      *, *::before, *::after { box-sizing: border-box; }
      body { margin: 0; font-family: system-ui, sans-serif; line-height: 1.6; color: #1f2328; }
      img { max-width: 100%; height: auto; }

      .wrap { max-width: 64rem; margin: 0 auto; padding: 1.5rem 1rem; }

      .profile {
        display: grid;
        gap: 1.5rem;
        align-items: center;
      }

      .profile img { border-radius: 50%; width: 160px; }

      .skills {
        display: grid;
        grid-template-columns: repeat(auto-fit, minmax(10rem, 1fr));
        gap: 1rem;
        list-style: none;
        padding: 0;
      }

      .skills li { padding: 1rem; border: 1px solid #d0d7de; border-radius: 8px; }

      @media (min-width: 40rem) {
        .profile { grid-template-columns: 160px 1fr; }
      }
    </style>
  </head>
  <body>
    <main class="wrap">
      <section class="profile">
        <img src="anna.jpg" alt="Portrait of Anna Petrova" width="160" height="160">
        <div>
          <h1>Anna Petrova</h1>
          <p>Junior web developer in Moscow. I build accessible, fast websites.</p>
        </div>
      </section>
      <h2>Skills</h2>
      <ul class="skills">
        <li>Semantic HTML</li>
        <li>Responsive CSS</li>
        <li>JavaScript</li>
        <li>Git and GitHub</li>
      </ul>
    </main>
  </body>
</html>
```

On a phone, the photo sits above the text and the skills stack in one or two columns. From 40rem, the photo moves beside the text, and the skills grid fills the width.

## Try it

Make your "about me" page responsive: check the viewport tag, add `max-width: 100%` for images, build a mobile-first layout, and add one media query that changes the layout on wider screens. Test it in the device toolbar at 360px, 768px and 1280px and fix any horizontal scrolling.

## Summary

- Always include `<meta name="viewport" content="width=device-width, initial-scale=1">`.
- Prefer flexible sizes: `max-width`, `%`, `fr`, and self-adapting grids.
- `img { max-width: 100%; height: auto; }` keeps images inside their containers.
- Write mobile-first CSS, then add `@media (min-width: …)` rules for wider screens.
- Test with the device toolbar and by resizing; there should be no horizontal scrolling.

## Key terms

- **Responsive design:** Building pages that adapt to any screen size.
- **Viewport:** The visible area of the page in the browser window.
- **Media query:** CSS that applies only when a condition, such as a minimum width, is true.
- **Breakpoint:** The width at which a layout changes.
- **Mobile first:** Writing styles for small screens first and adding rules for larger ones.
