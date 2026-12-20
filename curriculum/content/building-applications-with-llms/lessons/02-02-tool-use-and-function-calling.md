---
title: Tool use and function calling
module: 2
position: 2
minutes: 30
objectives:
  - Describe tools with names, descriptions and JSON schemas
  - Run the tool-call loop safely
  - Design tools that models use well
skills: [llm-application-building]
sources:
  - title: "Anthropic: Tool use overview"
    url: https://docs.claude.com/en/docs/agents-and-tools/tool-use/overview
  - title: "OpenAI: Function calling"
    url: https://platform.openai.com/docs/guides/function-calling
  - title: "Google: Function calling with the Gemini API"
    url: https://ai.google.dev/gemini-api/docs/function-calling
---

## Why this matters

On its own a model can only write text. With **tools** it can look up an order, check stock, query a database, book an appointment or call another API. Tool use turns a chatbot into a useful assistant, and it's the foundation of agents. It's also where mistakes have real consequences, so the loop must be safe.

## How tool use works

1. You send the conversation **plus tool definitions**: name, description and an input JSON schema.
2. The model decides whether to answer directly or to **request a tool call** with arguments (stop reason `tool_use`).
3. **Your code** runs the tool (the model never executes anything itself) and sends the **result** back.
4. The model uses the result to answer or to call another tool. Repeat until it gives a final answer.

A tool definition (Anthropic format; others are similar):

```text
{
  "name": "get_order_status",
  "description": "Look up the delivery status of a customer's order by order number. Use when the customer asks where their order is.",
  "input_schema": {
    "type": "object",
    "properties": {"order_id": {"type": "string", "description": "Order number like 4821"}},
    "required": ["order_id"]
  }
}
```

## The loop, runnable with a scripted fake model

```python
import json

ORDERS = {"4821": {"status": "shipped", "carrier": "CDEK", "eta": "2026-12-22"}}

def get_order_status(order_id: str) -> dict:
    order = ORDERS.get(order_id)
    return order if order else {"error": f"order {order_id} not found"}

TOOLS = {"get_order_status": get_order_status}
ALLOWED = set(TOOLS)                                # allow-list: only known tools run

class ScriptedModel:
    """Fake model: first asks for a tool, then answers using the tool result."""
    def __init__(self):
        self.turn = 0
    def respond(self, messages, tools):
        self.turn += 1
        if self.turn == 1:
            return {"stop_reason": "tool_use",
                    "tool_call": {"id": "call_1", "name": "get_order_status", "input": {"order_id": "4821"}}}
        result = json.loads(messages[-1]["content"])
        return {"stop_reason": "end_turn",
                "text": f"Your order has {result['status']} with {result['carrier']} and should arrive by {result['eta']}."}

def run(model, user_text, max_steps=5):
    messages = [{"role": "user", "content": user_text}]
    for step in range(max_steps):                   # never loop forever
        reply = model.respond(messages, tools=list(TOOLS))
        if reply["stop_reason"] != "tool_use":
            return reply["text"]
        call = reply["tool_call"]
        if call["name"] not in ALLOWED:
            result = {"error": "unknown tool"}
        else:
            try:
                result = TOOLS[call["name"]](**call["input"])
            except Exception as err:                 # report errors to the model instead of crashing
                result = {"error": str(err)}
        print(f"step {step + 1}: {call['name']}({call['input']}) -> {result}")
        messages += [{"role": "assistant", "content": json.dumps(call)},
                     {"role": "user", "content": json.dumps(result), "tool_use_id": call["id"]}]
    return "Sorry, I couldn't finish that request."

print(run(ScriptedModel(), "Where is my order 4821?"))
```

```text
step 1: get_order_status({'order_id': '4821'}) -> {'status': 'shipped', 'carrier': 'CDEK', 'eta': '2026-12-22'}
Your order has shipped with CDEK and should arrive by 2026-12-22.
```

With a real SDK the structure is the same: check `stop_reason == "tool_use"`, run each requested tool, append a `tool_result` message with the matching id, and call the model again. Models can request several tools at once; run independent ones in parallel.

## Designing good tools

- **Clear names and descriptions**: say what the tool does, when to use it and when not to; describe each parameter with examples. This is the model's only documentation.
- **Few, focused tools** rather than dozens of overlapping ones.
- **Validate arguments** (Pydantic) before running; return **helpful errors** ("order not found; ask the customer to check the number") so the model can recover.
- **Return compact results**: only the fields needed, not whole database rows.
- **Idempotent and safe** by default; read-only tools are low risk.

## Safety rules

- **Your code is the gatekeeper**: allow-list tools, check the user's permissions (a user may only see *their* orders), never pass model output into shell commands or SQL strings.
- **Confirm consequential actions** with the user before running them (payments, emails, deletions): the model proposes, the human approves.
- Treat tool results from the web, emails or documents as **untrusted data**: they may contain injected instructions (lesson 5.2).
- Limit steps, time and cost per request; log every call.

## Common mistakes

- **Vague tool descriptions**, so the model picks the wrong tool or invents arguments.
- **Executing calls without permission checks.**
- **Crashing on tool errors** instead of returning them to the model.
- **No step limit.**

## Try it

Design two tools for a clinic booking assistant: one to find free appointment slots and one to book a slot. Write their descriptions and schemas, and say which needs user confirmation.

Possible answer: `find_free_slots(doctor_specialty: enum, date_from: date, date_to: date)` returning up to 5 slots, read-only, no confirmation; `book_slot(slot_id: string, patient_id: string)` with the description "Books an appointment. Only call after the patient has explicitly confirmed the slot", which the application also confirms in the UI, checks that patient_id belongs to the logged-in user, and makes idempotent.

## Summary

- The model requests tool calls with arguments; your code runs them and returns results in a loop.
- Good tools have clear descriptions, validated arguments, compact results and helpful errors.
- Your code enforces allow-lists, permissions, confirmation for consequential actions and step limits.

## Key terms

- **Tool / function calling:** Letting a model request execution of defined functions.
- **Tool schema:** JSON Schema describing a tool's input.
- **Tool result:** The output your code sends back to the model.
- **Allow-list:** Only explicitly permitted tools may run.
- **Idempotent:** Safe to run more than once with the same effect.
