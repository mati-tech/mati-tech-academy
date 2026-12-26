---
title: Visual, accessibility and performance checks
module: 4
position: 3
minutes: 40
objectives:
  - Add visual regression tests
  - Automate accessibility checks
  - Guard performance budgets in tests
skills: [test-pipeline-quality, ui-api-test-automation]
sources:
  - title: "Playwright: Visual comparisons"
    url: https://playwright.dev/python/docs/test-snapshots
  - title: "axe-core accessibility engine (Deque)"
    url: https://github.com/dequelabs/axe-core
  - title: "W3C: Web Content Accessibility Guidelines (WCAG) 2.2"
    url: https://www.w3.org/TR/WCAG22/
---

## Why this matters

Functional tests check that buttons work; they don't notice that a CSS change pushed the "Pay" button off screen, that a form field lost its label so screen reader users can't fill it in, or that a new image made the page twice as slow. **Visual regression**, **accessibility** and **performance** checks catch these classes of problems automatically. Accessibility also has legal weight: the European Accessibility Act applies to many digital products and services from June 2025, and WCAG is the common technical reference.

## Visual regression

Take screenshots of pages or components, compare them with approved **baselines**, and fail when pixels differ beyond a threshold. Playwright Test has `expect(page).to_have_screenshot()` (JavaScript/TypeScript); in Python, compare screenshots yourself or use services such as Percy, Chromatic or Applitools. Stabilise first: fixed viewport, fonts, disabled animations, masked dynamic content (dates, ads), the same browser version.

## Accessibility checks

Automated tools such as **axe-core** (with axe-playwright, Lighthouse or Pa11y) find a large share of common WCAG failures: missing alternative text, inputs without labels, buttons without accessible names, insufficient colour contrast, missing language attributes, duplicate IDs. They can't judge everything (whether alt text is meaningful, keyboard flow, cognitive load), so manual checks with a keyboard and a screen reader remain necessary.

## Performance budgets

Measure in tests what users feel: page load timing (Navigation Timing API), Largest Contentful Paint, total page weight, number of requests, and API response times; fail the build when a **budget** is exceeded. Lighthouse CI does this for web pages; load tests (Performance Testing and Tuning course) cover server capacity.

## All three in one run

The example renders a product page in headless Chromium, takes a baseline screenshot, introduces a "small" CSS change and compares pixels; runs a few basic accessibility checks with JavaScript in the page (a tiny subset of what axe-core checks); and checks timing and weight budgets:

```python
import io
from PIL import Image, ImageChops
from playwright.sync_api import sync_playwright
PAGE = """<!doctype html><html><head><title>Bag</title><style>
body{font-family:sans-serif;margin:20px} .buy{background:#0a6;color:#fff;padding:12px 24px;border:0;font-size:18px}
</style></head><body><h1>Leather bag</h1><img src="data:image/gif;base64,R0lGODlhAQABAAAAACw=" width="200" height="120">
<p>49 EUR</p><label>Quantity <input type="number" value="1"></label>
<input type="email" placeholder="Email for updates"><button class="buy">Buy now</button><button>&#9733;</button></body></html>"""
with sync_playwright() as p:
    browser = p.chromium.launch(); page = browser.new_page(viewport={"width": 600, "height": 400})
    page.set_content(PAGE); baseline = Image.open(io.BytesIO(page.screenshot())).convert("RGB")
    page.set_content(PAGE.replace("padding:12px 24px", "padding:12px 24px;margin-top:30px"))      # a "harmless" CSS tweak
    current = Image.open(io.BytesIO(page.screenshot())).convert("RGB")
    diff = ImageChops.difference(baseline, current).convert("L").point(lambda v: 255 if v > 30 else 0)
    changed = sum(diff.histogram()[255:]) / (diff.width * diff.height)
    print(f"visual diff: {changed:.2%} of pixels changed, region {diff.getbbox()} -> {'FAIL' if changed > 0.001 else 'pass'}")
    issues = page.evaluate("""() => {
      const out = [];
      if (!document.documentElement.lang) out.push('html element has no lang attribute');
      document.querySelectorAll('img').forEach(i => { if (!i.hasAttribute('alt')) out.push('image without alt text'); });
      document.querySelectorAll('input').forEach(i => { if (!i.labels.length && !i.getAttribute('aria-label')) out.push(`input[type=${i.type}] without a label`); });
      document.querySelectorAll('button').forEach(b => { if (!b.textContent.trim().match(/[A-Za-z]/) && !b.getAttribute('aria-label')) out.push(`button "${b.textContent.trim()}" without an accessible name`); });
      return out; }""")
    print("accessibility issues:", issues)
    timing = page.evaluate("() => { const n = performance.getEntriesByType('navigation')[0]; return n ? n.duration : performance.now(); }")
    weight = len(PAGE.encode())
    print(f"performance: load {timing:.0f} ms (budget 1000), page weight {weight} bytes (budget 50000) -> {'pass' if timing < 1000 and weight < 50000 else 'FAIL'}")
    browser.close()
```

```text
visual diff: 4.26% of pixels changed, region (20, 254, 576, 351) -> FAIL
accessibility issues: ['html element has no lang attribute', 'image without alt text', 'input[type=email] without a label', 'button "★" without an accessible name']
performance: load 38 ms (budget 1000), page weight 485 bytes (budget 50000) -> pass
```

The 30-pixel margin moved the button and everything below it, so the visual check flags the change (and where it is) for a human to approve as the new baseline or reject as a bug. The accessibility checks find four real WCAG problems in a page that "works": no language attribute, an image without alt text, an email field with only a placeholder (placeholders aren't labels), and a star-icon button with no accessible name. The budget check passes for this tiny page; on real pages, budgets catch the moment a new library or image pushes load time over the limit.

## Common mistakes

- **Unstable screenshots** (animations, dates, fonts) causing constant false alarms.
- **Approving visual diffs without looking.**
- **Treating automated accessibility checks as complete.**
- **Performance budgets measured on unrepresentative machines** without tolerances.
- **Running these checks only before releases** instead of continuously.

## Try it

A design system team maintains 60 UI components used by five product teams. Propose an automated quality setup for them.

Possible answer: render each component in its states (Storybook or similar) and run visual regression on every pull request with reviewer approval of changes; run axe-core on every component story and fail on serious violations; add keyboard interaction tests with Playwright for interactive components (menus, dialogs: focus trap, Escape closes); track bundle size per component with a budget; publish results in the pull request. Product teams then inherit accessible, visually stable components.

## Summary

- Visual regression compares screenshots with baselines; stabilise rendering and review diffs.
- Automated accessibility checks catch many WCAG failures (labels, alt text, names, contrast, language) but don't replace manual checks.
- Performance budgets on timing and weight stop regressions early in the pipeline.

## Key terms

- **Visual regression test:** Comparing screenshots against approved baselines.
- **Baseline:** The approved reference screenshot.
- **WCAG:** Web Content Accessibility Guidelines.
- **Accessible name:** The name assistive technology announces for an element.
- **Performance budget:** A limit on metrics such as load time or page weight.
