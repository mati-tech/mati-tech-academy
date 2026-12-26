---
title: Final check
module: 6
position: 3
minutes: 40
objectives:
  - Review the main ideas of the whole course
  - Plan an AI project
  - Show the course outcomes in a final quiz
skills: [ai-search-reasoning, ai-learning-methods, ai-evaluation-responsible-use]
sources:
  - title: "Russell and Norvig: Artificial Intelligence, A Modern Approach (4th edition)"
    url: https://aima.cs.berkeley.edu/
  - title: "Sutton and Barto: Reinforcement Learning, An Introduction (2nd edition)"
    url: https://incompleteideas.net/book/the-book-2nd.html
  - title: "NIST AI Risk Management Framework"
    url: https://www.nist.gov/itl/ai-risk-management-framework
---

## Why this matters

You've worked through the core ideas of artificial intelligence with running code: agents and environments, uninformed and informed search, games, constraint satisfaction, logic, probability and Bayesian networks, machine learning, neural networks, reinforcement learning, large language models, evaluation, fairness and governance, and how to combine and choose techniques. This lesson ties them into a project plan and ends with the final quiz.

## The course in one page

| Module | Key ideas |
|---|---|
| 1. Foundations | AI as rational agents; rules versus learning; PEAS and environment types; search problems, BFS, DFS and uniform-cost search |
| 2. Search and planning | Heuristics, A* and admissibility; minimax, alpha-beta and MCTS; CSPs with MRV, forward checking and soft constraints |
| 3. Knowledge and reasoning | Entailment, forward chaining and model checking; Bayes' rule and base rates; Bayesian networks and explaining away |
| 4. Learning | Train/validation/test, baselines and overfitting; neurons, backpropagation and architectures; MDPs, value iteration and Q-learning |
| 5. Modern AI | Tokens, attention and next-token prediction; metrics, leakage and uncertainty; fairness trade-offs, NIST AI RMF and the EU AI Act |
| 6. Practice | Combining search, constraints and learning for routing; choosing techniques by problem, data, cost and risk |

## Worked example: a project plan

**Situation:** a regional hospital wants to reduce missed outpatient appointments (about 12% no-shows) without overbooking that makes clinics overrun.

1. **Problem and PEAS**: performance = attended appointments and clinic time used well, without increasing waiting or inequity; environment = patients, clinics, schedules; actions = reminders, offering reschedules, controlled overbooking; sensors = appointment history, reminders' responses.
2. **Techniques**: a supervised model predicts no-show probability from appointment features (with care about proxies for deprivation); a constraint optimiser decides limited overbooking per clinic session given predicted attendance and clinic capacity; rules ensure vulnerable patients get a phone call rather than being overbooked around.
3. **Data and evaluation**: two years of history, time-based split, baseline = current reminders; metrics = AUC and calibration of the model, attendance rate, clinic overrun minutes; subgroup analysis by age, area and language.
4. **Risks and governance**: fairness (people from deprived areas shouldn't get worse access), privacy (minimum data, hospital's data protection officer), transparency (staff can see why a reminder was escalated), human override; impact assessment and a model card.
5. **Pilot**: randomised by clinic for eight weeks; measure outcomes and side effects; review with patient representatives.

## Common mistakes

- **Starting with a technique** rather than the problem and its constraints.
- **No baseline or randomised comparison.**
- **Optimising a metric** that ignores fairness or side effects.
- **Ignoring calibration** when probabilities drive decisions.
- **No plan for monitoring** after launch.

## Try it

In six lines, plan an AI project to help a university's IT help desk handle tickets faster.

Possible answer: (1) goal: reduce time to resolution and misrouted tickets, measured against last term; (2) a text classifier routes tickets to teams (50,000 labelled past tickets), with a learning curve to check data needs; (3) retrieval plus an LLM drafts suggested answers from the knowledge base for agents to review (human in the loop, citations); (4) rules handle urgent cases (security incidents go straight to the security team); (5) evaluation: routing accuracy per team and macro-averaged, agent acceptance rate of drafts, resolution time, user satisfaction, with a pilot on one team first; (6) risks: privacy of ticket contents with the LLM provider, hallucinated answers, prompt injection in tickets; mitigations documented and monitored.

## Where to go next

- Courses here: Machine Learning Foundations, Deep Learning, Natural Language Processing, Computer Vision, Building Applications with Large Language Models, Mathematics for Machine Learning.
- Practice: implement algorithms from the AIMA code repository; try Gymnasium environments for RL; take part in a Kaggle competition with a proper validation strategy; write a model card for a model you build.
- Reading: *Artificial Intelligence, A Modern Approach* (Russell and Norvig), *Reinforcement Learning* (Sutton and Barto), *Fairness and Machine Learning* (Barocas, Hardt, Narayanan), the NIST AI RMF.

## Summary

- AI is a toolbox: search, constraints, logic, probability, learning, reinforcement learning and language models, each suited to different problem shapes.
- Sound evaluation (baselines, proper splits, the right metrics, uncertainty) separates real capability from hype.
- Responsible AI (fairness, safety, privacy, transparency, governance) is part of building any AI system that affects people.

## Key terms

- **Rational agent:** An agent acting to maximise expected performance.
- **Hybrid AI system:** A system combining several AI techniques.
- **Calibration:** Predicted probabilities matching observed frequencies.
- **Randomised pilot:** A trial assigning conditions randomly to measure causal effects.
- **Human in the loop:** People reviewing or approving AI outputs.
