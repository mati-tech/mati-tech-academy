---
title: Access control
module: 3
position: 3
minutes: 30
objectives:
  - Enforce authorisation on the server
  - Prevent IDOR and privilege escalation
  - Design role and attribute checks
skills: [application-security]
sources:
  - title: "OWASP Authorization Cheat Sheet"
    url: https://cheatsheetseries.owasp.org/cheatsheets/Authorization_Cheat_Sheet.html
  - title: "OWASP API Security Top 10: API1 Broken Object Level Authorization"
    url: https://owasp.org/API-Security/editions/2023/en/0xa1-broken-object-level-authorization/
  - title: "OWASP Insecure Direct Object Reference Prevention Cheat Sheet"
    url: https://cheatsheetseries.owasp.org/cheatsheets/Insecure_Direct_Object_Reference_Prevention_Cheat_Sheet.html
---

## Why this matters

**Broken access control** is number one in the OWASP Top 10, and broken object-level authorisation tops the API Security Top 10. Authentication answers "who are you?"; authorisation answers "may you do **this** to **that**?" The typical failure is simple: the app checks that a user is logged in, but not that the order, document or account they asked for belongs to them.

## Types of access-control failure

- **IDOR / BOLA** (insecure direct object reference / broken object-level authorisation): `GET /api/invoices/1043` returns any invoice to any logged-in user.
- **Vertical privilege escalation**: a normal user calls admin functions (`POST /api/admin/users`) because only the menu was hidden.
- **Function-level gaps**: some endpoints or methods (`PUT`, `DELETE`, a forgotten export endpoint) lack checks.
- **Mass assignment**: the client sends `{"name": "Anna", "role": "admin"}` and the server copies all fields into the user record.
- **Multi-tenant leaks**: queries missing a `tenant_id` filter return other companies' data.
- **Client-side enforcement**: rules in JavaScript or hidden fields, which attackers simply bypass.

## Enforce on the server, close to the data

```python
from dataclasses import dataclass

@dataclass
class User:
    id: int
    role: str          # "student", "teacher", "admin"
    tenant: str

INVOICES = {1041: {"owner": 7, "tenant": "acme", "total": 12000},
            1043: {"owner": 9, "tenant": "acme", "total": 4500},
            2001: {"owner": 3, "tenant": "globex", "total": 990}}

class Forbidden(Exception): ...
class NotFound(Exception): ...

def get_invoice_vulnerable(user: User, invoice_id: int):
    return INVOICES[invoice_id]                                 # only checks that the user is logged in

def get_invoice(user: User, invoice_id: int):
    inv = INVOICES.get(invoice_id)
    if inv is None or inv["tenant"] != user.tenant:
        raise NotFound(invoice_id)                              # don't reveal other tenants' IDs exist
    if user.role != "admin" and inv["owner"] != user.id:
        raise NotFound(invoice_id)                              # 404 rather than 403 avoids confirming existence
    return inv

ALLOWED_PROFILE_FIELDS = {"display_name", "language"}
def update_profile(user_record: dict, changes: dict) -> dict:
    unknown = set(changes) - ALLOWED_PROFILE_FIELDS             # explicit allow-list prevents mass assignment
    if unknown:
        raise Forbidden(f"fields not allowed: {sorted(unknown)}")
    return {**user_record, **changes}

anna = User(id=7, role="student", tenant="acme")
admin = User(id=1, role="admin", tenant="acme")
print("vulnerable, anna reads 1043:", get_invoice_vulnerable(anna, 1043))
for who, inv_id in [(anna, 1041), (anna, 1043), (anna, 2001), (admin, 1043), (admin, 2001)]:
    try: print(f"{who.role:7} {who.id} reads {inv_id}: {get_invoice(who, inv_id)}")
    except NotFound: print(f"{who.role:7} {who.id} reads {inv_id}: 404 not found")
try:
    update_profile({"id": 7, "role": "student", "display_name": "Anna"}, {"display_name": "Anya", "role": "admin"})
except Forbidden as e:
    print("profile update:", e)
```

```text
vulnerable, anna reads 1043: {'owner': 9, 'tenant': 'acme', 'total': 4500}
student 7 reads 1041: {'owner': 7, 'tenant': 'acme', 'total': 12000}
student 7 reads 1043: 404 not found
student 7 reads 2001: 404 not found
admin   1 reads 1043: {'owner': 9, 'tenant': 'acme', 'total': 4500}
admin   1 reads 2001: 404 not found
profile update: fields not allowed: ['role']
```

Principles:

- **Deny by default**: every endpoint requires an explicit policy; forgetting one should fail closed.
- **Check object ownership on every request** (complete mediation), ideally in the data-access layer (`WHERE id = ? AND owner_id = ? AND tenant_id = ?`) so it can't be forgotten.
- **Centralise** policies (a policy module, middleware, decorators, or engines like OPA/Cedar/Casbin) instead of scattering `if` statements.
- **Allow-list writable fields** (DTOs, Pydantic models, serializers with explicit fields).
- Unpredictable IDs (UUIDs) make guessing harder but are **not** access control.

## Models

| Model | Idea | Good for |
|---|---|---|
| **RBAC** (role-based) | Permissions grouped into roles (student, teacher, admin) | Most business apps |
| **ABAC** (attribute-based) | Rules over attributes of user, resource, action and context ("teachers may edit grades for courses they teach, before the term closes") | Fine-grained rules |
| **ReBAC** (relationship-based) | Permissions from relationships in a graph ("member of a group that owns the folder"), like Google Zanzibar, OpenFGA, SpiceDB | Sharing and collaboration |

Most systems combine RBAC for coarse permissions with ownership or attribute checks for objects.

## Testing access control

Automated tests are essential because access control bugs are logic bugs that scanners rarely find: for each endpoint, test as an anonymous user, as the owner, as another user of the same tenant, as a user of another tenant, and as an admin. Tools like Burp Suite's Autorize replay requests with another user's session to find IDOR.

## Common mistakes

- **Hiding buttons** instead of enforcing on the server.
- **Checking roles but not ownership.**
- **Missing tenant filters** in some queries.
- **Binding request bodies directly** to database models.
- **Trusting IDs, roles or prices** sent by the client.

## Try it

In a learning platform, teachers can view submissions for their own courses, students can view their own submissions, and admins can view all. Write the check for `GET /submissions/{id}`.

Possible answer: load the submission with its course (404 if missing or in another tenant); allow if `user.role == "admin"`, or `user.id == submission.student_id`, or `user.role == "teacher"` and the user is in `course.teacher_ids`; otherwise return 404. Implement it in one policy function used by the endpoint (and by any export or search endpoint returning submissions), with tests for all five user types.

## Summary

- Authorisation decides whether a user may perform an action on a specific object; it must be enforced on the server for every request.
- Prevent IDOR, privilege escalation, mass assignment and tenant leaks with deny-by-default, ownership checks in data access, centralised policies and field allow-lists.
- Choose RBAC, ABAC or ReBAC to fit the rules, and test access control systematically per user type.

## Key terms

- **Authorisation:** Deciding what an authenticated user may do.
- **IDOR / BOLA:** Accessing objects by ID without ownership checks.
- **Privilege escalation:** Gaining permissions beyond those granted.
- **Mass assignment:** Binding unexpected client fields to internal objects.
- **RBAC / ABAC / ReBAC:** Role-, attribute- and relationship-based access control.
- **Deny by default:** Refusing access unless explicitly allowed.
