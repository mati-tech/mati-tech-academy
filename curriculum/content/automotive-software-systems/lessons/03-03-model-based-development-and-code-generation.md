---
title: Model-based development and code generation
module: 3
position: 3
minutes: 45
objectives:
  - Model control software
  - Generate and verify code
  - Apply coding standards such as MISRA C
skills: [automotive-software-development]
sources:
  - title: "MathWorks: Embedded Coder and ISO 26262 (IEC Certification Kit)"
    url: https://www.mathworks.com/products/iec-61508.html
  - title: "MISRA C:2023 guidelines"
    url: https://misra.org.uk/product/misra-c2023/
  - title: "Hayhurst et al.: A practical tutorial on modified condition/decision coverage (NASA, 2001)"
    url: https://ntrs.nasa.gov/citations/20010057789
---

## Why this matters

Much automotive control software (engine, brakes, battery management, driver assistance logic) isn't hand-written: engineers design it as **models** (block diagrams and state machines in tools such as Simulink and Stateflow, ASCET or open alternatives), simulate it against plant models, and **generate C code** automatically. That lets control experts work in their own notation, find design errors early in simulation, and produce consistent code. But generated code still has to be verified: **back-to-back testing** compares model and code on the same inputs, and coverage, coding standards and timing are checked as for hand-written code.

## The model-based workflow

1. **Requirements** (traceable IDs).
2. **Model** the controller (blocks, state machines, data types, fixed-point scaling) and the **plant** (vehicle, motor, battery).
3. **Model-in-the-loop (MIL)** simulation: test the controller model against the plant model and requirements.
4. **Generate code** (with a qualified or verified code generator) for the target, with fixed-point and AUTOSAR interfaces.
5. **Software-in-the-loop (SIL)** and **processor-in-the-loop (PIL)**: run the generated code on a PC or the target processor against the same tests; compare with the model (**back-to-back**).
6. **Coverage** (statement, branch, MC/DC for the highest integrity), **static analysis** (MISRA C), **timing** on the target.

## From model to code and back

The example defines a small controller "model" (a PI controller with an output rate limiter) as data, simulates it in Python, generates C code from the same model, compiles and runs the C code with gcc on the same test vector, and compares the outputs back to back:

```python
import os, subprocess, tempfile
model = {"name": "TorqueCtrl", "kp": 0.6, "ki": 0.05, "out_min": -200.0, "out_max": 200.0, "rate_limit": 15.0}   # Nm, Nm per step
def simulate(m, inputs):
    integ, prev, out = 0.0, 0.0, []
    for sp, meas in inputs:
        err = sp - meas; integ = min(max(integ + m["ki"] * err, m["out_min"]), m["out_max"])
        u = min(max(m["kp"] * err + integ, m["out_min"]), m["out_max"])
        u = min(max(u, prev - m["rate_limit"]), prev + m["rate_limit"]); prev = u; out.append(u)
    return out
def generate_c(m):
    n = m["name"]
    return f"""/* Generated from model {n}. Do not edit by hand. */
#include <stdio.h>
typedef struct {{ float integ; float prev; }} {n}_state_t;
static float {n}_clamp(float x, float lo, float hi) {{ return (x < lo) ? lo : ((x > hi) ? hi : x); }}
static float {n}_step({n}_state_t *s, float sp, float meas) {{
    float err = sp - meas;
    float u;
    s->integ = {n}_clamp(s->integ + {m['ki']}f * err, {m['out_min']}f, {m['out_max']}f);
    u = {n}_clamp({m['kp']}f * err + s->integ, {m['out_min']}f, {m['out_max']}f);
    u = {n}_clamp(u, s->prev - {m['rate_limit']}f, s->prev + {m['rate_limit']}f);
    s->prev = u;
    return u;
}}
int main(void) {{
    {n}_state_t s = {{ 0.0f, 0.0f }};
    float sp, meas;
    while (scanf("%f %f", &sp, &meas) == 2) {{ printf("%.6f\\n", {n}_step(&s, sp, meas)); }}
    return 0;
}}
"""
inputs = [(100.0, 0.0)] * 8 + [(100.0, 60.0)] * 8 + [(-50.0, 80.0)] * 10 + [(0.0, 0.0)] * 6
expected = simulate(model, inputs)
code = generate_c(model)
d = tempfile.mkdtemp(); src, exe = os.path.join(d, "gen.c"), os.path.join(d, "gen")
open(src, "w").write(code)
build = subprocess.run(["gcc", "-std=c99", "-Wall", "-Wextra", "-O2", "-o", exe, src], capture_output=True, text=True)
print("generated", len(code.splitlines()), "lines of C; compiler warnings:", build.stderr.strip() or "none")
run = subprocess.run([exe], input="\n".join(f"{a} {b}" for a, b in inputs), capture_output=True, text=True)
actual = [float(x) for x in run.stdout.split()]
diffs = [abs(a - b) for a, b in zip(expected, actual)]
print("first outputs model:", [round(x, 2) for x in expected[:6]])
print("first outputs code: ", [round(x, 2) for x in actual[:6]])
print(f"back-to-back: {len(actual)} steps, max difference {max(diffs):.2e} (float32 in C vs float64 in the model)")
print("PASS" if max(diffs) < 1e-3 else "FAIL", "with tolerance 1e-3")
```

```text
generated 19 lines of C; compiler warnings: none
first outputs model: [15.0, 30.0, 45.0, 60.0, 75.0, 90.0]
first outputs code:  [15.0, 30.0, 45.0, 60.0, 75.0, 90.0]
back-to-back: 32 steps, max difference 0.00e+00 (float32 in C vs float64 in the model)
PASS with tolerance 1e-3
```

The generated C compiles without warnings and matches the model on every step; here the difference is exactly zero because this test's values happen to be exactly representable in single precision. In general, single-precision floats in the code and double precision in the model differ slightly, which is why back-to-back tests compare with a tolerance (and why fixed-point code is compared against a bit-true fixed-point simulation). The rate limiter is visible in the first outputs: the torque request rises by at most 15 Nm per step. In industrial projects the same back-to-back comparison runs for thousands of test vectors on SIL and PIL, with coverage measured on both model and code.

## MISRA C and coverage

- **MISRA C** restricts C to a safer subset: no undefined behaviour, explicit types and casts, limited pointer use, no dynamic memory, single exit points in some styles, and documented deviations. Static analysers check compliance; generated code must comply too (or deviations must be justified).
- **MC/DC (modified condition/decision coverage)**: every condition in a decision must be shown to independently affect the outcome. ISO 26262 highly recommends MC/DC for ASIL D software unit testing.

## Common mistakes

- **Editing generated code by hand**, breaking the model-code link.
- **No back-to-back testing**, trusting the generator blindly.
- **Floating point in the model, fixed point in the code** without verifying scaling.
- **Models without requirements traceability.**
- **Coverage measured only at model level.**

## Try it

The model and generated fixed-point code disagree by up to 2% at high torques after a change to scaling. How do you investigate?

Possible answer: run back-to-back tests across the full input range and log intermediate signals in both; check the fixed-point scaling (word length, slope, offset) of each signal for overflow or saturation at high values and for precision loss in multiplications; compare with a model simulation in fixed-point mode (bit-true), which should match the code exactly; adjust scaling or word lengths, re-run the tests and coverage, and record the change against the requirement.

## Summary

- Model-based development designs and simulates controllers as models, then generates code.
- Generated code is verified with SIL/PIL back-to-back testing, coverage (MC/DC for high integrity) and static analysis.
- MISRA C, traceability and bit-true fixed-point checks keep generated code safe and consistent with its model.

## Key terms

- **Model-based development:** Designing software as executable models from which code is generated.
- **MIL / SIL / PIL:** Model-, software- and processor-in-the-loop testing.
- **Back-to-back testing:** Comparing outputs of model and code for the same inputs.
- **MISRA C:** Guidelines for safer use of C in critical systems.
- **MC/DC:** Modified condition/decision coverage.
