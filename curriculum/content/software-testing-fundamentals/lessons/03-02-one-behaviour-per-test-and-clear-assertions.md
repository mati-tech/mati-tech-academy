---
title: One behaviour per test, and clear assertions
module: 3
position: 2
minutes: 25
objectives:
  - Split a test that checks several behaviours
  - Name tests so a failure explains itself
  - Write assertions that show useful values when they fail
  - Add custom messages where the reason isn't obvious
skills: [test-design, pytest-automation]
sources:
  - title: "pytest: How to write and report assertions in tests"
    url: https://docs.pytest.org/en/stable/how-to/assert.html
  - title: "Martin Fowler: Given When Then"
    url: https://martinfowler.com/bliki/GivenWhenThen.html
---

## Why this matters

A test suite is read far more often than it's written: every time a test fails, someone has to understand it quickly. A good test says **what behaviour broke** in its name and **how** in its failure message. A bad one makes you read thirty lines of code and run a debugger. This lesson is about writing tests that explain themselves.

## One behaviour per test

A **behaviour** is one thing the code should do in one situation: "the total includes every item", "removing an item lowers the count", "an empty name is refused". A good test checks one behaviour.

Here's a test that checks four things about a shopping cart, which has a bug in `remove`:

```python
from cart import Cart


def test_shopping_cart():
    cart = Cart()
    cart.add("apple", 100)
    cart.add("bread", 60)
    assert cart.total() == 160
    assert cart.item_count() == 2
    cart.remove("apple")
    assert cart.item_count() == 1
    assert cart.total() == 60
```

```text
$ pytest -q
F                                                                        [100%]
...
>       assert cart.item_count() == 1
E       assert 2 == 1
...
FAILED test_cart.py::test_shopping_cart - assert 2 == 1
1 failed in 0.01s
```

The name `test_shopping_cart` says nothing about what broke. And when the third assert fails, the test **stops**: the fourth assert never runs, so you don't learn whether the total is right.

Split by behaviour, with a small helper to avoid repeating the setup:

```python
from cart import Cart


def make_cart():
    cart = Cart()
    cart.add("apple", 100)
    cart.add("bread", 60)
    return cart


def test_total_after_adding():
    assert make_cart().total() == 160


def test_count_after_adding():
    assert make_cart().item_count() == 2


def test_count_after_removing():
    cart = make_cart()
    cart.remove("apple")
    assert cart.item_count() == 1


def test_total_after_removing():
    cart = make_cart()
    cart.remove("apple")
    assert cart.total() == 60
```

```text
$ pytest -q
..F.                                                                     [100%]
...
FAILED test_cart.py::test_count_after_removing - assert 2 == 1
1 failed, 3 passed in 0.01s
```

Now the summary alone says: removing an item doesn't lower the count, **but the total is right**. That narrows the bug down a lot: `remove` probably keeps the item with price 0 instead of deleting it. (It does.) Each test also starts from a fresh cart, so they can't affect each other. Lesson 4.3 replaces `make_cart()` with a pytest fixture.

### "One behaviour" isn't "one assert"

Several asserts are fine when together they check **one** behaviour, for example the fields of one returned record:

```python
def test_new_user_has_default_settings():
    user = create_user("dina")
    assert user.name == "dina"
    assert user.role == "reader"
    assert user.active is True
```

Ask: "if this test fails, will its name tell me what's wrong?" If yes, the size is right.

## Names that explain failures

Name tests after the behaviour, not the function: the name is what you'll read in the failure summary.

| Vague | Clear |
| --- | --- |
| `test_cart` | `test_total_after_removing_item` |
| `test_login_2` | `test_login_fails_with_wrong_password` |
| `test_price` | `test_seventeen_year_old_pays_child_price` |

A useful pattern is **"what, when, then"**: `test_withdraw_more_than_balance_is_refused`. It echoes the **Given / When / Then** style teams use for acceptance criteria: given some situation, when something happens, then expect a result. Long test names are fine; nobody types them.

## Assertions that show useful values

pytest shows the values inside a failed `assert`, but only if you give it something to compare. Compare a vague assertion with an exact one:

```python
def parse_settings(text):
    pairs = [part.split("=") for part in text.split(",")]
    return {key: value for key, value in pairs if key != "b"}   # bug: drops "b"


def test_parse_vague():
    assert parse_settings("a=1,b=2")


def test_parse_exact():
    assert parse_settings("a=1,b=2") == {"a": "1", "b": "2"}
```

```text
$ pytest -q
.F                                                                       [100%]
...
E       AssertionError: assert {'a': '1'} == {'a': '1', 'b': '2'}
E         
E         Omitting 1 identical items, use -vv to show
E         Right contains 1 more item:
E         {'b': '2'}
```

The vague test **passes** even though the function is broken: a dictionary with one item is "truthy". The exact test fails and shows precisely what's missing.

Prefer assertions that compare with a specific expected value, and that keep the interesting values visible:

| Weak | Better | Why |
| --- | --- | --- |
| `assert result` | `assert result == {"a": "1"}` | Checks the actual value, and shows it on failure |
| `assert len(items) > 0` | `assert items == ["pens", "ink"]` | Checks which items, not just that there are some |
| `assert check(x) == True` | `assert check(x) is True` | Standard style; `is True` rejects other truthy values |
| `assert error_message.startswith("Invalid")` | `assert error_message == "Invalid date: 31.02.2026"` | When the full value is known, compare all of it |

## Custom messages

You can add a message after a comma. pytest prints it **together with** its own explanation:

```python
def items_to_reorder(stock, minimum):
    return [name for name, count in stock.items() if 0 < count < minimum]


def test_reorder_list():
    stock = {"pens": 3, "paper": 40, "ink": 0}
    result = items_to_reorder(stock, minimum=5)
    assert "ink" in result, "items that have run out must be reordered"
```

```text
>       assert "ink" in result, "items that have run out must be reordered"
E       AssertionError: items that have run out must be reordered
E       assert 'ink' in ['pens']
```

The message says **why** the expectation exists, the business rule, which the values alone can't. Use messages for that; don't repeat what pytest already shows ("expected 5 but got 4").

## Common mistakes

- **Testing several behaviours in one test.** The first failure hides the rest, and the name can't describe them all.
- **Vague names** like `test_1` or `test_function`.
- **Vague assertions** like `assert result` that pass for broken output.
- **Logic in tests.** Loops and `if` statements in a test can hide mistakes. Prefer parametrize and straightforward asserts.
- **Too rigid.** Three asserts on one returned object can be one behaviour. Use judgement.

## Try it

Split this test and give each part a clear name:

```python
def test_string_tools():
    text = "  Hello World  "
    assert text.strip() == "Hello World"
    assert text.lower() == "  hello world  "
    assert text.split() == ["Hello", "World"]
```

Possible answer:

```python
TEXT = "  Hello World  "


def test_strip_removes_outer_spaces():
    assert TEXT.strip() == "Hello World"


def test_lower_keeps_spaces():
    assert TEXT.lower() == "  hello world  "


def test_split_ignores_extra_spaces():
    assert TEXT.split() == ["Hello", "World"]
```

## Summary

- Check one behaviour per test, so a failure's name says what broke and other checks still run.
- Several asserts are fine when they describe one behaviour.
- Name tests after behaviours: what, when, then.
- Compare with exact expected values; vague assertions can pass for broken code.
- Add a custom message to explain the rule behind an expectation.

## Key terms

- **Behaviour:** One thing the code should do in one situation.
- **Test name:** The function name pytest shows in reports; it should describe the behaviour.
- **Custom assertion message:** Text after the comma in an `assert`, shown when it fails.
- **Given / When / Then:** A way of describing behaviour as a situation, an action and an expected result.
