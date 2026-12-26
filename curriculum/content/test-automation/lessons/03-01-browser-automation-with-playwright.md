---
title: Browser automation with Playwright
module: 3
position: 1
minutes: 45
objectives:
  - Automate browsers with Playwright
  - Use resilient locators
  - Rely on auto-waiting assertions
skills: [ui-api-test-automation]
sources:
  - title: "Playwright for Python: Locators"
    url: https://playwright.dev/python/docs/locators
  - title: "Playwright for Python: Auto-waiting and actionability"
    url: https://playwright.dev/python/docs/actionability
  - title: "Playwright for Python: Assertions"
    url: https://playwright.dev/python/docs/test-assertions
---

## Why this matters

Some things can only be checked through the real user interface: that a customer can actually sign in, add a product and check out in a browser, with the JavaScript, CSS and back end working together. End-to-end UI tests do this, and they're the tests most likely to be slow and flaky. Modern tools such as **Playwright** (Microsoft, 2020) make them far more reliable than older approaches by **waiting automatically** for elements to be ready and by encouraging **user-facing locators**. Playwright drives Chromium, Firefox and WebKit, and has APIs for Python, JavaScript/TypeScript, Java and .NET.

## Locators

Find elements the way users do, so tests survive markup changes:

| Prefer | Example | Avoid |
|---|---|---|
| Role and accessible name | `get_by_role("button", name="Sign in")` | `#btn-3 > span` |
| Label | `get_by_label("Email")` | `input:nth-child(2)` |
| Text | `get_by_text("Order confirmed")` | XPath with positions |
| Test ID (when nothing else fits) | `get_by_test_id("cart-badge")` | Generated class names |

Role-based locators also nudge teams towards accessible markup: if a test can't find a button by its name, a screen reader user probably can't either.

## Auto-waiting

Before clicking, Playwright waits until the element is attached, visible, stable, enabled and receives events. **Web-first assertions** such as `expect(locator).to_have_text(...)` retry until they pass or time out (5 seconds by default). So tests don't need `sleep` calls for asynchronous pages, which are the main source of flaky UI tests (lesson 3.3).

## Testing a lab shop

The example runs a real headless Chromium against a small shop page whose "server" responds after random delays (200–900 ms). The test signs in with a wrong and then a correct password, adds a product that appears asynchronously, and checks out:

```python
from playwright.sync_api import sync_playwright, expect
SHOP = """<!doctype html><html lang="en"><head><meta charset="utf-8"><title>Lab Shop</title></head><body>
<header><h1>Lab Shop</h1><span id="cart-count" aria-label="cart items">0</span></header>
<main>
<section id="login">
  <label for="email">Email</label><input id="email" type="email">
  <label for="password">Password</label><input id="password" type="password">
  <button id="login-btn">Sign in</button><p id="login-error" role="alert"></p>
</section>
<section id="shop" hidden>
  <p id="welcome"></p>
  <ul id="products" aria-label="products"></ul>
  <button id="checkout" disabled>Checkout</button><p id="status" role="status"></p>
</section>
</main>
<script>
const delay = () => 200 + Math.random() * 700;               // the "server" is sometimes slow
document.getElementById('login-btn').onclick = () => {
  const e = document.getElementById('email').value, p = document.getElementById('password').value;
  if (p !== 'secret123') { document.getElementById('login-error').textContent = 'Wrong email or password'; return; }
  document.getElementById('login').hidden = true; document.getElementById('shop').hidden = false;
  document.getElementById('welcome').textContent = 'Welcome, ' + e;
  setTimeout(() => {                                            // products arrive asynchronously
    for (const [name, price] of [['Leather bag', 49], ['Canvas tote', 19], ['Travel backpack', 79]]) {
      const li = document.createElement('li'); li.textContent = name + ' ' + price + ' EUR ';
      const b = document.createElement('button'); b.textContent = 'Add ' + name;
      b.onclick = () => setTimeout(() => {
        const c = document.getElementById('cart-count'); c.textContent = +c.textContent + 1;
        document.getElementById('checkout').disabled = false; }, delay());
      li.appendChild(b); document.getElementById('products').appendChild(li);
    }
  }, delay());
};
document.getElementById('checkout').onclick = () => setTimeout(() => {
  document.getElementById('status').textContent = 'Order confirmed'; }, delay());
</script></body></html>"""
with sync_playwright() as p:
    browser = p.chromium.launch(); page = browser.new_page()
    page.set_content(SHOP)
    page.get_by_label("Email").fill("ana@test.example")                     # locate inputs by their labels
    page.get_by_label("Password").fill("wrong")
    page.get_by_role("button", name="Sign in").click()
    expect(page.get_by_role("alert")).to_have_text("Wrong email or password")
    print("wrong password -> alert:", page.get_by_role("alert").text_content())
    page.get_by_label("Password").fill("secret123")
    page.get_by_role("button", name="Sign in").click()
    expect(page.get_by_text("Welcome, ana@test.example")).to_be_visible()
    add = page.get_by_role("button", name="Add Canvas tote")
    add.click()                                                              # Playwright waits until the button exists
    expect(page.get_by_label("cart items")).to_have_text("1")                # ...and retries this assertion until true
    page.get_by_role("button", name="Checkout").click()
    expect(page.get_by_role("status")).to_have_text("Order confirmed")
    print("products listed:", page.get_by_role("list", name="products").get_by_role("listitem").count())
    print("cart:", page.get_by_label("cart items").text_content(), "| status:", page.get_by_role("status").text_content())
    browser.close()
```

```text
wrong password -> alert: Wrong email or password
products listed: 3
cart: 1 | status: Order confirmed
```

The test never waits a fixed time, yet passes reliably: the click on "Add Canvas tote" waited until the products had loaded, and each `expect` retried until the slow, randomly delayed update arrived. Every locator uses what a user sees (labels, roles, button names, text). With pytest, the `pytest-playwright` plugin provides `page` and `browser` fixtures, tracing (`--tracing retain-on-failure` records a timeline with screenshots, DOM snapshots and network for failed tests) and cross-browser runs (`--browser firefox`).

## Common mistakes

- **CSS or XPath locators tied to layout.**
- **Fixed sleeps** instead of auto-waiting assertions.
- **Asserting on values read too early** (`text_content()` once, instead of `expect(...)`).
- **Testing business logic through the UI** that API tests could cover.
- **No traces or screenshots** to debug CI failures.

## Try it

A test does `page.click("#submit"); time.sleep(3); assert page.inner_text(".msg") == "Saved"`. Rewrite it in Playwright style and explain the improvement.

Possible answer: `page.get_by_role("button", name="Save").click()` then `expect(page.get_by_role("status")).to_have_text("Saved")`. The role-based locator survives ID and class changes; the web-first assertion waits only as long as needed (faster when the app is quick) and up to the timeout when it's slow (no flaky failure when saving takes 3.5 s), and gives a clear failure message with the actual text.

## Summary

- Playwright automates real browsers with user-facing locators and automatic waiting.
- Prefer role, label and text locators; use test IDs only when needed.
- Web-first assertions retry until they pass, removing the need for sleeps; traces make CI failures debuggable.

## Key terms

- **End-to-end UI test:** A test driving the application through its user interface.
- **Locator:** A way to find elements on a page.
- **Accessible name:** The name assistive technologies use for an element.
- **Auto-waiting:** Waiting for elements to be ready before acting.
- **Web-first assertion:** An assertion that retries until a condition is met.
