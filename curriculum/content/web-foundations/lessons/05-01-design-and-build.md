---
title: Design and build
module: 5
position: 1
minutes: 120
objectives:
  - "Plan a small website: its content, sections and layout"
  - Build a responsive, accessible portfolio page with HTML, CSS and JavaScript
  - Check the page for accessibility, responsiveness and errors before publishing
skills: [html-semantic-accessible, css-layout-responsive, javascript-dom]
sources:
  - title: "MDN: Learn web development"
    url: https://developer.mozilla.org/en-US/docs/Learn_web_development
  - title: "MDN: Using CSS custom properties (variables)"
    url: https://developer.mozilla.org/en-US/docs/Web/CSS/Guides/Cascading_variables/Using_custom_properties
  - title: "MDN: clamp()"
    url: https://developer.mozilla.org/en-US/docs/Web/CSS/clamp
  - title: "Chrome for Developers: Lighthouse"
    url: https://developer.chrome.com/docs/lighthouse/overview
---

## Why this matters

A **portfolio site** is your web developer CV: it shows employers and clients what you can build, and it's a project in itself. In this module you'll plan it, build it with everything from this course, and publish it online. This lesson walks through a complete, working example you can use as a starting point and make your own.

## Step 1: plan before you code

Answer these on paper or in a text file:

1. **Who is it for, and what should they do?** For example: "Employers looking for a junior developer. They should see my projects and contact me."
2. **Which sections?** A typical portfolio: a header with navigation, a short introduction ("hero"), projects, about me, contact, footer.
3. **What content?** Write the real texts now: your introduction, two or three project descriptions, the skills you list. Design is easier with real content than with placeholder text.
4. **A rough sketch** of the layout on a phone and on a desktop: boxes and arrows are enough.

## Step 2: the HTML

Start with semantic HTML and no styling, and check that the page makes sense like that. Here is the complete example's `index.html`:

```html
<!doctype html>
<html lang="en">
  <head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>Anna Petrova, junior web developer</title>
    <meta name="description" content="Portfolio of Anna Petrova, a junior web developer in Moscow.">
    <link rel="stylesheet" href="style.css">
    <script src="script.js" defer></script>
  </head>
  <body>
    <a class="skip-link" href="#main">Skip to content</a>
    <header class="site-header">
      <a class="logo" href="#">Anna Petrova</a>
      <nav aria-label="Main">
        <ul class="menu">
          <li><a href="#projects">Projects</a></li>
          <li><a href="#about">About</a></li>
          <li><a href="#contact">Contact</a></li>
        </ul>
      </nav>
    </header>

    <main id="main">
      <section class="hero">
        <h1>I build accessible, responsive websites.</h1>
        <p>Junior web developer in Moscow, learning at mati-tech Academy.</p>
        <a class="button" href="#projects">See my work</a>
      </section>

      <section id="projects" aria-labelledby="projects-title">
        <h2 id="projects-title">Projects</h2>
        <ul class="cards" id="project-list"></ul>
      </section>

      <section id="about" aria-labelledby="about-title">
        <h2 id="about-title">About me</h2>
        <p>I started programming in 2026. I enjoy turning designs into clean, fast pages that work for everyone.</p>
        <ul class="skills">
          <li>Semantic HTML</li>
          <li>Responsive CSS</li>
          <li>JavaScript and the DOM</li>
          <li>Git and GitHub</li>
        </ul>
      </section>

      <section id="contact" aria-labelledby="contact-title">
        <h2 id="contact-title">Contact</h2>
        <form id="contact-form" novalidate>
          <p>
            <label for="name">Your name</label>
            <input id="name" name="name" autocomplete="name" required>
          </p>
          <p>
            <label for="email">Email</label>
            <input id="email" name="email" type="email" autocomplete="email" required>
          </p>
          <p>
            <label for="message">Message</label>
            <textarea id="message" name="message" rows="4" required maxlength="1000"></textarea>
          </p>
          <button class="button" type="submit">Send message</button>
          <p id="form-status" role="status"></p>
        </form>
      </section>
    </main>

    <footer class="site-footer">
      <p>&copy; 2026 Anna Petrova · <a href="https://github.com/your-name">GitHub</a></p>
    </footer>
  </body>
</html>
```

Points to notice:

- **Skip link:** the first link, "Skip to content", is hidden until a keyboard user presses Tab; it lets them jump past the navigation.
- **Landmarks:** `header`, `nav`, `main`, `section`s with headings, and `footer` (the semantic elements lesson).
- **`aria-labelledby`** names each section by its heading for screen readers.
- **The form** has labels, types, `required` and `autocomplete`; `novalidate` turns off the browser's own pop-ups so the JavaScript can show its own message instead.
- **The project list is empty**: JavaScript fills it.
- `<meta name="description">` is the text search engines may show under your page's title.

## Step 3: the CSS

`style.css`:

```css
*,
*::before,
*::after {
  box-sizing: border-box;
}

:root {
  --text: #1f2328;
  --muted: #59636e;
  --accent: #0a6c74;
  --surface: #f6f8fa;
  --border: #d0d7de;
}

body {
  margin: 0;
  font-family: system-ui, -apple-system, "Segoe UI", sans-serif;
  line-height: 1.6;
  color: var(--text);
}

img {
  max-width: 100%;
  height: auto;
}

a {
  color: var(--accent);
}

a:focus-visible,
button:focus-visible,
input:focus-visible,
textarea:focus-visible {
  outline: 3px solid var(--accent);
  outline-offset: 2px;
}

.skip-link {
  position: absolute;
  left: -999px;
}

.skip-link:focus {
  left: 1rem;
  top: 1rem;
  background: white;
  padding: 0.5rem 1rem;
}

.site-header {
  display: flex;
  flex-wrap: wrap;
  justify-content: space-between;
  align-items: center;
  gap: 0.5rem 1.5rem;
  padding: 1rem;
  border-bottom: 1px solid var(--border);
}

.logo {
  font-weight: 700;
  text-decoration: none;
  color: var(--text);
}

.menu {
  display: flex;
  gap: 1.25rem;
  list-style: none;
  margin: 0;
  padding: 0;
}

main {
  max-width: 64rem;
  margin: 0 auto;
  padding: 0 1rem 3rem;
}

section {
  padding-top: 3rem;
}

.hero h1 {
  font-size: clamp(2rem, 6vw, 3.25rem);
  line-height: 1.15;
  max-width: 20ch;
  margin-bottom: 0.5rem;
}

.hero p {
  color: var(--muted);
  font-size: 1.125rem;
}

.button {
  display: inline-block;
  padding: 0.75rem 1.25rem;
  border: 0;
  border-radius: 8px;
  background: var(--accent);
  color: white;
  font: inherit;
  font-weight: 600;
  text-decoration: none;
  cursor: pointer;
}

.cards,
.skills {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(15rem, 1fr));
  gap: 1.25rem;
  list-style: none;
  padding: 0;
}

.card {
  display: flex;
  flex-direction: column;
  padding: 1.25rem;
  border: 1px solid var(--border);
  border-radius: 12px;
  background: var(--surface);
}

.card h3 {
  margin: 0 0 0.25rem;
}

.card p {
  flex: 1;
  margin: 0 0 1rem;
}

.tags {
  color: var(--muted);
  font-size: 0.9rem;
}

.skills li {
  padding: 0.75rem 1rem;
  border: 1px solid var(--border);
  border-radius: 8px;
}

form {
  max-width: 32rem;
}

label {
  display: block;
  font-weight: 600;
  margin-bottom: 0.25rem;
}

input,
textarea {
  width: 100%;
  padding: 0.625rem 0.75rem;
  border: 1px solid var(--border);
  border-radius: 8px;
  font: inherit;
}

.error {
  color: #b42318;
}

.site-footer {
  padding: 2rem 1rem;
  text-align: center;
  color: var(--muted);
  border-top: 1px solid var(--border);
}
```

Two new tools appear here:

- **Custom properties** (CSS variables): `--accent: #0a6c74;` defines a value once on `:root`, and `var(--accent)` uses it. Change the colour scheme by editing one line.
- **`clamp(2rem, 6vw, 3.25rem)`** makes the heading grow with the screen width (`6vw`) but never smaller than `2rem` or larger than `3.25rem`.

Everything else comes from module 3: the box-sizing reset, a Flexbox header that wraps on small screens, an auto-fit Grid for cards and skills, readable line height and line length, and visible focus styles.

## Step 4: the JavaScript

`script.js` builds the project cards from an array (so adding a project means adding one object) and handles the contact form:

```javascript
const projects = [
  {
    title: "Shopping list",
    description: "Add, cross out and clear items. Built with the DOM and events.",
    tags: "HTML · CSS · JavaScript",
    url: "https://github.com/your-name/shopping-list",
  },
  {
    title: "Team directory",
    description: "Loads people from a public API with fetch, with search and error handling.",
    tags: "JavaScript · fetch · API",
    url: "https://github.com/your-name/team-directory",
  },
  {
    title: "Registration form",
    description: "An accessible event sign-up form with labels and validation.",
    tags: "HTML forms · accessibility",
    url: "https://github.com/your-name/registration-form",
  },
];

const list = document.querySelector("#project-list");

for (const project of projects) {
  const item = document.createElement("li");
  item.className = "card";

  const title = document.createElement("h3");
  title.textContent = project.title;

  const tags = document.createElement("span");
  tags.className = "tags";
  tags.textContent = project.tags;

  const text = document.createElement("p");
  text.textContent = project.description;

  const link = document.createElement("a");
  link.href = project.url;
  link.textContent = `View ${project.title} on GitHub`;

  item.append(title, tags, text, link);
  list.append(item);
}

const form = document.querySelector("#contact-form");
const status = document.querySelector("#form-status");

form.addEventListener("submit", (event) => {
  event.preventDefault();
  if (!form.checkValidity()) {
    status.textContent = "Please fill in your name, a valid email and a message.";
    status.className = "error";
    form.querySelector(":invalid").focus();
    return;
  }
  const name = form.elements.name.value.trim();
  status.textContent = `Thank you, ${name}! This demo form doesn't send email yet.`;
  status.className = "";
  form.reset();
});
```

- The cards are created with `createElement` and `textContent` (the DOM lesson).
- `form.checkValidity()` asks the browser whether every field passes its HTML validation rules; `:invalid` finds the first field that doesn't, so focus moves straight to it.
- The status message has `role="status"`, so screen readers announce it.

> [!NOTE]
> This form doesn't send anything: a static website has no server to receive the message. To receive messages, you can use a form service that gives you an address to put in `action`, or simply replace the form with a `mailto:` link. Never put passwords or API keys in front-end JavaScript: anyone can read it.

## Step 5: make it yours

Don't publish the example as it is. Change at least:

- the texts, title, description and footer;
- the colour scheme (edit the custom properties) and, if you like, the font;
- the projects: use your own work from this course and others, with real links;
- one section of your own choice: a timeline of your learning, a list of certificates, a photo with good alt text, or a dark-mode switch.

## Step 6: check before you publish

| Check | How |
| --- | --- |
| **Valid HTML** | Paste the page into validator.w3.org; fix every error |
| **No JavaScript errors** | Open the Console; it should be empty |
| **Responsive** | Device toolbar at 360px, 768px and 1280px; no horizontal scrolling |
| **Keyboard** | Tab through the whole page: skip link, menu, buttons, form; focus always visible |
| **Images** | Every image has meaningful alt text; files are a sensible size (a photo for the web rarely needs to be more than a few hundred kilobytes) |
| **Lighthouse** | In Chrome DevTools, open the **Lighthouse** panel and run a report; it scores performance, accessibility, best practices and SEO, and lists what to fix |

## Try it

Build your own portfolio page following steps 1–6. Keep the three files in one folder, called for example `portfolio`, with an `images` folder if you use pictures. You'll publish it in the next lesson.

## Summary

- Plan the audience, sections and real content before coding.
- Build in layers: semantic HTML first, then CSS, then JavaScript.
- Use landmarks, a skip link, labels, alt text and visible focus styles.
- Custom properties keep colours in one place; `clamp()` makes text scale with the screen.
- Check validity, the Console, responsiveness, keyboard use and a Lighthouse report before publishing.

## Key terms

- **Portfolio:** A website that shows your work and how to contact you.
- **Hero:** The large introduction at the top of a page.
- **Skip link:** A link that lets keyboard users jump straight to the main content.
- **Custom property:** A CSS variable, defined as `--name: value` and used with `var(--name)`.
- **Lighthouse:** A tool in Chrome DevTools that audits a page's performance, accessibility and more.
