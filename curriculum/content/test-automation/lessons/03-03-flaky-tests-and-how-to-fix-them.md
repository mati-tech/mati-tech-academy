---
title: Flaky tests and how to fix them
module: 3
position: 3
minutes: 40
objectives:
  - Recognise causes of flakiness
  - Measure flakiness
  - Fix and prevent flaky tests
skills: [ui-api-test-automation, test-pipeline-quality]
sources:
  - title: "Google Testing Blog: Flaky tests at Google and how we mitigate them"
    url: https://testing.googleblog.com/2016/05/flaky-tests-at-google-and-how-we.html
  - title: "Luo et al.: An empirical analysis of flaky tests (FSE 2014)"
    url: https://dl.acm.org/doi/10.1145/2635868.2635920
  - title: "Playwright for Python: Auto-waiting and actionability"
    url: https://playwright.dev/python/docs/actionability
---

## Why this matters

A **flaky test** passes and fails on the same code. Google has reported that a significant share of its tests showed some flakiness, and flaky failures cost engineers enormous time in re-runs and investigations. Worse, they destroy trust: when red builds are often "just flaky", people start ignoring red, and real regressions slip through. Fixing flakiness is one of the highest-value activities in any automation effort.

## Common causes

| Cause | Example | Fix |
|---|---|---|
| **Timing / async waits** | `sleep(0.5)` and hoping the page loaded | Auto-waiting actions and web-first assertions; wait for specific conditions |
| **Shared state and order dependence** | Tests using data from other tests | Isolation and factories (lesson 2.2) |
| **Uncontrolled time and randomness** | Tests failing at midnight or on the 31st | Inject clocks; seed random generators |
| **Environment** | Slow CI machines, shared test environments, network calls | Fakes for third parties, enough resources, retries only at the network layer |
| **Concurrency in the product** | Real race conditions | That's a bug: fix the product |
| **Test infrastructure** | Browser crashes, resource leaks | Fresh contexts per test, cleanup, updated tools |

Studies of open-source projects (for example Luo et al., 2014) found asynchronous waits and concurrency to be the most common root causes.

## Measuring a flaky test

The example runs two versions of the same UI test 20 times against the lab shop, whose server responds in 200–900 ms: one with fixed sleeps, one with Playwright's auto-waiting:

```python
import time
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
def sign_in(page):
    page.set_content(SHOP)
    page.get_by_label("Email").fill("ana@test.example"); page.get_by_label("Password").fill("secret123")
    page.get_by_role("button", name="Sign in").click()
def flaky_version(page):                                   # what many legacy suites do
    sign_in(page); time.sleep(0.5)                         # "products usually load in half a second"
    if page.get_by_role("button", name="Add Canvas tote").count() == 0: raise AssertionError("product not found")
    page.get_by_role("button", name="Add Canvas tote").click(); time.sleep(0.5)
    assert page.get_by_label("cart items").text_content() == "1", "cart not updated"
def robust_version(page):
    sign_in(page)
    page.get_by_role("button", name="Add Canvas tote").click()            # waits for the button to appear
    expect(page.get_by_label("cart items")).to_have_text("1")             # retries until the update arrives
results = {}
with sync_playwright() as p:
    browser = p.chromium.launch()
    for name, test in [("sleep-based", flaky_version), ("auto-waiting", robust_version)]:
        outcomes, t0 = [], time.perf_counter()
        for run in range(20):
            page = browser.new_page()
            try: test(page); outcomes.append("pass")
            except AssertionError as e: outcomes.append(str(e))
            page.close()
        fails = [o for o in outcomes if o != "pass"]
        print(f"{name:13} {20 - len(fails)}/20 passed, {len(fails)} failed {sorted(set(fails))}, {(time.perf_counter() - t0) / 20:.2f} s per run")
    browser.close()
```

```text
sleep-based   3/20 passed, 17 failed ['cart not updated', 'product not found'], 0.80 s per run
auto-waiting  20/20 passed, 0 failed [], 1.82 s per run
```

The sleep-based test fails a large share of runs, with two different error messages depending on which wait was too short, which makes failures look unrelated and wastes debugging time. The auto-waiting version passes every time. It takes longer per run here because it genuinely waits for the slow server, while the sleep version often "finishes" early by failing; when the app is fast, the auto-waiting version is the quicker one, because it never waits longer than needed, whereas sleeps always cost their full duration. Running a suspect test many times (`pytest --count 50` with pytest-repeat, or a loop in CI) is the standard way to measure flakiness before and after a fix.

## A policy for flaky tests

1. **Detect**: track test results over time; a test that fails and then passes on retry without code changes is flaky.
2. **Quarantine** quickly: move it out of the blocking suite (with a marker and a ticket) so it stops blocking others, but keep running it to gather data.
3. **Fix the root cause** within an agreed time, or delete the test if it isn't worth fixing.
4. **Don't hide flakiness with blind retries**: automatic reruns (pytest-rerunfailures) can keep pipelines moving, but always report retried tests as flaky and track them.
5. **Prevent**: code review rules (no sleeps, no shared state), stable test environments, and running new tests repeatedly before merging.

## Common mistakes

- **Rerunning until green** and calling it fixed.
- **Increasing sleeps** to "fix" timing problems.
- **Ignoring flaky tests** because "it's just the test".
- **Quarantining forever** without fixing or deleting.
- **Blaming the test** when the product has a real race condition.

## Try it

A test that creates an order and immediately searches for it fails about 1 in 30 runs in CI, never locally. Give three hypotheses and how you'd test each.

Possible answer: (1) the search index updates asynchronously, so the order isn't searchable yet: check by polling the search API in the failing case or reading the indexing delay in logs; fix by waiting for the order to appear (with a timeout) or by searching through a consistent read path. (2) Another test running in parallel in CI uses the same customer or order data: check by running with `-p no:xdist` or by making data unique per test. (3) CI machines are slower, exposing a fixed timeout: check timings in CI logs and traces, and replace fixed waits with condition-based waits.

## Summary

- Flaky tests pass and fail on the same code, wasting time and destroying trust in the suite.
- The most common causes are timing assumptions, shared state, uncontrolled time and randomness, and environment issues.
- Measure flakiness by repeated runs, quarantine quickly, fix root causes, avoid blind retries and prevent new flaky tests.

## Key terms

- **Flaky test:** A test with non-deterministic results on the same code.
- **Quarantine:** Moving a flaky test out of the blocking suite while it's fixed.
- **Race condition:** A behaviour depending on the timing of concurrent events.
- **Condition-based wait:** Waiting until a specific condition becomes true.
- **Retry:** Re-running a failed test or operation.
