---
title: "Authorisation, CORS and rate limiting"
module: 4
position: 2
minutes: 30
objectives:
  - Enforce object-level and function-level authorisation
  - Implement roles with dependencies
  - Configure CORS correctly for browser clients
  - Limit request rates to protect logins and resources
skills: [api-security]
sources:
  - title: "OWASP API1:2023 Broken Object Level Authorization"
    url: https://owasp.org/API-Security/editions/2023/en/0xa1-broken-object-level-authorization/
  - title: "FastAPI: CORS"
    url: https://fastapi.tiangolo.com/tutorial/cors/
  - title: "MDN: Cross-Origin Resource Sharing (CORS)"
    url: https://developer.mozilla.org/en-US/docs/Web/HTTP/Guides/CORS
---

## Why this matters

Authentication says who you are; **authorisation** says what you may do. The most common serious API vulnerability, top of the OWASP API Security list, is simply forgetting to check that the logged-in user may access **this particular object**: change the ID in `/orders/1017` to `/orders/1018` and see someone else's order. This lesson closes that gap, and adds two more controls every public API needs.

## Object-level authorisation

Every endpoint that takes an ID must check ownership (or another permission rule):

```python
@app.get("/orders/{order_id}", response_model=OrderPublic)
def get_order(order_id: int, user: CurrentUser, session: SessionDep):
    order = session.get(Order, order_id)
    if order is None or order.owner_id != user.id:
        raise HTTPException(status_code=404, detail="Order not found")
    return order
```

Returning **404** (rather than 403) for objects the user may not see avoids revealing that they exist. For lists, **filter in the query**:

```python
@app.get("/orders", response_model=list[OrderPublic])
def list_my_orders(user: CurrentUser, session: SessionDep, page: PageDep):
    stmt = select(Order).where(Order.owner_id == user.id).offset(page.offset).limit(page.limit)
    return session.exec(stmt).all()
```

Never trust an owner ID sent by the client: take it from the authenticated user. Unguessable IDs (UUIDs) make guessing harder but are **not** a replacement for checks.

## Function-level authorisation: roles

Some operations are for staff only. A dependency factory keeps the rule in one place:

```python
def require_role(*roles: str):
    def checker(user: CurrentUser) -> User:
        if user.role not in roles:
            raise HTTPException(status_code=403, detail="Not allowed")
        return user
    return checker


AdminUser = Annotated[User, Depends(require_role("admin"))]


@app.delete("/products/{product_id}", status_code=204)
def delete_product(product_id: int, admin: AdminUser, session: SessionDep):
    ...
```

Or protect a whole router: `APIRouter(prefix="/admin", dependencies=[Depends(require_role("admin"))])`. Test that ordinary users get 403 on every admin endpoint (lesson 5.1).

## CORS

Browsers block JavaScript on one **origin** (scheme + host + port, such as `https://shop.example.com`) from reading responses from another origin (`https://api.example.com`), unless the API allows it with **CORS** headers. Non-browser clients (mobile apps, curl, servers) aren't affected.

```python
from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=["https://shop.example.com", "http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["GET", "POST", "PATCH", "DELETE"],
    allow_headers=["Authorization", "Content-Type"],
)
```

- List the **exact** origins of your front ends (from settings, per environment).
- Never combine `allow_origins=["*"]` with credentials (browsers refuse it anyway, and it signals a misunderstanding).
- CORS is a browser protection for users, **not** API security: it doesn't stop attackers calling your API directly. Authentication and authorisation still do the real work.

## Rate limiting

Without limits, one client can guess passwords at high speed, scrape all your data, or overload the server. **Rate limiting** caps requests per client per time window:

- Strict limits on **login, registration and password reset** (for example 5 attempts per minute per IP and per account), plus lockouts or increasing delays.
- General limits per user or API key (for example 100 requests per minute).
- Respond **429 Too Many Requests** with a `Retry-After` header.

Where to implement it:

- at an **API gateway or reverse proxy** (nginx, Traefik, cloud API gateways, CDN/WAF rules): efficient and shared by all instances;
- in the app with a library (for example `slowapi`), backed by **Redis** when you run several instances, so counts are shared.

Also limit **sizes**: maximum page size (lesson 2.1), request body size and upload size, and timeouts for slow operations.

## Common mistakes

- **Checking authentication but not ownership** (BOLA).
- **Taking `owner_id` or `role` from the request body.**
- **Admin endpoints protected only by being "hidden".**
- **`allow_origins=["*"]` everywhere**, or thinking CORS protects the API.
- **No limits on login attempts.**

## Try it

1. A `PATCH /orders/{id}` endpoint lets users change the delivery address. Write the authorisation check, and say which fields users must not be able to change.
2. Your API runs as three instances behind a load balancer, each with an in-memory rate limiter of 5 login attempts per minute. What's the effective limit, and how do you fix it?

Possible answers: 1. Load the order; if it doesn't exist or `order.owner_id != user.id`, return 404; also refuse changes if the order has already shipped (409). Use an update model containing only `delivery_address`, so users can't change `status`, `total`, `owner_id` or prices (lesson 4.3). 2. Up to 15 per minute (each instance counts separately). Use a shared store such as Redis for the counters, or enforce the limit at the gateway.

## Summary

- Check object ownership in every endpoint with an ID; filter lists by the current user; return 404 for others' objects.
- Enforce roles with dependencies on endpoints or routers.
- Configure CORS with exact origins; it protects browser users, not your API.
- Rate-limit logins strictly and everything reasonably; share counters across instances; return 429.

## Key terms

- **Authorisation:** Deciding what an authenticated user may do.
- **BOLA:** Broken object level authorisation: access to other users' objects.
- **Role-based access control (RBAC):** Permissions granted by role.
- **Origin:** Scheme, host and port of a web page.
- **CORS:** Headers that let browsers allow cross-origin requests.
- **Rate limiting:** Restricting how many requests a client may make in a time window.
