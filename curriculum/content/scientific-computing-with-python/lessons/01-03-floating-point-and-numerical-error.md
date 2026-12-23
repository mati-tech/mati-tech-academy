---
title: Floating point and numerical error
module: 1
position: 3
minutes: 40
objectives:
  - Explain floating-point representation
  - Recognise rounding, cancellation and overflow
  - Choose tolerances and stable formulas
skills: [numerical-python, numerical-methods]
sources:
  - title: "Goldberg (1991): What every computer scientist should know about floating-point arithmetic"
    url: https://docs.oracle.com/cd/E19957-01/806-3568/ncg_goldberg.html
  - title: "Python docs: floating point arithmetic, issues and limitations"
    url: https://docs.python.org/3/tutorial/floatingpoint.html
  - title: "Higham: Accuracy and Stability of Numerical Algorithms (SIAM)"
    url: https://epubs.siam.org/doi/book/10.1137/1.9780898718027
---

## Why this matters

Computers store real numbers with finite precision, so almost every calculation is slightly wrong. Usually the error is negligible; sometimes it destroys the answer. A Patriot missile battery in 1991 failed to intercept a Scud missile partly because time was accumulated in steps of 0.1 seconds, which can't be represented exactly in binary; after 100 hours the clock was off by about a third of a second. Knowing where numerical error comes from lets you write code whose answers you can trust.

## How floats are stored

A 64-bit IEEE 754 **double** has 1 sign bit, 11 exponent bits and 52 fraction bits: about **15–17 significant decimal digits**, a range from about 10⁻³⁰⁸ to 10³⁰⁸, plus special values `inf`, `-inf` and `nan`. The spacing between neighbouring floats grows with magnitude; the relative spacing is **machine epsilon**, about 2.2 × 10⁻¹⁶.

```python
import numpy as np

print("0.1 + 0.2 == 0.3:", 0.1 + 0.2 == 0.3, "| actual:", repr(0.1 + 0.2))
print("0.1 is stored as:", f"{0.1:.20f}")
print("machine epsilon (float64):", np.finfo(np.float64).eps, "| float32:", np.finfo(np.float32).eps)
print("1 + eps/2 == 1:", 1.0 + np.finfo(float).eps / 2 == 1.0)
print("spacing near 1:", np.spacing(1.0), "| near 1e16:", np.spacing(1e16))
print("1e16 + 1 - 1e16 =", 1e16 + 1 - 1e16)
print("largest float64:", np.finfo(np.float64).max, "| overflow:", np.float64(1e308) * 10)
print("nan comparisons: nan == nan is", np.nan == np.nan, "| use np.isnan:", np.isnan(np.nan))
```

```text
0.1 + 0.2 == 0.3: False | actual: 0.30000000000000004
0.1 is stored as: 0.10000000000000000555
machine epsilon (float64): 2.220446049250313e-16 | float32: 1.1920929e-07
1 + eps/2 == 1: True
spacing near 1: 2.220446049250313e-16 | near 1e16: 2.0
1e16 + 1 - 1e16 = 0.0
largest float64: 1.7976931348623157e+308 | overflow: inf
nan comparisons: nan == nan is False | use np.isnan: True
```

So never compare floats with `==`; use a **tolerance**: `np.isclose(a, b, rtol=1e-9, atol=1e-12)` or `math.isclose`. Choose `rtol` for relative error and `atol` for values near zero.

## Accumulated rounding

Adding many small numbers accumulates error, and the order matters:

```python
import math
import numpy as np

steps = 360_000                          # 100 hours of 0.1 s ticks, as in the Patriot clock
t = 0.0
for _ in range(steps):
    t += 0.1
print(f"accumulated by repeated addition: {t:.10f} s (error {t - 36000:.2e} s)")
print(f"computed as steps * 0.1:          {steps * 0.1:.10f} s")
print(f"math.fsum (exactly rounded sum):  {math.fsum([0.1] * steps):.10f} s")
print(f"np.sum (pairwise summation):      {np.sum(np.full(steps, 0.1)):.10f} s")
t32 = np.float32(0)
for _ in range(steps):
    t32 += np.float32(0.1)
print(f"float32 repeated addition:        {float(t32):.4f} s (error {float(t32) - 36000:.1f} s)")
```

```text
accumulated by repeated addition: 35999.9999997566 s (error -2.43e-07 s)
computed as steps * 0.1:          36000.0000000000 s
math.fsum (exactly rounded sum):  36000.0000000000 s
np.sum (pairwise summation):      36000.0000000000 s
float32 repeated addition:        35958.3477 s (error -41.7 s)
```

The Patriot system used a 24-bit fixed-point register, so its error was much larger than double precision's, but the lesson holds: compute time as `count × step` instead of accumulating, use compensated or pairwise summation for long sums (NumPy's `sum` uses pairwise summation), and don't use single precision without checking the error budget.

## Catastrophic cancellation

Subtracting two nearly equal numbers wipes out the significant digits they share. A classic case is the quadratic formula when b² ≫ 4ac:

```python
import numpy as np

a, b, c = 1.0, 1e8, 1.0                                  # roots ≈ -1e8 and -1e-8
naive_small = (-b + np.sqrt(b * b - 4 * a * c)) / (2 * a)
q = -0.5 * (b + np.sign(b) * np.sqrt(b * b - 4 * a * c))
stable_small = c / q                                     # Vieta: x1 * x2 = c / a
print(f"naive small root:  {naive_small:.16e}")
print(f"stable small root: {stable_small:.16e}")
print(f"relative error of naive formula: {abs(naive_small - stable_small) / abs(stable_small):.1%}")

x = 1e-10                                                # another example: e^x - 1 for small x
print(f"np.exp(x) - 1 = {np.exp(x) - 1:.16e}   np.expm1(x) = {np.expm1(x):.16e}")
print(f"np.log(1 + 1e-17) = {np.log(1 + 1e-17)}   np.log1p(1e-17) = {np.log1p(1e-17)}")
```

```text
naive small root:  -7.4505805969238281e-09
stable small root: -1.0000000000000000e-08
relative error of naive formula: 25.5%
np.exp(x) - 1 = 1.0000000827403710e-10   np.expm1(x) = 1.0000000000500000e-10
np.log(1 + 1e-17) = 0.0   np.log1p(1e-17) = 1e-17
```

Rearranging the formula fixes it. Libraries provide stable versions of common expressions: `expm1`, `log1p`, `hypot`, `logsumexp` (in `scipy.special`) for adding probabilities in log space, and stable variance algorithms instead of `E[x²] − E[x]²`.

## Conditioning and stability

- A problem is **ill-conditioned** if small changes in input cause large changes in the answer, whatever the algorithm (lesson 2.1 measures this with the condition number). Rule of thumb: you lose about log₁₀(condition number) digits.
- An algorithm is **unstable** if it amplifies rounding errors more than the problem requires (the naive quadratic formula above). Use stable algorithms from libraries rather than textbook formulas.
- **Truncation error** comes from approximating a mathematical process (a derivative by a difference, an integral by a sum); it trades off against rounding error (lesson 3.2).

## Common mistakes

- **Comparing floats with `==`.**
- **Accumulating time or positions by repeated addition** over millions of steps.
- **Subtracting nearly equal numbers** without noticing.
- **Using float32** for accumulation or ill-conditioned problems without checking.
- **Ignoring NaN propagation** (one NaN makes a whole sum NaN; check with `np.isnan`).

## Try it

You compute the variance of measurements around 1,000,000 with small spread (values like 1,000,000.1, 1,000,000.3) using `mean(x**2) - mean(x)**2` and sometimes get negative results. Why, and what's the fix?

Possible answer: catastrophic cancellation: `mean(x**2)` and `mean(x)**2` are both about 10¹² and nearly equal, so their difference (about 0.01) has lost most significant digits and rounding can make it negative. Use a stable method: `np.var(x)` (which subtracts the mean first: `mean((x - mean(x))**2)`), or shift the data by a constant (subtract 1,000,000) before computing; for streaming data use Welford's algorithm.

## Summary

- Doubles carry about 16 significant digits, with machine epsilon about 2.2e-16, special values inf and nan, and spacing that grows with magnitude; compare with tolerances.
- Rounding accumulates (compute from counts, use pairwise or compensated sums); cancellation destroys digits (rearrange formulas, use expm1, log1p, logsumexp).
- Distinguish ill-conditioned problems from unstable algorithms, and balance truncation against rounding error.

## Key terms

- **IEEE 754:** The standard for floating-point arithmetic.
- **Machine epsilon:** The relative gap between 1 and the next float.
- **Rounding error:** Error from representing numbers with finite precision.
- **Catastrophic cancellation:** Loss of significant digits when subtracting nearly equal numbers.
- **Condition number:** How sensitive a problem's answer is to input changes.
- **Numerical stability:** An algorithm's resistance to amplifying rounding errors.
