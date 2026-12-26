---
title: Test reporting and metrics
module: 5
position: 2
minutes: 35
objectives:
  - Produce useful test reports
  - Track suite health metrics
  - Communicate quality to the team
skills: [test-pipeline-quality]
sources:
  - title: "pytest documentation: Creating JUnitXML format files"
    url: https://docs.pytest.org/en/stable/how-to/output.html#creating-junitxml-format-files
  - title: "Allure Report documentation"
    url: https://allurereport.org/docs/
  - title: "DORA: Software delivery performance metrics"
    url: https://dora.dev/guides/dora-metrics-four-keys/
---

## Why this matters

A test run produces thousands of results; people need a few answers: Is it safe to merge? What broke, and where? Is the suite getting slower or flakier? Which areas have no tests? Good reports answer these in seconds, and suite-health metrics tracked over time show whether automation is getting better or quietly rotting. Reporting is also how testers communicate quality to developers, managers and product owners.

## Reports for different readers

- **Developers on a failed build**: which tests failed, the assertion message, logs, screenshots or traces, and whether it's new or known-flaky.
- **The team weekly**: trends in duration, flakiness, failures by area, escaped defects.
- **Stakeholders before a release**: risk coverage of critical journeys, open known issues, results of exploratory testing.

Formats and tools: **JUnit XML** (understood by almost every CI system), HTML reports (pytest-html, Allure, Playwright's HTML report), dashboards built from stored results (Grafana, ReportPortal, CI analytics).

## From raw results to health metrics

The example runs a small suite with pytest's JUnit XML output, parses the report, then analyses a simulated history of 30 CI runs to find flaky tests, slow tests and the overall pass rate:

```python
import subprocess, sys, tempfile, textwrap, random
import xml.etree.ElementTree as ET
proj = tempfile.mkdtemp()
open(f"{proj}/test_suite.py", "w").write(textwrap.dedent('''
    import time, pytest
    def test_login(): assert True
    def test_search(): time.sleep(0.3); assert True
    def test_discount(): assert round(0.1 + 0.2, 2) == 0.3
    def test_refund(): assert 10 - 3 == 8, "refund amount wrong"
    @pytest.mark.skip(reason="feature flag off")
    def test_gift_cards(): pass
'''))
subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", "--junitxml=report.xml"], cwd=proj, capture_output=True)
suite = ET.parse(f"{proj}/report.xml").getroot().find("testsuite")
print({k: suite.get(k) for k in ("tests", "failures", "errors", "skipped")}, f"time {float(suite.get('time')):.2f}s")
for case in suite.iter("testcase"):
    f = case.find("failure")
    if f is not None: print(f"FAILED {case.get('name')}: {f.get('message').splitlines()[0]}")

random.seed(9)                                                     # a month of CI history for a larger suite
tests = {f"test_{n}": (p, d) for n, p, d in [("checkout", 0.0, 12.0), ("search", 0.0, 4.0), ("upload_avatar", 0.12, 7.5),
         ("export_csv", 0.0, 61.0), ("notifications", 0.05, 3.1), ("login", 0.0, 1.2), ("reports_page", 0.0, 22.0)]}
history = {t: [("fail" if random.random() < p else "pass") for _ in range(30)] for t, (p, _) in tests.items()}
history["test_search"][-3:] = ["fail"] * 3                          # a real regression in the last three runs
print("\nsuite health over 30 runs:")
for t, runs in history.items():
    fails = runs.count("fail"); flips = sum(a != b for a, b in zip(runs, runs[1:]))
    kind = "regression (fails consistently since run 28)" if runs[-3:] == ["fail"] * 3 and fails == 3 else \
           "FLAKY (fails intermittently)" if fails and flips >= 2 else "stable"
    print(f"  {t:20} {fails:2d}/30 failed, {flips:2d} flips, {tests[t][1]:5.1f} s  {kind}")
green = sum(all(history[t][i] == "pass" for t in tests) for i in range(30))
print(f"fully green runs: {green}/30; slowest tests: {sorted(tests, key=lambda t: -tests[t][1])[:2]}")
```

```text
{'tests': '5', 'failures': '1', 'errors': '0', 'skipped': '1'} time 0.31s
FAILED test_refund: AssertionError: refund amount wrong

suite health over 30 runs:
  test_checkout         0/30 failed,  0 flips,  12.0 s  stable
  test_search           3/30 failed,  1 flips,   4.0 s  regression (fails consistently since run 28)
  test_upload_avatar    4/30 failed,  7 flips,   7.5 s  FLAKY (fails intermittently)
  test_export_csv       0/30 failed,  0 flips,  61.0 s  stable
  test_notifications    2/30 failed,  3 flips,   3.1 s  FLAKY (fails intermittently)
  test_login            0/30 failed,  0 flips,   1.2 s  stable
  test_reports_page     0/30 failed,  0 flips,  22.0 s  stable
fully green runs: 24/30; slowest tests: ['test_export_csv', 'test_reports_page']
```

The JUnit report gives exact numbers and failure messages that CI systems display directly. The history analysis separates a **regression** (a test that started failing consistently, which needs a fix now) from **flaky** tests (intermittent failures with many pass/fail flips, which need quarantine and root-cause work), and shows the cost of flakiness: only 24 of 30 runs were fully green, and apart from the runs with the real regression, every red run came from flaky tests, failures unrelated to the changes being tested. The slowest tests are candidates for moving to a lower level or a later stage.

## Metrics worth tracking

- Pipeline duration (p50, p90) per stage.
- Flaky failure rate and number of quarantined tests.
- Share of runs fully green; time to fix a broken main branch.
- Escaped defects per release, and which test level should have caught them.
- Risk coverage: critical journeys and high-risk features with automated checks.
- Delivery outcomes (DORA metrics: deployment frequency, lead time, change failure rate, time to restore).

Avoid vanity metrics such as raw test counts or line coverage targets on their own.

## Common mistakes

- **Reports nobody reads** (too long, wrong audience).
- **No history**, so flakiness and slow drift go unnoticed.
- **Failures without context** (no logs, screenshots, traces).
- **Mixing flaky and real failures** in one red signal.
- **Vanity metrics** driving behaviour.

## Try it

Your manager asks "is quality improving?" every month. What three charts would you show, and why?

Possible answer: (1) escaped defects per release by severity, with the test level that should have caught them (shows real outcomes and where to invest); (2) pipeline duration and fully-green-run rate over time (feedback speed and trust in the suite); (3) risk coverage of critical journeys and high-risk features (automated versus not). Optionally change failure rate from DORA metrics. Explain trends in one sentence each.

## Summary

- Reports must serve their readers: failure details for developers, trends for the team, risk views for stakeholders.
- JUnit XML and HTML reports feed CI and dashboards; history reveals flaky tests, regressions and slow tests.
- Track duration, flakiness, green-run rate, escaped defects and risk coverage, not vanity metrics.

## Key terms

- **JUnit XML:** A standard format for test results.
- **Regression:** A test that starts failing consistently after a change.
- **Flip rate:** How often a test alternates between pass and fail.
- **Escaped defect:** A bug found after release.
- **DORA metrics:** Four key measures of software delivery performance.
