---
title: Page objects and maintainable UI tests
module: 3
position: 2
minutes: 40
objectives:
  - Structure UI tests with page objects
  - Reduce duplication
  - Balance UI and lower-level tests
skills: [ui-api-test-automation]
sources:
  - title: "Playwright for Python: Page object models"
    url: https://playwright.dev/python/docs/pom
  - title: "Martin Fowler: PageObject"
    url: https://martinfowler.com/bliki/PageObject.html
  - title: "Ham Vocke: The practical test pyramid"
    url: https://martinfowler.com/articles/practical-test-pyramid.html
---

## Why this matters

A UI suite of 200 tests that each locate the "Sign in" button themselves has 200 places to fix when the button changes. Tests become hard to read too, buried in clicks and selectors instead of describing behaviour. The **page object** pattern puts each page's locators and actions in one class, so tests read like user stories and UI changes are fixed in one place. Together with keeping UI tests few (lesson 1.1), it's the main tool for maintainable end-to-end suites.

## The pattern

- One class per page or component (login form, product list, cart).
- Locators are attributes; user actions are methods (`sign_in`, `add`, `checkout`).
- Methods return the page the user lands on, so steps chain naturally.
- **Assertions stay mostly in tests**; page objects may wait for an action to complete (that's part of the action), but tests decide what's expected.
- Variations: **screenplay pattern** (actors, tasks, questions), component objects for reusable widgets.

## Page objects for the lab shop

The example wraps the lab shop from lesson 3.1 in two page objects, writes two readable tests, then simulates the UI team renaming the "Sign in" button to "Log in":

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
class LoginPage:                                           # one class per page: locators and actions live here
    def __init__(self, page):
        self.page = page
        self.email, self.password = page.get_by_label("Email"), page.get_by_label("Password")
        self.submit, self.error = page.get_by_role("button", name="Sign in"), page.get_by_role("alert")
    def sign_in(self, email, password):
        self.email.fill(email); self.password.fill(password); self.submit.click()
        return ShopPage(self.page)
class ShopPage:
    def __init__(self, page):
        self.page = page
        self.cart = page.get_by_label("cart items"); self.status = page.get_by_role("status")
    def add(self, product):
        before = int(self.cart.text_content())
        self.page.get_by_role("button", name=f"Add {product}").click()
        expect(self.cart).to_have_text(str(before + 1))    # the page object knows when an add has finished
        return self
    def checkout(self):
        self.page.get_by_role("button", name="Checkout").click(); expect(self.status).to_have_text("Order confirmed")
        return self
def test_customer_buys_two_items(page):                    # the test reads like a user story
    shop = LoginPage(page).sign_in("ana@test.example", "secret123")
    shop.add("Canvas tote").add("Leather bag").checkout()
    expect(shop.cart).to_have_text("2")
def test_wrong_password_shows_error(page):
    login = LoginPage(page); login.sign_in("ana@test.example", "nope")
    expect(login.error).to_have_text("Wrong email or password")
with sync_playwright() as p:
    browser = p.chromium.launch()
    for test in (test_customer_buys_two_items, test_wrong_password_shows_error):
        page = browser.new_page(); page.set_content(SHOP)
        test(page); print(f"{test.__name__}: passed"); page.close()
    page = browser.new_page(); page.set_default_timeout(3000)                          # fail fast in this demo
    page.set_content(SHOP.replace(">Sign in<", ">Log in<"))                               # the UI team renames the button
    try: test_customer_buys_two_items(page)
    except Exception as e: print("after renaming the button:", type(e).__name__, "-", str(e).splitlines()[0][:70])
    browser.close()
```

```text
test_customer_buys_two_items: passed
test_wrong_password_shows_error: passed
after renaming the button: TimeoutError - Locator.click: Timeout 3000ms exceeded.
```

The tests describe what a customer does, without a single locator. When the button was renamed, the test failed with a clear timeout on the "Sign in" locator, and the fix is one line in `LoginPage`, not in every test that signs in. In a real suite, the page objects live in a `pages/` package and pytest-playwright's `page` fixture replaces the manual loop.

## Keeping UI suites small and useful

- Automate a **few critical journeys** end to end (sign-up, purchase, key admin flows); push variations (every discount rule, every validation message) down to API and unit tests.
- **Set up state through the API**, not the UI: create the user and cart by API calls, then test only the checkout screens.
- Reuse **authentication state** (Playwright's `storage_state`) instead of logging in through the form in every test.
- Run UI tests in parallel and across browsers only where it adds value.

## Common mistakes

- **Locators duplicated in tests.**
- **Page objects full of assertions**, hiding what tests check.
- **God objects**: one class for the whole application.
- **Every test logging in through the UI.**
- **UI tests for logic that belongs at lower levels.**

## Try it

Design page objects for a three-step checkout (address, delivery option, payment). What methods would each have, and how would a test that checks a free-delivery threshold look?

Possible answer: `AddressPage.fill(address) -> DeliveryPage`; `DeliveryPage.choose(option)`, `DeliveryPage.price(option)`, `continue_() -> PaymentPage`; `PaymentPage.pay_with_test_card(card) -> ConfirmationPage` with `order_number()`. The test creates a cart worth exactly the threshold through the API, opens the address page, fills it, and asserts `expect(delivery.price("standard")).to_have_text("Free")`; variations around the threshold belong in unit or API tests of the pricing rule.

## Summary

- Page objects encapsulate locators and actions per page, so tests read like user stories and UI changes are fixed once.
- Keep assertions in tests, return the next page from actions, and use component objects for shared widgets.
- Keep UI suites small: critical journeys only, state set up through APIs, reused login state.

## Key terms

- **Page object:** A class representing a page's elements and actions for tests.
- **Component object:** A page object for a reusable part of a page.
- **Screenplay pattern:** An alternative model of actors performing tasks.
- **Storage state:** Saved cookies and storage to reuse a logged-in session.
- **Critical user journey:** A user flow essential to the business.
