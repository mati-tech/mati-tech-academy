---
title: Why software testing matters
module: 1
position: 1
minutes: 20
preview: true
objectives:
  - Explain what testing is and what it can and can't prove
  - Tell errors, defects and failures apart
  - Describe the seven testing principles
  - Explain why testing early and automatically saves time
skills: [testing-basics]
sources:
  - title: "ISTQB Certified Tester Foundation Level (CTFL) v4.0"
    url: https://istqb.org/certifications/certified-tester-foundation-level-ctfl-v4-0/
  - title: "pytest documentation"
    url: https://docs.pytest.org/en/stable/
---

## Why this matters

Every day people use software with bugs: a banking app shows the wrong balance, a shop charges a customer twice, a booking site loses a reservation. Bugs happen because software is written by people, and people make mistakes. That will never change.

What can change is **who finds the bug first**. If a test finds it, a developer fixes it in minutes. If a customer finds it, it costs support calls, refunds, reputation, and sometimes much more. Testing is how teams find problems while they're still cheap to fix.

This course teaches testing the way professional teams do it: how to choose good test cases, how to automate them with Python and **pytest**, how to keep them reliable, and how to test what automation can't reach.

## What testing is

**Testing** means checking what software actually does against what it should do, and looking for the places where those differ.

You met the basic idea in the Python course: call a function with a known input and compare the result with the answer you expect.

```python
def add(a, b):
    return a + b


def test_add():
    assert add(2, 3) == 5
```

If `add` returns 5, the test passes. If someone later breaks `add` so it returns 6, the test fails immediately and points at the problem. A test is a small, repeatable experiment: same input, same expected result, every time.

Testing isn't only running code. Reading a requirement and asking "what should happen if the user enters zero?" is also testing, and it often finds problems before any code exists.

## Errors, defects and failures

Testers use three words carefully:

- An **error** (or mistake) is something a person does wrong: misreading a requirement, typing `>` instead of `>=`.
- A **defect** (or bug, or fault) is the resulting problem in the code or document.
- A **failure** is what you see when the defect is triggered: a wrong result, a crash, a frozen screen.

A defect can sit in code for years without causing a failure, if nobody ever uses that path. Testing tries to trigger failures on purpose so the defects behind them can be found and fixed. **Debugging** is the next step: finding the defect that caused a failure and fixing it.

## A bug that a test would catch

The rule: "Orders of 100 or more get a 10% discount." A developer writes:

```python
def discount(price):
    if price > 100:
        return price * 0.9
    return price
```

It looks fine. A test at the exact boundary disagrees:

```python
from discount import discount


def test_discount_over_100():
    assert discount(200) == 180


def test_discount_at_100():
    assert discount(100) == 90  # the rule says "100 or more"
```

```text
$ pytest -q
.F                                                                       [100%]
...
E       assert 100 == 90
E        +  where 100 = discount(100)
...
1 failed, 1 passed in 0.01s
```

(The `...` marks lines left out. You'll learn to read the full report in lesson 1.3.)

The developer typed `>` where the rule needed `>=`: an error, which left a defect, which the test turned into a visible failure. Notice the first test passed: testing only "normal" values would have missed this. Lesson 3.1 shows how to choose values like 100 systematically.

## The seven testing principles

The **ISTQB** (International Software Testing Qualifications Board) runs the most widely used testing certification. Its Foundation Level syllabus, version 4.0, lists seven principles. They're worth knowing because they explain how testers think:

1. **Testing shows the presence, not the absence, of defects.** Tests can prove a bug exists. Passing tests can't prove there are no bugs, only that the cases you tried worked.
2. **Exhaustive testing is impossible.** A function taking two 64-bit numbers has more input combinations than you could test in the age of the universe. You must **choose** tests, using techniques and risk.
3. **Early testing saves time and money.** A mistake caught while reviewing a requirement costs a conversation. The same mistake found by customers costs far more.
4. **Defects cluster together.** A small number of components usually contain most of the defects. When you find bugs in one area, look harder there.
5. **Tests wear out.** Running the same tests again and again eventually stops finding new defects. Tests need to be reviewed and new ones added.
6. **Testing is context dependent.** Testing a game, a bank and a medical device are different jobs with different risks and rules.
7. **Absence-of-defects fallacy.** Software can pass every test and still be useless if it doesn't do what users actually need.

## Manual and automated testing

**Manual testing** means a person uses the software and checks it: clicking through a sign-up form, trying strange inputs, judging whether a page looks right. People are good at noticing the unexpected.

**Automated testing** means code checks code. An automated test runs in milliseconds, never forgets a step, and can run thousands of times a day, for example on every change a developer pushes (lesson 6.1). Most of this course is about automated tests, because they're what let teams change software quickly without breaking it. Lesson 6.2 returns to the human side: exploratory testing and bug reports.

## Common mistakes

- **"I'll test it by hand later."** Manual checks aren't repeated reliably. A test you automate once runs forever.
- **"The code is too simple to be wrong."** The discount function above is four lines long.
- **Testing only the happy path.** Bugs love edges: zero, negative numbers, empty text, exactly 100, very large values.
- **Treating a passing test suite as proof.** It's evidence, and only as good as the cases you chose.

## Try it

For each situation, name the error, the defect and the failure.

1. A developer misreads "minimum age 18" as "over 18". Users who are exactly 18 can't register.
2. A shop's tax rate is copied wrongly into a settings file as 0.02 instead of 0.20. Invoices show too little tax.

Possible answers:

1. Error: misreading the requirement. Defect: the code checks `age > 18`. Failure: 18-year-olds see "You must be 18 or older".
2. Error: a typing mistake while copying. Defect: the wrong value 0.02 in the settings file. Failure: invoices with tax ten times too low.

## Summary

- Testing checks what software does against what it should do; it finds problems while they're cheap to fix.
- A person's error leaves a defect in the code, which shows up as a failure when triggered; debugging finds and fixes the defect.
- The seven principles: tests show presence not absence of defects; exhaustive testing is impossible; test early; defects cluster; tests wear out; testing depends on context; passing tests don't guarantee useful software.
- Automated tests are fast and repeatable; manual testing finds the unexpected. Teams need both.

## Key terms

- **Test:** A repeatable check that compares actual behaviour with expected behaviour.
- **Defect (bug):** A flaw in code or a document that can cause a failure.
- **Failure:** An observable wrong behaviour, such as a wrong result or a crash.
- **Debugging:** Finding and fixing the defect behind a failure.
- **Happy path:** The normal, expected way of using a feature, with valid input.
- **Automated test:** A test written as code that a tool runs and checks without a person.
