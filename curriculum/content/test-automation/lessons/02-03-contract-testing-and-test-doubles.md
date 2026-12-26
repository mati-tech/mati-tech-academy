---
title: Contract testing and test doubles
module: 2
position: 3
minutes: 40
objectives:
  - Use mocks, stubs and fakes appropriately
  - Write consumer-driven contract tests
  - Avoid over-mocking
skills: [test-automation-frameworks, ui-api-test-automation]
sources:
  - title: "Martin Fowler: Mocks aren't stubs"
    url: https://martinfowler.com/articles/mocksArentStubs.html
  - title: "Pact documentation: consumer-driven contract testing"
    url: https://docs.pact.io/
  - title: "Python documentation: unittest.mock"
    url: https://docs.python.org/3/library/unittest.mock.html
---

## Why this matters

Real systems call other systems: payment providers, email services, other teams' microservices. Testing against all of them for every change is slow, flaky and sometimes impossible (you can't charge real cards in tests). **Test doubles** replace dependencies in tests. But doubles can lie: a mock that returns what you expect proves nothing if the real service has changed. **Contract tests** close that gap by checking that consumer and provider agree on the shape of their interactions, so each side can be tested independently with confidence.

## Kinds of test doubles

| Double | What it does | Example |
|---|---|---|
| **Dummy** | Fills a parameter, never used | A placeholder logger |
| **Stub** | Returns canned answers | Exchange rate service always returns 1.1 |
| **Fake** | A working, simplified implementation | In-memory repository instead of PostgreSQL |
| **Spy / mock** | Records calls so tests can verify interactions | Checks that `send_email` was called once with the right address |

Prefer fakes and stubs for state ("what does the system return?"); use mocks for important interactions ("did we notify the customer?"). **Over-mocking** (mocking everything, including internal classes) produces tests that break on every refactor and pass even when the system is broken.

## Consumer-driven contracts

The **consumer** (for example the web shop) writes down what it needs from the **provider** (the inventory service): which requests it sends and which response fields and types it relies on. The consumer tests against a stub generated from the contract; the provider runs the contract against its real implementation in its own CI. If the provider changes something the consumer relies on, the provider's build fails before deployment. Pact is the best-known tool; the example implements the idea directly:

```python
import json
from unittest import mock
from starlette.applications import Starlette
from starlette.responses import JSONResponse
from starlette.routing import Route
from starlette.testclient import TestClient
contract = {"consumer": "web-shop", "provider": "inventory",
            "interactions": [{"request": {"method": "GET", "path": "/stock/bag-1"},
                              "response": {"status": 200, "body": {"sku": "str", "available": "int", "warehouse": "str"}}}]}
TYPES = {"str": str, "int": int}
def verify(app, contract):
    client, problems = TestClient(app), []
    for it in contract["interactions"]:
        r = client.request(it["request"]["method"], it["request"]["path"])
        if r.status_code != it["response"]["status"]: problems.append(f"status {r.status_code} != {it['response']['status']}")
        body = r.json()
        for field, t in it["response"]["body"].items():
            if field not in body: problems.append(f"missing field '{field}'")
            elif not isinstance(body[field], TYPES[t]): problems.append(f"'{field}' is {type(body[field]).__name__}, consumer expects {t}")
    return problems or ["contract satisfied"]
def provider_v1():
    async def stock(req): return JSONResponse({"sku": req.path_params["sku"], "available": 7, "warehouse": "KZN-1", "updated": "2026-12-26"})
    return Starlette(routes=[Route("/stock/{sku}", stock)])
def provider_v2():                                                # a "harmless" refactor by the inventory team
    async def stock(req): return JSONResponse({"sku": req.path_params["sku"], "quantity": {"available": "7"}, "warehouse": "KZN-1"})
    return Starlette(routes=[Route("/stock/{sku}", stock)])
print("provider v1:", verify(provider_v1(), contract))
print("provider v2:", verify(provider_v2(), contract))

# consumer side: test the shop's logic against a stub built from the same contract, and a mock for an interaction
def can_ship_today(get_stock, notify, sku):
    s = get_stock(sku)
    if s["available"] == 0: notify(f"{sku} out of stock"); return False
    return True
stub = lambda sku: {"sku": sku, "available": 0, "warehouse": "KZN-1"}
notifier = mock.Mock()
print("consumer logic with stub:", can_ship_today(stub, notifier, "bag-1"), "| notification sent:", notifier.call_args_list)
```

```text
provider v1: ['contract satisfied']
provider v2: ["missing field 'available'"]
consumer logic with stub: False | notification sent: [call('bag-1 out of stock')]
```

Version 2 renamed `available` into a nested object with a string value, an internal tidy-up from the provider's point of view, but it would break the shop. The contract check catches it in the provider's pipeline, before release, without either team running the other's system. The consumer's own tests stay fast with a stub that matches the contract, and a mock verifies the one interaction that matters (the out-of-stock notification).

## Common mistakes

- **Mocking everything**, including the code under test's own collaborators.
- **Stubs that drift** from the real API (no contract checks).
- **Verifying every internal call** instead of outcomes.
- **No tests at all against the real dependency** (keep a few, e.g. against a sandbox).
- **Contracts that list every field** the provider returns, not just what the consumer uses.

## Try it

Your service calls a payment provider. Which tests would you write with doubles, and which against the provider?

Possible answer: with a fake or stub payment client: your logic for successful, declined, timed-out and duplicate payments, retries and idempotency keys, plus a mock to verify you call `refund` exactly once on cancellation. Against the provider's sandbox: a few contract or integration tests in a scheduled pipeline (create a payment, decline with a test card, refund) to catch API changes; and monitoring in production. Never use real cards in tests.

## Summary

- Test doubles (dummies, stubs, fakes, mocks) replace slow or uncontrollable dependencies.
- Prefer fakes and stubs for state, mocks for key interactions; avoid over-mocking.
- Consumer-driven contracts let providers verify they still meet consumers' needs, catching breaking changes before release.

## Key terms

- **Test double:** An object standing in for a real dependency in tests.
- **Stub / fake / mock:** Canned answers / simplified working implementation / call-recording double.
- **Contract test:** A test checking that a provider meets a consumer's expectations.
- **Consumer-driven contract:** A contract written from the consumer's needs.
- **Over-mocking:** Replacing so much that tests no longer test real behaviour.
