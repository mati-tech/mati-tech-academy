---
title: Agent loops and planning
module: 4
position: 1
minutes: 30
objectives:
  - Explain the agent loop of think, act and observe
  - Limit steps, cost and risk
  - Decide when a workflow is better than an agent
skills: [llm-application-building]
sources:
  - title: "Anthropic: Building effective agents"
    url: https://www.anthropic.com/engineering/building-effective-agents
  - title: "Yao et al.: ReAct: Synergizing Reasoning and Acting in Language Models"
    url: https://arxiv.org/abs/2210.03629
  - title: "OpenAI: A practical guide to building agents"
    url: https://openai.com/business/guides-and-resources/a-practical-guide-to-building-ai-agents/
---

## Why this matters

An **agent** is an LLM that works towards a goal by repeatedly choosing actions (tool calls), observing results and deciding what to do next, rather than following a fixed path. Agents can handle open-ended tasks like research or multi-step support cases, but they're harder to predict, test and pay for. Knowing when to use one, and how to keep it on a leash, is a key engineering skill.

## Workflows vs agents

| | Workflow | Agent |
| --- | --- | --- |
| Control flow | Written in your code (step 1, 2, 3) | Decided by the model at run time |
| Predictability | High | Lower |
| Good for | Known, repeatable processes | Open-ended tasks where steps vary |
| Examples | Classify → extract → route; summarise → translate | Research a question across sources; fix a bug in a codebase |

Common workflow patterns: **prompt chaining** (output of one step feeds the next), **routing** (classify then send to a specialised prompt or model), **parallelisation** (run sub-tasks at once, combine), **evaluator-optimiser** (one call drafts, another critiques). Start with the simplest thing that works; many "agent" problems are solved by a well-designed workflow.

## The agent loop

1. **Think**: the model reads the goal, history and observations and decides the next action (or finishes).
2. **Act**: it calls a tool.
3. **Observe**: your code runs the tool and adds the result to the context.
4. Repeat until done or a limit is reached.

```python
import json

# Tools the agent may use
INVENTORY = {"VX-200": 3, "VX-300": 0}
def check_stock(model): return {"model": model, "in_stock": INVENTORY.get(model, 0)}
def suggest_alternative(model): return {"alternative": "VX-200"} if model == "VX-300" else {"alternative": None}
TOOLS = {"check_stock": check_stock, "suggest_alternative": suggest_alternative}

class ScriptedPlanner:
    """Fake model that decides the next step from what it has observed so far."""
    def next_action(self, goal, observations):
        if not observations:
            return {"tool": "check_stock", "args": {"model": "VX-300"}, "thought": "Check if VX-300 is available."}
        last = observations[-1]
        if last.get("in_stock") == 0:
            return {"tool": "suggest_alternative", "args": {"model": "VX-300"}, "thought": "Out of stock; find an alternative."}
        if last.get("alternative") and len(observations) == 2:
            return {"tool": "check_stock", "args": {"model": last["alternative"]}, "thought": "Check the alternative's stock."}
        return {"final": f"VX-300 is out of stock, but VX-200 is available ({last['in_stock']} left). Shall I reserve one?"}

def run_agent(goal, planner, max_steps=6, max_tool_calls=4):
    observations, calls = [], 0
    for step in range(1, max_steps + 1):
        action = planner.next_action(goal, observations)
        if "final" in action:
            return action["final"]
        if calls >= max_tool_calls:
            return "Stopping: tool budget used up. Escalating to a human."
        result = TOOLS[action["tool"]](**action["args"])
        calls += 1
        observations.append(result)
        print(f"step {step}: {action['thought']} -> {action['tool']}{action['args']} = {json.dumps(result)}")
    return "Stopping: step limit reached."

print(run_agent("Customer wants a VX-300 bike", ScriptedPlanner()))
```

```text
step 1: Check if VX-300 is available. -> check_stock{'model': 'VX-300'} = {"model": "VX-300", "in_stock": 0}
step 2: Out of stock; find an alternative. -> suggest_alternative{'model': 'VX-300'} = {"alternative": "VX-200"}
step 3: Check the alternative's stock. -> check_stock{'model': 'VX-200'} = {"model": "VX-200", "in_stock": 3}
VX-300 is out of stock, but VX-200 is available (3 left). Shall I reserve one?
```

Note that the agent stops at a question rather than reserving the bike itself: consequential actions need the customer's confirmation.

## Keeping agents safe and affordable

- **Limits**: maximum steps, tool calls, tokens, money and wall-clock time per task.
- **Least privilege**: give only the tools the task needs, with read-only versions where possible, scoped credentials and per-user permissions.
- **Human in the loop** for irreversible or external actions (payments, emails, deletions, publishing).
- **Sandboxing** for code execution and browsing.
- **Observability**: log every thought, tool call, argument, result and cost (lesson 6.2), so you can debug and audit.
- **Stop conditions and escalation**: when stuck or uncertain, hand over to a human with a summary.

## Planning and multi-agent setups

For long tasks, agents can write a plan (a to-do list) first and update it, which keeps them on track. **Orchestrator-worker** designs let a lead model split work among sub-agents with focused contexts, useful for research over many sources, but they multiply cost and complexity. Frameworks (Claude Agent SDK, OpenAI Agents SDK, LangGraph, PydanticAI and others) provide loops, tool handling and tracing; understand the plain loop above before adopting one.

## Common mistakes

- **Building an agent for a fixed process** that a simple workflow handles.
- **No limits**, leading to runaway loops and bills.
- **Too many tools** with overlapping purposes.
- **Letting agents take irreversible actions without confirmation.**

## Try it

For each task, choose workflow or agent and justify: (a) translating product descriptions into three languages; (b) investigating why a customer's payment failed using logs, the payment provider's API and the order database; (c) sorting incoming emails into five categories.

Possible answer: (a) workflow (fixed steps, parallel translation calls with a review step); (b) agent (the steps depend on what each lookup reveals), with read-only tools, step limits and a human handling any refund; (c) workflow (a single classification call, possibly routing to handlers).

## Summary

- Agents loop through think, act and observe; workflows follow code-defined steps.
- Prefer the simplest design; use agents for open-ended tasks.
- Bound agents with limits, least privilege, human confirmation, sandboxing and full logging.

## Key terms

- **Agent:** An LLM that chooses actions in a loop toward a goal.
- **Workflow:** A fixed sequence of LLM and code steps.
- **ReAct:** Reasoning and acting interleaved in a loop.
- **Human in the loop:** People approving key actions.
- **Orchestrator-worker:** A lead agent delegating to sub-agents.
