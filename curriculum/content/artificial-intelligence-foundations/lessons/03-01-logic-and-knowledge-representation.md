---
title: Logic and knowledge representation
module: 3
position: 1
minutes: 45
objectives:
  - Represent knowledge in propositional logic
  - Infer with forward chaining and resolution
  - Describe ontologies and knowledge graphs
skills: [ai-search-reasoning]
sources:
  - title: "Russell and Norvig: AIMA, chapters 7–10 (logical agents, first-order logic, knowledge representation)"
    url: https://aima.cs.berkeley.edu/
  - title: "W3C: RDF 1.1 primer"
    url: https://www.w3.org/TR/rdf11-primer/
  - title: "W3C: OWL 2 Web Ontology Language primer"
    url: https://www.w3.org/TR/owl2-primer/
---

## Why this matters

Some knowledge is best written down explicitly: eligibility rules for benefits, tax regulations, safety interlocks, medical guidelines, the fact that every manager is an employee. **Logic** gives such knowledge a precise meaning, and **inference** derives what follows from it, with guarantees: if the rules are right, the conclusions are right, and the system can explain why. Logic underpins rule engines, configuration systems, theorem provers, database queries and knowledge graphs, and it complements learned models that can't explain or guarantee their answers.

## Propositional logic

**Propositions** are statements that are true or false (`Rain`, `WetGround`). Connectives combine them: ¬ (not), ∧ (and), ∨ (or), ⇒ (implies), ⇔ (if and only if). A **knowledge base (KB)** is a set of sentences assumed true. The KB **entails** a sentence α (KB ⊨ α) if α is true in every **model** (assignment of truth values) where the KB is true.

Inference methods:

- **Model checking**: enumerate all models (exponential, but simple and complete).
- **Forward chaining**: for **Horn clauses** (rules like A ∧ B ⇒ C), repeatedly fire rules whose premises are known; efficient and easy to explain.
- **Backward chaining**: start from the question and work back to known facts (Prolog).
- **Resolution**: a complete rule for general sentences, used in theorem provers and SAT solvers.

## Inference in code

The example encodes simplified (fictional) eligibility rules for a student grant, runs forward chaining with an explanation trail, and verifies an entailment by model checking:

```python
from itertools import product
rules = [  # (premises, conclusion): Horn clauses
    ({"enrolled", "full_time"}, "eligible_student"),
    ({"eligible_student", "income_below_limit"}, "means_tested_ok"),
    ({"means_tested_ok", "resident"}, "grant_eligible"),
    ({"grant_eligible", "has_dependants"}, "dependants_supplement"),
    ({"part_time", "enrolled", "income_below_limit"}, "part_time_support"),
]
def forward_chain(facts):
    known, why = set(facts), {f: "given" for f in facts}
    changed = True
    while changed:
        changed = False
        for prem, concl in rules:
            if prem <= known and concl not in known:
                known.add(concl); why[concl] = " AND ".join(sorted(prem)); changed = True
    return known, why
applicant = {"enrolled", "full_time", "income_below_limit", "resident"}
known, why = forward_chain(applicant)
for c in ["eligible_student", "means_tested_ok", "grant_eligible", "dependants_supplement"]:
    print(f"{c:22} {'YES because ' + why[c] if c in known else 'not derived'}")
symbols = sorted({s for p, c in rules for s in p | {c}})
def holds(model, prem, concl): return not all(model[p] for p in prem) or model[concl]
def entails(facts, query):                 # model checking: query true in every model of KB + facts?
    for values in product([False, True], repeat=len(symbols)):
        m = dict(zip(symbols, values))
        if all(m[f] for f in facts) and all(holds(m, p, c) for p, c in rules) and not m[query]: return False
    return True
print(f"\nmodel checking over {2 ** len(symbols):,} models: KB + facts entails grant_eligible? {entails(applicant, 'grant_eligible')}")
print(f"entails dependants_supplement? {entails(applicant, 'dependants_supplement')}  (unknown, so not entailed)")
```

```text
eligible_student       YES because enrolled AND full_time
means_tested_ok        YES because eligible_student AND income_below_limit
grant_eligible         YES because means_tested_ok AND resident
dependants_supplement  not derived

model checking over 2,048 models: KB + facts entails grant_eligible? True
entails dependants_supplement? False  (unknown, so not entailed)
```

Forward chaining derives grant eligibility step by step and can explain each conclusion, which is exactly what applicants and auditors need. Model checking confirms the entailment by brute force over all 2,048 truth assignments of the 11 propositions. The supplement isn't derived because nothing says the applicant has dependants: classical logic doesn't assume unknown facts are false (databases and Prolog often do, under the **closed-world assumption**, a design choice to make deliberately).

## Beyond propositional logic

- **First-order logic** adds objects, relations and quantifiers: ∀x Manager(x) ⇒ Employee(x). More expressive; inference is harder (semi-decidable).
- **Ontologies** (OWL) define classes, properties and their relationships for a domain (medicine's SNOMED CT, product catalogues).
- **Knowledge graphs** store facts as triples (subject, predicate, object), queried with SPARQL or graph databases; search engines and enterprises use them to connect entities.
- **Rule engines and decision tables** implement business rules (Drools, DMN).
- **Neuro-symbolic** systems combine learned perception or language models with symbolic reasoning, and retrieval-augmented LLMs often query knowledge graphs.

## Common mistakes

- **Encoding knowledge inconsistently**, so anything follows from contradictions.
- **Assuming closed-world reasoning** without saying so.
- **Too much expressiveness** where simple rules or tables suffice.
- **Rules hidden in code** rather than maintained as explicit, reviewable knowledge.
- **No explanations** for automated decisions.

## Try it

Write three Horn-clause rules for a library: members with no overdue books can borrow; members can borrow up to 10 books unless they're staff (unlimited); a member with fines over a threshold is blocked. What problem does the third rule cause for forward chaining, and how would you model it?

Possible answer: `member ∧ no_overdue ∧ ¬blocked ⇒ can_borrow` needs negation, which isn't allowed in Horn clauses; model it as `member ∧ no_overdue ∧ fines_ok ⇒ can_borrow` with `fines_below_threshold ⇒ fines_ok`, and limits as `can_borrow ∧ staff ⇒ unlimited_loans`, `can_borrow ∧ ¬staff ⇒ limit_10` (again turned into a positive fact such as `regular_member`). Alternatively use a rule engine or logic programming with negation as failure, accepting closed-world semantics.

## Summary

- Logic represents knowledge precisely; entailment means a conclusion is true in every model of the knowledge base.
- Forward chaining on Horn clauses is efficient and explainable; model checking and resolution are general.
- First-order logic, ontologies, knowledge graphs and rule engines scale these ideas to real domains and combine with learned systems.

## Key terms

- **Knowledge base:** A set of sentences assumed true.
- **Entailment:** A sentence being true in all models of the knowledge base.
- **Horn clause:** A rule with a conjunction of premises and one positive conclusion.
- **Forward chaining:** Deriving new facts by repeatedly applying rules.
- **Knowledge graph:** Facts stored as connected subject–predicate–object triples.
