---
title: Browser developer tools
module: 1
position: 3
minutes: 25
objectives:
  - Open the developer tools in any modern browser
  - Inspect and temporarily edit a page's HTML and CSS
  - Run JavaScript and read errors in the Console
  - Read the requests, status codes and sizes in the Network panel
skills: [web-how-it-works]
sources:
  - title: "MDN: What are browser developer tools?"
    url: https://developer.mozilla.org/en-US/docs/Learn_web_development/Howto/Tools_and_setup/What_are_browser_developer_tools
  - title: "Chrome for Developers: Chrome DevTools"
    url: https://developer.chrome.com/docs/devtools
---

## Why this matters

Every browser has a built-in toolkit for web developers. With it you can see the HTML and CSS behind any page, try changes live, find JavaScript errors and watch every request the page makes. Professional web developers keep it open all day. It's also the fastest way to learn: whenever you see something you like on a website, you can inspect how it was made.

## Opening the tools

| Browser | Shortcut |
| --- | --- |
| Chrome, Edge, Firefox (Windows, Linux) | **F12** or **Ctrl + Shift + I** |
| Chrome, Edge, Firefox (Mac) | **Cmd + Option + I** |
| Safari (Mac) | First turn on **Settings → Advanced → Show features for web developers**, then **Cmd + Option + I** |

Even quicker: **right-click any part of a page → Inspect**. The tools open with that element selected.

The tools have several panels (tabs). The names differ slightly between browsers; this lesson uses Chrome's names, with Firefox's in brackets where they differ.

## Elements (Inspector): HTML and CSS

The **Elements** panel shows the page's HTML as a tree you can expand. Click an element and the right-hand side shows the CSS rules that apply to it.

You can:

- **Double-click text** in the HTML to change it.
- **Click a CSS value** (like a colour or size) to change it, or untick a rule's checkbox to switch it off.
- See the **box model** diagram (in the Computed or Layout tab): the element's size, padding, border and margin.

Changes appear immediately but are **not saved**: reload the page and they're gone. That makes it a safe playground.

> [!TIP]
> Click the **device toolbar** icon (a phone and tablet, or **Ctrl + Shift + M**) to see how the page looks on a phone-sized screen. You'll use this a lot in the responsive design lesson.

## Console: JavaScript and errors

The **Console** shows messages and errors from the page's JavaScript, and lets you type JavaScript and run it immediately against the page. Try this on any page:

```javascript
document.querySelector("h1").textContent = "Hello from the console!";
```

The page's first main heading changes. (If the page has no `<h1>`, you'll see an error instead, which is useful practice in reading errors.)

When a website's features don't work, the Console usually shows a red error message saying what failed and in which file and line, like a Python traceback.

## Network: every request

The **Network** panel lists every request the page makes. Open it, then **reload** the page (it only records while it's open).

| Column | Shows |
| --- | --- |
| **Name** | The file requested |
| **Status** | The HTTP status code: 200, 304, 404… |
| **Type** | document (HTML), stylesheet, script, image, font, fetch… |
| **Size** | How much was downloaded |
| **Time** | How long it took |

Click a request to see its **headers** (the request and the response, as in lesson 1) and the **response** content. At the bottom you see the total number of requests, the amount transferred and the load time.

A red row usually means a failed request: a `404` for a missing image, or a failed script. This is the first place to look when part of a page is missing.

## Example: finding why an image is missing

A page shows a broken-image icon.

1. Right-click the broken image → **Inspect**. The Elements panel shows `<img src="Images/photo.JPG">`.
2. Open **Network**, reload, and find `photo.JPG` in red with status **404**.
3. The real file on the server is `images/photo.jpg`. The path's capital letters don't match, and server paths are case-sensitive (lesson 2). Fix the HTML and the image appears.

## Try it

On a news or shopping website:

1. Inspect the main heading and change its text and colour in the Elements panel.
2. In the Console, run `document.title` and press Enter. What does it show?
3. In the Network panel, reload the page. How many requests were made, how much was transferred, and what's the largest file?
4. Switch on the device toolbar and pick a phone. Does the layout change?

## Summary

- Open the tools with F12 / Ctrl + Shift + I (Cmd + Option + I on a Mac), or right-click → Inspect.
- Elements: see and temporarily edit HTML and CSS, and the box model.
- Console: run JavaScript and read error messages.
- Network: every request with its status code, type, size and time; red rows are failures.
- Device toolbar: preview the page at phone and tablet sizes.

## Key terms

- **Developer tools (DevTools):** The browser's built-in tools for inspecting and debugging pages.
- **Elements panel:** Shows the page's HTML and the CSS applied to each element.
- **Console:** Shows JavaScript messages and errors and runs JavaScript you type.
- **Network panel:** Lists every request the page makes with its status, size and timing.
- **Device toolbar:** A mode that shows the page at the size of a phone or tablet.
