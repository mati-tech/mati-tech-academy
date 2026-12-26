---
title: Property-based and data-driven testing
module: 4
position: 1
minutes: 40
objectives:
  - Write data-driven tests
  - Test properties with generated inputs
  - Shrink failing cases
skills: [test-pipeline-quality]
sources:
  - title: "Hypothesis documentation"
    url: https://hypothesis.readthedocs.io/
  - title: "Claessen and Hughes: QuickCheck, a lightweight tool for random testing (2000)"
    url: https://dl.acm.org/doi/10.1145/351240.351266
  - title: "pytest documentation: Parametrizing tests"
    url: https://docs.pytest.org/en/stable/how-to/parametrize.html
---

## Why this matters

Example-based tests check the cases someone thought of. Bugs often hide in the cases nobody thought of: empty input, huge numbers, unusual Unicode, duplicates, a boundary one cent away. **Data-driven tests** run the same check over a table of cases, making it cheap to add more. **Property-based testing** goes further: instead of writing examples, you state a **property** that must hold for all inputs ("the total never goes negative", "decoding an encoded value gives it back") and a tool generates hundreds of random inputs, then **shrinks** any failure to the smallest example. It regularly finds bugs that months of example tests missed.

## Data-driven tests

Parametrised pytest tests (lesson 1.3) can read cases from tables, CSV files or spreadsheets maintained with domain experts (for example tax rules per country). Keep each case independent and named, and include boundaries and invalid inputs.

## Good properties

- **Round trips**: decode(encode(x)) == x; parse(format(x)) == x.
- **Invariants**: totals are never negative; a sorted list has the same elements; balance changes equal the sum of transactions.
- **Oracles**: a new fast implementation agrees with a slow, obviously correct one.
- **Idempotence**: normalising twice equals normalising once.
- **Metamorphic relations**: adding an item never decreases the cart total; doubling all prices doubles the total.

## A small property tester

Libraries such as **Hypothesis** (Python), fast-check (JavaScript) and jqwik (Java) generate inputs and shrink failures. The example implements the core idea in a few lines and tests a discount function with a property: "the discounted total is never negative and never more than the original total". It also states a round-trip property for a price formatter:

```python
import random
def apply_discounts(total, discounts):                        # code under test
    for d in discounts:
        if d["type"] == "percent": total -= total * d["value"] / 100
        elif d["type"] == "fixed": total -= d["value"]
    return round(total, 2)
def gen_case(rng):
    total = round(rng.choice([rng.uniform(0, 500), 0.0, 0.01]), 2)
    discounts = [rng.choice([{"type": "percent", "value": rng.randint(0, 100)}, {"type": "fixed", "value": rng.randint(0, 60)}])
                 for _ in range(rng.randint(0, 4))]
    return total, discounts
def prop(total, discounts):
    result = apply_discounts(total, discounts)
    return 0 <= result <= total
def shrink(total, discounts):                                 # try simpler versions of a failing input
    changed = True
    while changed:
        changed = False
        for i in range(len(discounts)):
            smaller = discounts[:i] + discounts[i + 1:]
            if not prop(total, smaller): discounts, changed = smaller, True; break
        for cand in (0.0, round(total / 2, 2), int(total)):
            if cand != total and not prop(cand, discounts): total, changed = cand, True; break
        for d in discounts:
            for v in (0, d["value"] // 2):
                if v != d["value"]:
                    old = d["value"]; d["value"] = v
                    if prop(total, discounts): d["value"] = old
                    else: changed = True
    return total, discounts
rng = random.Random(42)
for i in range(1000):
    case = gen_case(rng)
    if not prop(*case):
        print(f"property failed on case {i + 1}: total={case[0]}, discounts={case[1]} -> {apply_discounts(*case)}")
        small = shrink(case[0], [dict(d) for d in case[1]])
        print(f"shrunk to: total={small[0]}, discounts={small[1]} -> {apply_discounts(*small)}")
        break
fmt = lambda cents: f"{cents // 100},{cents % 100:02d} EUR"
parse = lambda s: int(s.split()[0].replace(",", ""))
bad = [c for c in (rng.randint(0, 10**7) for _ in range(1000)) if parse(fmt(c)) != c]
print("round trip parse(format(x)) == x over 1000 random amounts:", "holds" if not bad else f"fails, e.g. {bad[0]}")
```

```text
property failed on case 3: total=46.85, discounts=[{'type': 'percent', 'value': 77}, {'type': 'fixed', 'value': 41}, {'type': 'fixed', 'value': 28}, {'type': 'percent', 'value': 0}] -> -58.22
shrunk to: total=0.0, discounts=[{'type': 'fixed', 'value': 1}] -> -1.0
round trip parse(format(x)) == x over 1000 random amounts: holds
```

The generator quickly found a case where fixed discounts larger than the remaining total make the result negative, a bug that example tests with "normal" baskets missed. Shrinking reduced a random, messy failing input to a minimal one that a developer understands at a glance: a small total and one fixed discount bigger than it. The fix (clamp at zero, or reject such discounts) then becomes a permanent regression example. Hypothesis does all of this with far better generators and shrinking, and stores failing examples so they're retried on every run.

## Common mistakes

- **Restating the implementation** as the property (it can't find bugs).
- **Generators that never produce edge cases** (empty lists, zero, extremes).
- **Ignoring shrunk examples** instead of adding them as regression tests.
- **Non-deterministic properties** (depending on time or external services).
- **Too few runs** to find rare cases.

## Try it

Write two properties for a function `merge_carts(a, b)` that combines two shopping carts (dicts of SKU → quantity).

Possible answer: (1) for every SKU, the merged quantity equals a.get(sku, 0) + b.get(sku, 0) (no items lost or invented); (2) merging is commutative, merge(a, b) == merge(b, a), and merging with an empty cart returns the same cart. Generate random carts (including empty carts, zero quantities and shared SKUs) and shrink failures.

## Summary

- Data-driven tests apply one check to a table of cases; property-based tests check rules over generated inputs.
- Good properties include round trips, invariants, oracles, idempotence and metamorphic relations.
- Shrinking turns random failures into minimal examples; keep them as regression tests. Use Hypothesis or similar tools in practice.

## Key terms

- **Data-driven test:** One test logic applied to many data rows.
- **Property-based test:** A test asserting a rule for many generated inputs.
- **Generator:** Code producing random test inputs.
- **Shrinking:** Simplifying a failing input to a minimal one.
- **Metamorphic relation:** A known relationship between outputs for related inputs.
