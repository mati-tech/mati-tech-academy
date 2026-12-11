---
title: Running the tests you need
module: 4
position: 2
minutes: 20
objectives:
  - Run a single file, class or test using node IDs
  - Select tests by name with -k expressions
  - Re-run only the last failures and stop at the first failure
  - Control output with -q and -v, and list tests with --collect-only
skills: [pytest-automation]
sources:
  - title: "pytest: How to invoke pytest"
    url: https://docs.pytest.org/en/stable/how-to/usage.html
  - title: "pytest: How to re-run failed tests and maintain state between test runs"
    url: https://docs.pytest.org/en/stable/how-to/cache.html
---

## Why this matters

A real project can have hundreds or thousands of tests. When you're fixing one bug, you don't want to wait for all of them after every small change. pytest lets you run exactly the tests you care about, then the full suite before you commit.

## The example project

Two files. One test is wrong on purpose.

`test_math.py`:

```python
def test_add():
    assert 1 + 1 == 2


def test_subtract():
    assert 3 - 1 == 2


def test_multiply():
    assert 2 * 3 == 7
```

`test_login.py`:

```python
def test_login_ok():
    assert True


def test_login_wrong_password():
    assert True


def test_admin_login():
    assert True
```

```text
$ pytest -q
.....F                                                                   [100%]
...
FAILED test_math.py::test_multiply - assert (2 * 3) == 7
1 failed, 5 passed in 0.01s
```

## Quiet and verbose output

- **`-q`** (quiet): dots, failures and the summary, without the header. Good for everyday runs.
- **`-v`** (verbose): one line per test with its full name and result. Good when you want to see what ran.

You can combine either with all the options below.

## Selecting by node ID

Every test has a **node ID**: the file path, then `::` and the test name, with a class in between if there is one. You've seen them in failure summaries. Pass one to run just that test:

```text
$ pytest -q test_math.py::test_add
.                                                                        [100%]
1 passed in 0.00s
```

| To run | Command |
| --- | --- |
| One file | `pytest test_math.py` |
| One folder | `pytest tests/` |
| One test function | `pytest test_math.py::test_add` |
| One test class | `pytest test_user.py::TestUsername` |
| One method in a class | `pytest test_user.py::TestUsername::test_valid` |
| One parametrized case | `pytest "test_add.py::test_add[1-2-3]"` |

Put node IDs with square brackets in quotes, because some shells treat brackets as special characters.

## Selecting by name with -k

`-k` runs tests whose names match an expression. Matching is by substring and **case-insensitive**, and you can combine words with `and`, `or` and `not`:

```text
$ pytest -v -k "login and not admin"
...
collecting ... collected 6 items / 4 deselected / 2 selected

test_login.py::test_login_ok PASSED                                      [ 50%]
test_login.py::test_login_wrong_password PASSED                          [100%]

======================= 2 passed, 4 deselected in 0.01s ========================
```

```text
$ pytest -q -k LOGIN
...                                                                      [100%]
3 passed, 3 deselected in 0.01s
```

`-k` also matches file and class names, so `-k TestUsername` selects every test in that class. Quote the expression whenever it contains spaces.

## Re-run failures with --lf

pytest remembers which tests failed in the last run (in a `.pytest_cache` folder; add it to `.gitignore`). **`--lf`** (`--last-failed`) runs only those:

```text
$ pytest -q --lf
F                                                                        [100%]
...
FAILED test_math.py::test_multiply - assert (2 * 3) == 7
1 failed in 0.01s
```

A typical bug-fixing loop: run everything once, then `pytest --lf` repeatedly while you fix, then everything again to make sure you didn't break anything else. A related option, **`--ff`** (`--failed-first`), runs the last failures first and then all the rest.

## Stop at the first failure with -x

When many tests fail for one cause, the output gets long. **`-x`** stops after the first failure:

```text
$ pytest -q -x test_math.py
..F
...
!!!!!!!!!!!!!!!!!!!!!!!!!! stopping after 1 failures !!!!!!!!!!!!!!!!!!!!!!!!!!!
1 failed, 2 passed in 0.01s
```

`--maxfail=3` stops after three failures instead.

## See what would run with --collect-only

`--collect-only` lists the tests pytest found, without running them. It's the quickest way to check naming problems (lesson 4.1) or what a `-k` expression selects:

```text
$ pytest --collect-only -q
test_login.py::test_login_ok
test_login.py::test_login_wrong_password
test_login.py::test_admin_login
test_math.py::test_add
test_math.py::test_subtract
test_math.py::test_multiply

6 tests collected in 0.00s
```

## Other useful options

| Option | What it does |
| --- | --- |
| `-s` | Shows `print()` output while tests run (pytest normally captures it) |
| `-l` | Shows local variables in tracebacks |
| `--durations=5` | Lists the five slowest tests |
| `pytest -h` | Lists every option |

## Common mistakes

- **Using `.` or `/` instead of `::`** between file and test: `test_math.py.test_add` doesn't work.
- **Forgetting quotes** around `-k` expressions with spaces: `pytest -k login and not admin` passes the extra words as file names.
- **Only ever running a subset.** Selecting tests is for speed while working. Run the whole suite before you commit; that's also what CI does (lesson 6.1).
- **Committing `.pytest_cache`.** It's local state; add it to `.gitignore`.

## Try it

Write the command for each:

1. Run only the tests with "invoice" in their name, quietly.
2. Run the `TestPassword` class in `tests/test_user.py`, verbosely.
3. Re-run only what failed last time, stopping at the first failure.

Possible answers:

1. `pytest -q -k invoice`
2. `pytest -v tests/test_user.py::TestPassword`
3. `pytest --lf -x`

## Summary

- `-q` for compact output, `-v` for one line per test.
- Node IDs (`file::Class::test`) select files, classes, tests and parametrized cases.
- `-k "expression"` selects by name, case-insensitively, with `and`, `or`, `not`.
- `--lf` re-runs last failures, `-x` stops at the first failure, `--collect-only` lists what would run.
- Run the full suite before committing.

## Key terms

- **Node ID:** The unique name of a test, such as `test_user.py::TestUsername::test_valid`.
- **Keyword expression (-k):** A filter on test names using words and `and`, `or`, `not`.
- **Deselected:** Tests that were collected but not run because of a filter.
- **Cache (`.pytest_cache`):** Where pytest stores information between runs, such as the last failures.
