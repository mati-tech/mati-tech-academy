---
title: Consuming APIs and webhooks
module: 6
position: 2
minutes: 30
objectives:
  - Call other APIs with timeouts and error handling
  - Retry safely with backoff and idempotency keys
  - Receive webhooks and verify their signatures
  - Treat third-party data as untrusted input
skills: [api-security, fastapi-development]
sources:
  - title: "HTTPX documentation"
    url: https://www.python-httpx.org/
  - title: "Stripe documentation: Idempotent requests"
    url: https://docs.stripe.com/api/idempotent_requests
  - title: "OWASP API10:2023 Unsafe Consumption of APIs"
    url: https://owasp.org/API-Security/editions/2023/en/0xaa-unsafe-consumption-of-apis/
---

## Why this matters

Your API rarely works alone: it calls payment providers, email services, maps and partner systems, and they call you back with webhooks. Networks fail, services slow down, messages arrive twice or are forged. Robust integration code is what separates an API that works in a demo from one that works on a busy Monday.

## Calling an API safely

```python
import httpx

client = httpx.Client(
    base_url="https://api.payments.example",
    timeout=httpx.Timeout(10.0, connect=3.0),       # never wait forever
    headers={"Authorization": f"Bearer {settings.payments_api_key}"},
)


def get_payment(payment_id: str) -> dict:
    try:
        response = client.get(f"/payments/{payment_id}")
        response.raise_for_status()                  # 4xx/5xx → exception
    except httpx.TimeoutException:
        raise PaymentProviderUnavailable()
    except httpx.HTTPStatusError as exc:
        if exc.response.status_code == 404:
            raise PaymentNotFound(payment_id)
        raise PaymentProviderError(exc.response.status_code)
    return response.json()
```

- **Always set timeouts.** A service that hangs would otherwise tie up your workers.
- **Reuse a client** (connection pooling) instead of creating one per request; in async code, use `httpx.AsyncClient`.
- **Translate errors** into your own exceptions, and map them to meaningful responses (for example 502 or 503 to your clients, with a clear message).
- **Keep API keys in settings**, never in code or logs.

## Retries, backoff and idempotency

Temporary failures (timeouts, 502, 503, 429) often succeed if you try again, but:

- **Retry with exponential backoff and jitter:** wait about 0.5 s, 1 s, 2 s, 4 s (plus a random amount), up to a limit. Respect `Retry-After`. Don't retry 4xx errors other than 408 and 429: they won't fix themselves. Libraries such as `tenacity` or `stamina` help.
- **Only retry safely repeatable operations.** GET, PUT and DELETE are idempotent; a retried POST might charge a card twice. Many payment and other APIs accept an **idempotency key**: a unique value per logical operation (for example a UUID stored with your order) sent in a header; the provider returns the original result for repeats instead of acting again.

You can offer the same to your own clients: store results by `Idempotency-Key` for POSTs such as order creation.

## Receiving webhooks

A webhook is an HTTP request **to** your API when something happens elsewhere ("payment succeeded"). Because anyone can send requests to your URL, providers **sign** them, typically with an HMAC of the body and a timestamp using a secret shared with you:

```python
import hashlib
import hmac
import time

WEBHOOK_SECRET = b"whsec_test_secret"          # from the provider's dashboard, kept in settings


def sign(body: bytes, timestamp: int) -> str:
    message = str(timestamp).encode() + b"." + body
    return hmac.new(WEBHOOK_SECRET, message, hashlib.sha256).hexdigest()


def verify(body: bytes, timestamp: int, signature: str, tolerance: int = 300) -> bool:
    if abs(time.time() - timestamp) > tolerance:      # reject old (replayed) messages
        return False
    return hmac.compare_digest(sign(body, timestamp), signature)


body = b'{"event": "payment.succeeded", "id": "evt_123", "amount": 2990}'
ts = int(time.time())
sig = sign(body, ts)
print("valid:", verify(body, ts, sig))
print("tampered body:", verify(body.replace(b"2990", b"1"), ts, sig))
print("old timestamp:", verify(body, ts - 3600, sign(body, ts - 3600)))
```

Output:

```text
valid: True
tampered body: False
old timestamp: False
```

Each provider documents its exact signing scheme and header names, and often ships a library that verifies for you; use it when available. In FastAPI, read the **raw body** for verification (`body = await request.body()` in an `async def` endpoint taking `request: Request`), because re-serialised JSON may differ byte for byte.

Webhook handlers should also:

- **Respond quickly** (2xx within a few seconds) and do heavy work in a job queue (lesson 5.2);
- **Be idempotent:** providers retry, so the same event can arrive several times; store processed event IDs and skip duplicates;
- **Not trust the content blindly:** for critical events, fetch the object from the provider's API to confirm its state.

## Third-party data is untrusted input

Validate responses from other APIs with Pydantic models just like client input (OWASP API10): fields can be missing, malformed or malicious. Don't follow redirects to unexpected hosts, require TLS, and limit response sizes.

## Common mistakes

- **No timeouts.**
- **Retrying non-idempotent POSTs** without idempotency keys.
- **Unverified webhooks**, letting anyone fake "payment succeeded".
- **Processing duplicate webhook events twice.**
- **Logging API keys or full webhook payloads with personal data.**

## Try it

1. Your order endpoint calls a payment API. The call times out after the provider may already have charged the card. What do you do, and how do idempotency keys help?
2. Write the steps of a webhook endpoint for "payment.succeeded".

Possible answers: 1. Don't assume failure: retry with the **same** idempotency key (the provider returns the original result if the charge happened, or performs it once if it didn't), or query the payment status before deciding. Without the key, a retry could charge twice. 2. Read the raw body and signature headers; verify the signature and timestamp (reject with 400 or 401 if invalid); parse and validate the event; if the event ID was already processed, return 200; otherwise record it, enqueue the work (mark the order as paid, send a receipt) and return 200 quickly.

## Summary

- Call other APIs with timeouts, a reused client, translated errors and keys from settings.
- Retry only temporary failures with backoff and jitter; use idempotency keys for non-idempotent operations.
- Verify webhook signatures and timestamps on the raw body, respond fast, process idempotently.
- Validate third-party data like any untrusted input.

## Key terms

- **Timeout:** The maximum time to wait for a response.
- **Exponential backoff:** Increasing the wait between retries.
- **Idempotency key:** A client-supplied ID that makes repeated requests safe.
- **HMAC:** A keyed hash used to sign messages.
- **Replay attack:** Resending a captured, valid message later.
