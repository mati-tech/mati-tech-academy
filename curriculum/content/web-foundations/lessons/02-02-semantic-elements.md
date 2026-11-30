---
title: Semantic elements
module: 2
position: 2
minutes: 25
objectives:
  - Structure a page with header, nav, main, article, section, aside and footer
  - Choose the right element for the content instead of a generic div
  - Explain how semantic HTML helps accessibility and search engines
skills: [html-semantic-accessible]
sources:
  - title: "MDN: Structuring documents"
    url: https://developer.mozilla.org/en-US/docs/Learn_web_development/Core/Structuring_content/Structuring_documents
  - title: "MDN: HTML, a good basis for accessibility"
    url: https://developer.mozilla.org/en-US/docs/Learn_web_development/Core/Accessibility/HTML
---

## Why this matters

You could build a whole page out of meaningless boxes (`<div>`) and make it look fine with CSS. But a screen reader, a search engine or a teammate reading your code couldn't tell the navigation from the main content or the footer. **Semantic** elements say what each part of the page **is**. They cost nothing extra to write and make your pages more accessible, easier to style and easier to maintain.

## The page's main regions

Most websites share the same layout: a header with the logo and menu, the main content, maybe a sidebar, and a footer. HTML has an element for each:

| Element | Use it for |
| --- | --- |
| `<header>` | Introductory content: the site logo and title, or the top of an article |
| `<nav>` | The main navigation links |
| `<main>` | The content unique to this page. **One per page** |
| `<article>` | A self-contained piece that makes sense on its own: a blog post, a news story, a product card |
| `<section>` | A themed group of content within the page, usually starting with a heading |
| `<aside>` | Content related indirectly to the main content: a sidebar, related links, an author bio |
| `<footer>` | End content: copyright, contact details, small print |

```html
<!doctype html>
<html lang="en">
  <head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>Travel notes</title>
  </head>
  <body>
    <header>
      <p><a href="/">Travel notes</a></p>
      <nav>
        <ul>
          <li><a href="/">Home</a></li>
          <li><a href="/trips.html">Trips</a></li>
          <li><a href="/about.html">About</a></li>
        </ul>
      </nav>
    </header>

    <main>
      <article>
        <h1>Three days in Kazan</h1>
        <p>Published <time datetime="2026-11-20">20 November 2026</time></p>
        <section>
          <h2>Day 1: the Kremlin</h2>
          <p>We started early to avoid the crowds…</p>
        </section>
        <section>
          <h2>Day 2: food</h2>
          <p>Chak-chak, echpochmak and tea…</p>
        </section>
      </article>

      <aside>
        <h2>Related trips</h2>
        <ul>
          <li><a href="/trips/sochi.html">A week in Sochi</a></li>
        </ul>
      </aside>
    </main>

    <footer>
      <p>&copy; 2026 Travel notes. <a href="mailto:hello@example.com">Contact</a></p>
    </footer>
  </body>
</html>
```

`<time datetime="…">` marks a date in a format computers can read. `&copy;` is an **entity** that shows ©. You'll need `&lt;` and `&gt;` to show the characters `<` and `>` as text, and `&amp;` for `&`.

## div and span: the generic boxes

`<div>` (a block) and `<span>` (inline, inside text) have **no meaning**. Use them only when no semantic element fits, usually to group things for styling:

```html
<div class="card-grid">
  <article class="card">…</article>
  <article class="card">…</article>
</div>

<p>Price: <span class="price">1 990 ₽</span></p>
```

## Choose by meaning, not by look

| Content | Use | Not |
| --- | --- | --- |
| Something the user clicks to **do** an action | `<button>` | a `<div>` with a click handler |
| Something that **goes** to another page | `<a href="…">` | a `<button>` that changes the address |
| The page's main title | `<h1>` | `<p class="big-bold">` |
| A list of things | `<ul>` / `<ol>` | lines separated by `<br>` |
| A picture with a caption | `<figure>` and `<figcaption>` | an `<img>` followed by a `<p>` |

```html
<figure>
  <img src="kazan-kremlin.jpg" alt="The white walls and towers of the Kazan Kremlin at sunset" width="800" height="533">
  <figcaption>The Kazan Kremlin, seen from the river.</figcaption>
</figure>
```

## Why it matters: who reads your HTML

- **Screen readers.** Blind and low-vision users hear the page read aloud. Screen readers let them jump straight to the `<main>` content, the `<nav>`, or from heading to heading. That only works if you used those elements.
- **Keyboard users.** `<button>` and `<a>` can be reached with **Tab** and activated with **Enter** automatically; a clickable `<div>` can't, without extra work.
- **Search engines** use headings and structure to understand what a page is about.
- **Developers**, including you in six months: `<nav>` says more than `<div class="n1">`.

> [!TIP]
> A quick accessibility check: put your mouse away and use only **Tab**, **Shift + Tab** and **Enter** to move through your page. Can you reach and use every link and button? Can you see where you are?

## Try it

Take the "about me" page from the last homework and wrap its parts in semantic elements: a `<header>` with your name and a `<nav>` to the page's sections, a `<main>` with a `<section>` per topic, and a `<footer>` with your contact link. Check it with the validator again.

## Summary

- Use `<header>`, `<nav>`, `<main>`, `<article>`, `<section>`, `<aside>` and `<footer>` for the page's regions.
- `<main>` appears once per page.
- `<div>` and `<span>` have no meaning; use them only for grouping and styling.
- Use `<button>` for actions and `<a>` for navigation, `<figure>` with `<figcaption>` for captioned images.
- Semantic HTML helps screen readers, keyboard users, search engines and developers.

## Key terms

- **Semantic HTML:** Using elements that describe the meaning of the content.
- **Landmark:** A region like header, nav, main or footer that assistive technologies can jump to.
- **div:** A generic block container with no meaning.
- **span:** A generic inline container with no meaning.
- **Entity:** A code like `&copy;` or `&lt;` that displays a special character.
- **Screen reader:** Software that reads a page aloud for people who can't see the screen.
