---
title: Mutation testing
module: 4
position: 2
minutes: 40
objectives:
  - Measure test suite strength with mutants
  - Interpret mutation scores
  - Use mutation testing selectively
skills: [test-pipeline-quality]
sources:
  - title: "mutmut: mutation testing for Python"
    url: https://mutmut.readthedocs.io/
  - title: "PIT mutation testing (Java)"
    url: https://pitest.org/
  - title: "Petrović and Ivanković: State of mutation testing at Google (ICSE SEIP 2018)"
    url: https://research.google/pubs/state-of-mutation-testing-at-google/
---

## Why this matters

Code coverage tells you which lines ran during tests, not whether the tests would notice if those lines were wrong. A test that calls a function and asserts nothing gives 100% coverage and zero protection. **Mutation testing** measures what coverage can't: it makes small deliberate bugs (**mutants**) in the code, such as changing `>=` to `>` or `+` to `-`, and runs the tests against each. If a test fails, the mutant is **killed**; if all tests still pass, the mutant **survived**, revealing a behaviour no test checks. Google has used mutation testing in code review to point developers at weakly tested changes.

## How it works

1. Parse the code and apply **mutation operators**: arithmetic (`+` ↔ `-`), comparisons (`<` ↔ `<=`), boolean (`and` ↔ `or`, `True` ↔ `False`), constants (`0` ↔ `1`), removing calls, returning `None`.
2. Run the test suite against each mutant (only tests covering the mutated line, for speed).
3. **Mutation score** = killed / (total − equivalent mutants). **Equivalent mutants** behave identically to the original (for example changing a value nobody reads) and can't be killed; they need human judgement.

Tools: mutmut and cosmic-ray (Python), PIT (Java), Stryker (JavaScript, C#, Scala).

## A mutation run

The example mutates a shipping function with simple AST operators and runs two test suites against every mutant: a "coverage-only" suite that executes all lines but checks little, and a suite with boundary assertions:

```python
import ast, copy
source = '''
def shipping(total, express):
    if total >= 50:
        cost = 0
    else:
        cost = 5
    if express:
        cost = cost + 10
    return cost
'''
class Mutator(ast.NodeTransformer):
    SWAPS = {ast.GtE: ast.Gt, ast.Gt: ast.GtE, ast.Add: ast.Sub, ast.Sub: ast.Add}
    def __init__(self, target): self.target, self.count, self.desc = target, -1, None
    def _maybe(self, node, new, desc):
        self.count += 1
        if self.count == self.target: self.desc = desc; return new
        return node
    def visit_Compare(self, node):
        op = type(node.ops[0])
        if op in self.SWAPS: node = self._maybe(node, ast.Compare(node.left, [self.SWAPS[op]()], node.comparators), f"line {node.lineno}: {op.__name__} -> {self.SWAPS[op].__name__}")
        return self.generic_visit(node)
    def visit_BinOp(self, node):
        op = type(node.op)
        if op in self.SWAPS: node = self._maybe(node, ast.BinOp(node.left, self.SWAPS[op](), node.right), f"line {node.lineno}: {op.__name__} -> {self.SWAPS[op].__name__}")
        return self.generic_visit(node)
    def visit_Constant(self, node):
        if isinstance(node.value, int) and not isinstance(node.value, bool):
            return self._maybe(node, ast.Constant(node.value + 1), f"line {node.lineno}: constant {node.value} -> {node.value + 1}")
        return node
def mutants():
    i = 0
    while True:
        m = Mutator(i); tree = m.visit(copy.deepcopy(ast.parse(source)))
        if m.desc is None: return
        ns = {}; exec(compile(ast.fix_missing_locations(tree), "<mutant>", "exec"), ns); yield m.desc, ns["shipping"]; i += 1
def weak_suite(f):                                            # runs every line, checks almost nothing
    f(100, False); f(10, True); assert f(10, False) is not None
def strong_suite(f):
    assert f(49.99, False) == 5 and f(50, False) == 0 and f(100, False) == 0
    assert f(10, True) == 15 and f(60, True) == 10
for name, suite in [("coverage-only suite", weak_suite), ("boundary suite", strong_suite)]:
    survived, total = [], 0
    for desc, f in mutants():
        total += 1
        try: suite(f); survived.append(desc)
        except AssertionError: pass
    print(f"{name}: killed {total - len(survived)}/{total} mutants, score {(total - len(survived)) / total:.0%}")
    for s in survived: print("   survived:", s)
```

```text
coverage-only suite: killed 0/6 mutants, score 0%
   survived: line 3: GtE -> Gt
   survived: line 3: constant 50 -> 51
   survived: line 4: constant 0 -> 1
   survived: line 6: constant 5 -> 6
   survived: line 8: Add -> Sub
   survived: line 8: constant 10 -> 11
boundary suite: killed 6/6 mutants, score 100%
```

Both suites execute every line (100% line coverage), but the coverage-only suite kills none of the mutants: it would let any of these bugs through. The boundary suite kills them all, including `>=` becoming `>`, which is only caught by testing exactly 50. Each surviving mutant is a concrete hint: "nothing checks what happens at exactly 50" or "nothing checks the express surcharge amount".

## Using it selectively

Mutation testing is expensive (the suite runs once per mutant). Use it on the most important modules (pricing, permissions, money calculations), on changed lines in pull requests (as Google does), or in nightly jobs; review surviving mutants rather than chasing 100% scores, and mark equivalent mutants.

## Common mistakes

- **Trusting line coverage** as a measure of test quality.
- **Running mutation tests on everything, every commit.**
- **Chasing a 100% score**, including equivalent mutants.
- **Killing mutants with brittle assertions** on implementation details.
- **Ignoring surviving mutants** reports.

## Try it

A surviving mutant changes `if user.is_admin or user.id == owner_id:` to `if user.is_admin and user.id == owner_id:` in a permissions check. What does that tell you, and which test do you add?

Possible answer: no test checks the case where exactly one condition is true: an admin who isn't the owner, or the owner who isn't an admin, both of whom should be allowed. Add tests for both (admin editing someone else's resource succeeds; owner without admin rights succeeds), and a test that a non-admin, non-owner is denied; this kills the mutant and documents the rule.

## Summary

- Mutation testing injects small bugs and checks whether tests catch them, measuring test strength beyond coverage.
- Surviving mutants point to unchecked behaviour; equivalent mutants need judgement.
- Apply it selectively to critical code and changed lines; use tools such as mutmut, PIT or Stryker.

## Key terms

- **Mutant:** A version of the code with a small deliberate change.
- **Killed / survived:** A mutant detected / not detected by the tests.
- **Mutation score:** The share of non-equivalent mutants killed.
- **Mutation operator:** A rule for creating mutants.
- **Equivalent mutant:** A mutant that behaves the same as the original.
