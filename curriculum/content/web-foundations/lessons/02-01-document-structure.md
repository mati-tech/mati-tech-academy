---
title: Document structure
module: 2
position: 1
minutes: 30
objectives:
  - Write a valid HTML page with doctype, head and body
  - Use elements, attributes, headings, paragraphs, lists, links and images
  - Open the page in a browser and check it with the HTML validator
skills: [html-semantic-accessible]
sources:
  - title: "MDN: Basic HTML syntax"
    url: https://developer.mozilla.org/en-US/docs/Learn_web_development/Core/Structuring_content/Basic_HTML_syntax
  - title: "MDN: What's in the head? Web page metadata"
    url: https://developer.mozilla.org/en-US/docs/Learn_web_development/Core/Structuring_content/Webpage_metadata
  - title: "W3C Markup Validation Service"
    url: https://validator.w3.org/
---

## Why this matters

**HTML** (HyperText Markup Language) is the skeleton of every web page: it says what each piece of content **is** (a heading, a paragraph, a list, a link, an image). CSS and JavaScript build on top of it. Clean, correct HTML makes pages that work in every browser, can be read by screen readers and search engines, and are easy to style.

## Elements and tags

HTML marks up content with **elements**. Most elements have an opening tag, content and a closing tag:

```text
<p>This is a paragraph.</p>
 ^          ^            ^
opening   content     closing tag (with /)
```

Elements can contain other elements. Close them in the reverse order you opened them:

```text
<p>This is <strong>very</strong> important.</p>
```

Some elements have no content and no closing tag, such as `<img>` for images and `<br>` for a line break. These are called **void elements**.

### Attributes

**Attributes** give extra information about an element. They go in the opening tag as `name="value"`:

```text
<a href="https://developer.mozilla.org">MDN Web Docs</a>
<img src="cat.jpg" alt="A ginger cat asleep on a sofa">
```

## The skeleton of every page

Create a folder for this course, open it in VS Code (File → Open Folder), and create a file called **`index.html`**:

```html
<!doctype html>
<html lang="en">
  <head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>My first page</title>
  </head>
  <body>
    <h1>Hello, web!</h1>
    <p>This is my first web page.</p>
  </body>
</html>
```

| Part | What it does |
| --- | --- |
| `<!doctype html>` | Tells the browser this is modern HTML. Always the first line |
| `<html lang="en">` | Wraps the whole page; `lang` gives its language (`ru` for Russian) for screen readers and translation tools |
| `<head>` | Information **about** the page, not shown in it |
| `<meta charset="utf-8">` | Text encoding, so any language and emoji display correctly |
| `<meta name="viewport" …>` | Makes the page fit phone screens (more in the responsive design lesson) |
| `<title>` | The text in the browser tab, bookmarks and search results |
| `<body>` | Everything visible on the page |

Save the file and **double-click it** in your file manager: it opens in your browser. After each change, save and reload the browser tab (**F5**, or **Cmd + R** on a Mac).

> [!TIP]
> In VS Code, type `!` in an empty `.html` file and press **Tab**: it writes this skeleton for you.

## Content elements

### Headings

`<h1>` to `<h6>` are headings, from the most to the least important. Use **one `<h1>`** for the page's main title, then `<h2>` for sections, `<h3>` for subsections, without skipping levels. Choose headings by meaning, not by size: size is CSS's job.

### Paragraphs and text

```html
<p>Python is a <strong>popular</strong> language. It's <em>easy</em> to start with.</p>
```

`<strong>` marks strong importance (shown bold); `<em>` marks emphasis (shown italic).

### Lists

```html
<ul>
  <li>HTML for structure</li>
  <li>CSS for style</li>
  <li>JavaScript for behaviour</li>
</ul>

<ol>
  <li>Write the HTML</li>
  <li>Add the CSS</li>
  <li>Test in the browser</li>
</ol>
```

`<ul>` is an unordered (bulleted) list; `<ol>` an ordered (numbered) list. Each item is an `<li>`.

### Links

```html
<a href="https://developer.mozilla.org">Read MDN</a>
<a href="about.html">About me</a>
<a href="#contact">Jump to the contact section</a>
<a href="mailto:anna@example.com">Email me</a>
```

`href` can be an absolute URL, a relative URL to another page of your site, a `#id` on the same page, or a `mailto:` address (lesson 2 of module 1 explained URLs).

### Images

```html
<img src="images/me.jpg" alt="Anna smiling, standing in front of a bookshelf" width="400" height="300">
```

- `src` is the image's URL.
- `alt` describes the image for people who can't see it (screen readers) and is shown if the image fails to load. Describe what matters in this context. For purely decorative images, use an empty `alt=""`.
- `width` and `height` let the browser reserve space before the image loads, so the page doesn't jump.

## Comments

```html
<!-- This is a comment. Browsers ignore it. -->
```

## Checking your HTML

Browsers try to show broken HTML anyway, so mistakes can hide. The free **W3C Markup Validation Service** (validator.w3.org) checks your page: choose **Validate by File Upload** or **Validate by Direct Input**, paste your code, and it lists errors like unclosed tags or missing `alt` attributes, with line numbers.

## Example: a simple profile page

```html
<!doctype html>
<html lang="en">
  <head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>Anna Petrova</title>
  </head>
  <body>
    <h1>Anna Petrova</h1>
    <p>I'm learning web development at <strong>mati-tech Academy</strong>.</p>

    <h2>What I'm learning</h2>
    <ul>
      <li>HTML</li>
      <li>CSS</li>
      <li>JavaScript</li>
    </ul>

    <h2>Contact</h2>
    <p>Email: <a href="mailto:anna@example.com">anna@example.com</a></p>
  </body>
</html>
```

## Try it

Create `index.html` with the skeleton and a page about a hobby: one `<h1>`, two `<h2>` sections, a paragraph with a `<strong>` word, one list and one link. Open it in your browser, then paste the code into the validator and fix anything it reports.

## Summary

- An element is an opening tag, content and a closing tag; void elements like `<img>` have no closing tag.
- Attributes add information: `<a href="…">`, `<img src="…" alt="…">`.
- Every page needs `<!doctype html>`, `<html lang>`, a `<head>` with charset, viewport and title, and a `<body>`.
- Use one `<h1>`, then `<h2>`, `<h3>` in order; `<p>` for paragraphs; `<ul>`/`<ol>` with `<li>` for lists.
- Every meaningful image needs a descriptive `alt`.
- Check pages with the W3C validator.

## Key terms

- **HTML:** The markup language that describes the structure and meaning of web content.
- **Element:** A piece of HTML, usually an opening tag, content and a closing tag.
- **Tag:** The markers like `<p>` and `</p>` that start and end an element.
- **Attribute:** Extra information in an opening tag, written `name="value"`.
- **alt text:** A description of an image for people who can't see it.
- **Validator:** A tool that checks HTML for errors.
