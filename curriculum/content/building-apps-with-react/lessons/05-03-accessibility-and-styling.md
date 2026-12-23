---
title: Accessibility and styling
module: 5
position: 3
minutes: 30
objectives:
  - Build accessible components
  - Manage focus and ARIA
  - Choose a styling approach
skills: [react-app-quality]
sources:
  - title: "WAI-ARIA Authoring Practices Guide"
    url: https://www.w3.org/WAI/ARIA/apg/
  - title: "WCAG 2.2"
    url: https://www.w3.org/TR/WCAG22/
  - title: "React docs: Accessibility in React DOM components"
    url: https://react.dev/reference/react-dom/components/common
---

## Why this matters

Many people use keyboards, screen readers, magnification or voice control. Single-page apps can easily break accessibility: clickable `div`s that keyboards can't reach, modals that trap nobody, route changes that screen readers don't announce. Accessibility is also a legal requirement in many places (the EU Accessibility Act applies from June 2025) and it usually improves usability for everyone.

## Use semantic HTML first

The biggest wins come from the right elements: `<button>` for actions (focusable, works with Enter and Space), `<a href>` for navigation, `<label>` for inputs, headings in order, `<nav>`, `<main>`, lists and tables for lists and tables. ARIA is for what HTML can't express; "no ARIA is better than bad ARIA".

A simple automated check of rendered markup catches the most common slips (real tools such as axe-core, eslint-plugin-jsx-a11y and Lighthouse check far more):

```jsx
import { renderToStaticMarkup } from "react-dom/server";

function BadCard() {
  return (<div className="card"><img src="/react.png" />
    <div className="btn" onClick={() => {}}>Enrol</div>
    <input placeholder="Email" /></div>);
}
function GoodCard() {
  return (<article className="card"><img src="/react.png" alt="React logo" />
    <button type="button">Enrol</button>
    <label htmlFor="email">Email</label><input id="email" type="email" autoComplete="email" /></article>);
}

function audit(html) {
  const issues = [];
  for (const img of html.match(/<img[^>]*>/g) ?? []) if (!/\salt=/.test(img)) issues.push("img without alt text");
  if (/<div[^>]*class="btn"/.test(html)) issues.push("div used as a button (not focusable, no keyboard support)");
  for (const input of html.match(/<input[^>]*>/g) ?? []) {
    const id = input.match(/\sid="([^"]+)"/)?.[1];
    if (!id || !html.includes(`for="${id}"`)) issues.push("input without an associated label (placeholder isn't a label)");
  }
  return issues;
}
console.log("BadCard: ", audit(renderToStaticMarkup(<BadCard />)));
console.log("GoodCard:", audit(renderToStaticMarkup(<GoodCard />)));
```

```text
BadCard:  [
  'img without alt text',
  'div used as a button (not focusable, no keyboard support)',
  "input without an associated label (placeholder isn't a label)"
]
GoodCard: []
```

(React never serialises `onClick` into HTML, which is exactly the problem: the `div` has no role, focus or keyboard behaviour.)

## Focus management

- After opening a **modal**, move focus into it; trap Tab inside; close on Escape; return focus to the button that opened it. The native `<dialog>` element with `showModal()` does most of this.
- After **route changes**, move focus to the new page heading or announce the page title, since screen readers otherwise don't know the page changed.
- Keep a visible **focus outline** (`:focus-visible`); never remove it without a replacement.
- Use refs (`useRef` + `.focus()`) in effects or handlers for these.

## ARIA essentials

- `aria-label`/`aria-labelledby` for elements without visible text labels (icon buttons).
- `aria-expanded`, `aria-controls` for disclosure widgets; `aria-pressed` for toggles; `aria-current="page"` for active navigation.
- `aria-live="polite"` or `role="status"`/`"alert"` regions announce updates (form errors, "Saved").
- For complex widgets (tabs, comboboxes, menus), follow the **WAI-ARIA Authoring Practices** keyboard patterns, or use tested headless libraries (React Aria, Radix UI, Headless UI).

## Styling approaches

| Approach | Notes |
|---|---|
| Plain CSS / CSS Modules (`Button.module.css`) | Built into Vite; scoped class names; no runtime cost |
| Utility CSS (Tailwind) | Fast styling in markup; consistent design tokens |
| CSS-in-JS (styled-components, Emotion) | Styles colocated in JS; runtime cost; less suited to server components |
| Zero-runtime CSS-in-JS (vanilla-extract, Panda) | Type-safe styles compiled to CSS |
| Component libraries (MUI, Mantine, shadcn/ui) | Ready-made accessible components; follow their conventions |

Whatever you pick: use design tokens (colours, spacing, typography), check **colour contrast** (WCAG AA: 4.5:1 for body text), support dark mode and reduced motion (`prefers-reduced-motion`), and test at 200% zoom.

## Common mistakes

- **Clickable `div`s and `span`s.**
- **Placeholders as labels.**
- **Removing focus outlines.**
- **Modals without focus handling.**
- **Colour as the only signal** (red borders for errors without text).

## Try it

Make an icon-only "Delete" button and its confirmation dialog accessible.

Possible answer: `<button type="button" aria-label="Delete course Python 101" onClick={open}><TrashIcon aria-hidden="true" /></button>`; the confirmation uses `<dialog>` opened with `showModal()` (focus moves inside, Escape closes), has a heading referenced by `aria-labelledby`, focuses the safer "Cancel" button first, and returns focus to the delete button when closed; the result is announced in a `role="status"` region ("Course deleted").

## Summary

- Semantic HTML gives most accessibility for free; ARIA fills real gaps.
- Manage focus for modals and route changes, keep visible focus, and announce dynamic updates.
- Choose a styling approach that fits the team, with tokens, contrast, dark mode and reduced-motion support; check with automated tools and manual keyboard and screen-reader testing.

## Key terms

- **Semantic HTML:** Elements that convey meaning and behaviour (button, nav, label).
- **ARIA:** Attributes adding accessibility semantics.
- **Focus management:** Controlling where keyboard focus goes.
- **Live region:** An area whose updates are announced by screen readers.
- **WCAG:** Web Content Accessibility Guidelines.
- **CSS Modules:** Locally scoped CSS class names.
