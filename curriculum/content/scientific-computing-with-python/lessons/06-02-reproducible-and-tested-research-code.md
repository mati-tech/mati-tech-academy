---
title: Reproducible and tested research code
module: 6
position: 2
minutes: 40
objectives:
  - Test numerical code with tolerances
  - Record environments and random seeds
  - Organise data, code and results
skills: [reproducible-scientific-computing]
sources:
  - title: "pytest documentation: pytest.approx"
    url: https://docs.pytest.org/en/stable/reference/reference.html#pytest-approx
  - title: "Wilson et al. (2017): Good enough practices in scientific computing, PLOS Comput Biol"
    url: https://journals.plos.org/ploscompbiol/article?id=10.1371/journal.pcbi.1005510
  - title: "The Turing Way: guide for reproducible research"
    url: https://book.the-turing-way.org/
---

## Why this matters

In 2006 a structural biology group retracted five papers, including ones in *Science*, because a home-made program had flipped two columns of data; years of follow-up work by others rested on wrong structures. Scientific code is often written quickly by one person and never checked. **Tests**, recorded **environments and seeds**, and an organised project turn "it worked on my laptop once" into results others can verify and build on.

## Testing numerical code

Floating-point results can't be compared exactly (lesson 1.3), so tests use tolerances. Good tests for scientific code check:

- **Known exact solutions** (analytic cases, simple limits).
- **Invariants**: conservation of mass or energy, symmetry, positivity.
- **Convergence rates**: halving the step should reduce error by the expected factor.
- **Regression**: today's result for a fixed input matches a stored, reviewed reference.
- **Edge cases**: empty input, zero, NaN, very large values.

A small module with tests, run with pytest:

```python
# file: heatlib.py
import numpy as np

def trapezoid_integral(f, a, b, n):
    """Composite trapezoidal rule with n intervals."""
    if n < 1:
        raise ValueError("n must be at least 1")
    x = np.linspace(a, b, n + 1)
    y = f(x)
    return (b - a) / n * (y[0] / 2 + y[1:-1].sum() + y[-1] / 2)

def cooling(T0, T_env, k, t):
    """Newton's law of cooling, exact solution."""
    return T_env + (T0 - T_env) * np.exp(-k * np.asarray(t))
```

```python
# file: test_heatlib.py
import numpy as np
import pytest
from heatlib import trapezoid_integral, cooling

def test_exact_for_linear_functions():
    assert trapezoid_integral(lambda x: 3 * x + 1, 0, 2, 1) == pytest.approx(8.0)

def test_known_integral_with_tolerance():
    assert trapezoid_integral(np.sin, 0, np.pi, 1000) == pytest.approx(2.0, rel=1e-5)

def test_second_order_convergence():
    errors = [abs(trapezoid_integral(np.exp, 0, 1, n) - (np.e - 1)) for n in (50, 100, 200)]
    rates = [errors[i] / errors[i + 1] for i in range(2)]
    assert rates == pytest.approx([4.0, 4.0], rel=0.01)

def test_cooling_limits():
    assert cooling(90, 20, 0.1, 0) == pytest.approx(90)
    assert cooling(90, 20, 0.1, 1e4) == pytest.approx(20)
    temps = cooling(90, 20, 0.1, np.linspace(0, 50, 11))
    assert np.all(np.diff(temps) < 0)                      # always cooling towards 20

def test_rejects_bad_input():
    with pytest.raises(ValueError):
        trapezoid_integral(np.sin, 0, 1, 0)
```

```text
.....                                                                    [100%]
5 passed in 0.07s
```

`pytest.approx` and `np.testing.assert_allclose(actual, expected, rtol=..., atol=...)` handle tolerances; choose them from what the method can achieve, not by loosening until tests pass. Run tests automatically on every change (continuous integration, for example GitHub Actions).

## Recording what you ran

A result is reproducible only if you can say exactly what produced it. Save metadata next to every result:

```python
import json, hashlib, platform, sys, datetime as dt
import numpy as np, scipy

params = {"alpha": 1e-4, "nx": 201, "dt": 2.0, "t_end": 600, "seed": 2026}
rng = np.random.default_rng(params["seed"])
result = float(rng.normal(25, 0.1, 1000).mean())                    # stand-in for a simulation
data_bytes = b"raw input file contents"                             # in practice: open("data/raw/input.csv", "rb").read()

record = {
    "result": round(result, 6),
    "parameters": params,
    "input_sha256": hashlib.sha256(data_bytes).hexdigest()[:16],
    "code_version": "git commit recorded here (git rev-parse --short HEAD)",
    "environment": {"python": platform.python_version(), "numpy": np.__version__, "scipy": scipy.__version__, "platform": sys.platform},
    "date_utc": dt.datetime(2026, 12, 23, tzinfo=dt.timezone.utc).isoformat(),
}
print(json.dumps(record, indent=2))
```

```text
{
  "result": 25.002107,
  "parameters": {
    "alpha": 0.0001,
    "nx": 201,
    "dt": 2.0,
    "t_end": 600,
    "seed": 2026
  },
  "input_sha256": "00003f25af67e34a",
  "code_version": "git commit recorded here (git rev-parse --short HEAD)",
  "environment": {
    "python": "3.13.18",
    "numpy": "2.5.3",
    "scipy": "1.18.1",
    "platform": "linux"
  },
  "date_utc": "2026-12-23T00:00:00+00:00"
}
```

With parameters, seeds, input checksums, the code commit and package versions recorded, anyone (including you later) can rerun the computation. Workflow tools (Snakemake, Nextflow, Make, DVC) go further by recording how every output was produced from its inputs and rerunning only what changed.

## Organising a project

- **Raw data read-only**; all processing in code; intermediate and final results regenerated by scripts.
- **Functions in modules** with tests; notebooks for exploration and presentation that import those modules and run top to bottom.
- **Environment files** (`environment.yml`, `requirements.txt` or a lock file) and, for complex stacks, containers (Docker, Apptainer on clusters).
- **Version control** for code and documents; **archive** code and data with a DOI (Zenodo, institutional repositories) when publishing.
- **README**: what the project does, how to install, how to reproduce each figure.
- **Licences** for code and data so others may reuse them.

## Common mistakes

- **No tests**, or tests with tolerances loosened until they pass.
- **Unrecorded parameters and seeds.**
- **Notebooks run out of order** as the only record.
- **Results that depend on files on one person's laptop.**
- **"Final_v3_really_final.py"** instead of version control.

## Try it

You're about to submit a thesis chapter whose figures come from a simulation code developed over two years. What would you do to make the results reproducible?

Possible answer: tag the exact code version in Git; write an environment file (or container) with pinned versions; make one script (or a Snakemake workflow) that regenerates every figure and table from raw data and recorded parameters, with seeds fixed; add tests for key functions (known solutions, conservation, convergence) and a regression test for one main result; record input checksums; check that a clean clone on another machine reproduces the figures; archive code and data with a DOI and cite it in the chapter.

## Summary

- Test numerical code with tolerances against exact solutions, invariants, convergence rates, regression references and edge cases; run tests automatically.
- Record parameters, seeds, input checksums, code versions and environments with every result; workflow tools automate provenance.
- Organise projects with read-only raw data, tested modules, clean notebooks, environment files, version control, READMEs, archives and licences.

## Key terms

- **Tolerance-based test:** A test accepting results within a set error.
- **Regression test:** A test checking that results haven't changed unexpectedly.
- **Provenance:** A record of how a result was produced.
- **Checksum:** A hash identifying exact file contents.
- **Continuous integration:** Running tests automatically on every change.
- **Workflow manager:** A tool that runs and tracks multi-step analyses.
