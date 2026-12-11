---
title: Exploratory testing, bug reports and regression tests
module: 6
position: 2
minutes: 25
objectives:
  - Plan and run a time-boxed exploratory testing session with a charter
  - Write a bug report a developer can act on, with severity and priority
  - Protect a fix with a regression test that fails before and passes after
skills: [exploratory-testing, testing-basics]
sources:
  - title: "ISTQB Certified Tester Foundation Level (CTFL) v4.0: experience-based techniques and defect management"
    url: https://istqb.org/certifications/certified-tester-foundation-level-ctfl-v4-0/
  - title: "Elisabeth Hendrickson: Explore It! (Pragmatic Bookshelf, 2013)"
    url: https://pragprog.com/titles/ehxta/explore-it/
  - title: "Mozilla: Bug writing guidelines"
    url: https://bugzilla.mozilla.org/page.cgi?id=bug-writing.html
---

## Why this matters

Automated tests check what someone thought of in advance. Many real bugs come from what **nobody** thought of: a user pasting text with emojis, pressing Back in the middle of payment, opening the app on a tiny phone. Finding those takes a curious person actually using the software. And once a bug is found, two more skills decide whether it gets fixed and stays fixed: reporting it clearly, and turning it into an automated regression test.

## Exploratory testing

**Exploratory testing** means designing, running and evaluating tests **at the same time**, while you learn about the software. You don't follow a script; each thing you try is guided by what the last one showed you. The ISTQB syllabus groups it with **error guessing** (lesson 3.1) as an experience-based technique.

Exploratory doesn't mean random. Good exploration is structured:

### Charters

A **charter** is a short mission for one session. A popular template, from Elisabeth Hendrickson's book *Explore It!*:

> Explore **(target)** with **(resources)** to discover **(information)**.

Examples:

- Explore **the sign-up form** with **unusual names and email addresses** to discover **validation problems**.
- Explore **checkout** with **the Back button and a second browser tab** to discover **orders paid twice or lost**.
- Explore **the ticket price screen** with **ages at every boundary** to discover **wrong prices**.

### Sessions

Exploration is usually done in **time-boxed sessions**, often 45–90 minutes, each with one charter. During the session, take short notes: what you tried, what you noticed, questions, and bugs. Afterwards, a short **debrief** with the team shares what you learned and decides what to explore next. This style is known as session-based testing.

### Ideas for what to try

Heuristics are rules of thumb that suggest experiments. A few that find bugs again and again:

- **Boundaries and sizes:** zero, one, the maximum, one more than the maximum, empty, very long text.
- **Unusual characters:** spaces at the start and end, emojis, letters from other alphabets (`Ёлка`, `Zoë`), quotes and `<script>`.
- **Interruptions:** Back, refresh, double-click on Submit, losing the network, closing the tab mid-way.
- **Order and timing:** doing steps in an unexpected order, or two users changing the same thing at once.
- **Configuration:** a small screen, a different browser, a different language or time zone.

## Writing a bug report

A bug that isn't reported clearly often isn't fixed. You may have met bug reports in the Communication and Teamwork course; here's what testers include. The ISTQB syllabus lists similar fields for a defect report:

- **A unique ID and a title that summarises the problem.** "Orders of exactly 3000 rubles are charged delivery", not "Delivery broken".
- **Environment:** version or build, browser or device, test or live system.
- **Steps to reproduce:** numbered, starting from a known state, precise enough that someone else gets the same result.
- **Expected result and actual result**, separately.
- **Evidence:** a screenshot, log lines, the exact error message.
- **Severity and priority.**

**Severity** is how bad the impact is (data loss, wrong money, crash, cosmetic). **Priority** is how soon it should be fixed. They're related but not the same: a typo in the company name on the home page is low severity but high priority; a crash in a rarely used admin report might be high severity but lower priority. Testers usually suggest severity; the team or product owner decides priority.

An example:

```text
SHOP-214  Orders of exactly 3000 rubles are charged 300 rubles delivery

Environment: shop.example.com test server, build 2.8.1, Chrome 138, Windows 11
Severity: Major (customers pay a charge they shouldn't)   Priority: High

Steps to reproduce:
1. Log in as test user anna@example.com.
2. Add items to the basket so the total is exactly 3000 rubles.
3. Go to checkout.

Expected: Delivery: 0 rubles (free delivery for orders of 3000 rubles or more,
          see the delivery rules page).
Actual:   Delivery: 300 rubles. Total 3300 rubles.

Notes: An order of 3001 rubles correctly shows free delivery.
Screenshot attached: checkout-3000.png
```

The note at the end is a gift to the developer: by testing a neighbouring value, the tester has already narrowed the bug down to the boundary.

## From bug to regression test

When a bug is fixed, how do you make sure it never comes back? Write an automated test that **reproduces the bug**, watch it fail, then fix the code and watch it pass. This is the TDD habit from lesson 3.3, applied to bugs.

The developer finds the delivery code:

```python
def shipping_cost(total):
    """Free delivery for orders of 3000 rubles or more."""
    if total > 3000:
        return 0
    return 300
```

First, a test that reproduces SHOP-214, added to the existing tests:

```python
from shipping import shipping_cost


def test_small_order_pays_delivery():
    assert shipping_cost(1000) == 300


def test_large_order_is_free():
    assert shipping_cost(5000) == 0


def test_exactly_3000_is_free():
    """Regression test for bug SHOP-214."""
    assert shipping_cost(3000) == 0
```

```text
$ pytest -q
..F                                                                      [100%]
...
E       assert 300 == 0
E        +  where 300 = shipping_cost(3000)
...
1 failed, 2 passed in 0.01s
```

The test fails for exactly the reason in the bug report, so it really captures the bug. Now the fix: `>` becomes `>=`.

```text
$ pytest -q
...                                                                      [100%]
3 passed in 0.01s
```

The old tests still pass (no regression), the new one passes (the fix is confirmed), and from now on CI runs this test on every change. If someone ever "simplifies" the comparison back to `>`, the build goes red before customers notice. Mentioning the bug ID in the test's docstring tells future readers why the test exists.

## Common mistakes

- **Exploring without a charter or notes.** You can't report what you can't remember, and the team can't see what was covered.
- **Vague bug titles and steps** ("checkout doesn't work"). Give exact steps, data and results.
- **Mixing several bugs in one report.** One problem per report, so each can be fixed and closed separately.
- **Fixing a bug without a test.** Bugs that were fixed once come back surprisingly often.
- **Writing the regression test after the fix.** It might pass for the wrong reason. Watch it fail first.

## Try it

You explore a registration form with the charter "Explore the name field with unusual input to discover validation problems". You find that the name `Zoë` is rejected with "Name may contain only letters".

1. Write a one-line bug title.
2. Suggest a severity and give a reason.
3. Write a regression test for a function `is_valid_name(name)` that captures the bug.

Possible answers:

1. "Names with accented letters (e.g. Zoë) are rejected as invalid."
2. Major: real customers can't register at all with their own names. (Priority would depend on how many users are affected; for an international shop, high.)
3. A parametrized test, so other alphabets are covered too:

```python
import pytest

from registration import is_valid_name


@pytest.mark.parametrize("name", ["Zoë", "Ёлка", "José"])
def test_names_with_non_english_letters_are_valid(name):
    """Regression test for bug REG-57."""
    assert is_valid_name(name) is True
```

## Summary

- Exploratory testing designs and runs tests at the same time; give it structure with charters ("Explore target with resources to discover information"), time-boxed sessions, notes and debriefs.
- Heuristics such as boundaries, unusual characters, interruptions and configurations suggest experiments.
- A good bug report has an ID, a clear title, the environment, steps, expected and actual results, evidence, severity and priority.
- Protect every fix with a regression test that fails before the fix and passes after it.

## Key terms

- **Exploratory testing:** Simultaneous test design, execution and learning, guided by what you discover.
- **Charter:** A short mission that guides one exploratory session.
- **Session-based testing:** Exploratory testing organised in time-boxed sessions with notes and debriefs.
- **Severity:** How serious a defect's impact is.
- **Priority:** How soon a defect should be fixed.
- **Regression test:** An automated test that ensures a fixed bug doesn't return.
