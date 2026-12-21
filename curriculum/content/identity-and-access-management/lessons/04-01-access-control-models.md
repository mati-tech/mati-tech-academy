---
title: Access control models
module: 4
position: 1
minutes: 30
objectives:
  - Compare DAC, MAC, RBAC, ABAC and ReBAC
  - Design roles for an organisation
  - Evaluate attribute-based policies
skills: [access-control-design]
sources:
  - title: "NIST: Role-based access control"
    url: https://csrc.nist.gov/projects/role-based-access-control
  - title: "NIST SP 800-162: Guide to ABAC"
    url: https://csrc.nist.gov/pubs/sp/800/162/upd2/final
  - title: "OWASP Authorization Cheat Sheet"
    url: https://cheatsheetseries.owasp.org/cheatsheets/Authorization_Cheat_Sheet.html
---

## Why this matters

Authorisation decides what every authenticated user can actually do. Ad-hoc rules ("give Anna access to that folder") don't scale past a few people and can't be audited. Access control **models** give you a structure that stays understandable as the organisation and the application grow.

## The models

| Model | Decision based on | Example |
|---|---|---|
| **DAC** (discretionary) | The resource owner chooses | Sharing a Google Doc; Unix file permissions |
| **MAC** (mandatory) | System-enforced labels and clearances | Military "Secret" data; SELinux |
| **RBAC** (role-based) | The user's roles | "Accountant" may approve invoices |
| **ABAC** (attribute-based) | Attributes of user, resource, action and context | Managers may view salaries of their own department during work hours |
| **ReBAC** (relationship-based) | Relationships in a graph | You may edit a document if you're a member of the team that owns its folder (Google Zanzibar, OpenFGA) |

Most real systems combine them: RBAC for coarse permissions, attributes or relationships for fine-grained rules.

## RBAC in practice

Users get **roles**; roles hold **permissions**; permissions are actions on resource types. Design roles from **job functions**, not individuals, and keep the number manageable. Too many roles (**role explosion**) is as bad as too few.

## ABAC in practice

Policies are rules over attributes. This small policy engine shows RBAC and ABAC working together, with **deny by default**:

```python
ROLE_PERMS = {"accountant": {"invoice:read", "invoice:approve"}, "manager": {"salary:read", "invoice:read"},
              "employee": {"invoice:read"}}

def rbac(user, action):
    return any(action in ROLE_PERMS.get(r, set()) for r in user["roles"])

POLICIES = [   # ABAC rules: all conditions must hold for the rule to allow
    ("invoice:approve", lambda u, r, ctx: r["amount"] <= u["approval_limit"] and r["created_by"] != u["id"]),
    ("salary:read", lambda u, r, ctx: r["department"] == u["department"] and 8 <= ctx["hour"] < 19),
    ("invoice:read", lambda u, r, ctx: True),
]

def authorise(user, action, resource, ctx):
    if not rbac(user, action):
        return False, "no role grants it"
    for act, condition in POLICIES:
        if act == action:
            return (True, "allowed") if condition(user, resource, ctx) else (False, "attribute rule failed")
    return False, "no policy (deny by default)"

anna = {"id": "anna", "roles": ["accountant"], "approval_limit": 50_000, "department": "finance"}
oleg = {"id": "oleg", "roles": ["manager"], "department": "sales"}
tests = [
    (anna, "invoice:approve", {"amount": 12_000, "created_by": "ivan"}, {"hour": 11}),
    (anna, "invoice:approve", {"amount": 90_000, "created_by": "ivan"}, {"hour": 11}),
    (anna, "invoice:approve", {"amount": 5_000, "created_by": "anna"}, {"hour": 11}),
    (oleg, "salary:read", {"department": "sales"}, {"hour": 10}),
    (oleg, "salary:read", {"department": "finance"}, {"hour": 10}),
    (oleg, "salary:read", {"department": "sales"}, {"hour": 23}),
    (oleg, "invoice:approve", {"amount": 100, "created_by": "ivan"}, {"hour": 10}),
]
for user, action, res, ctx in tests:
    ok, why = authorise(user, action, res, ctx)
    print(f"{user['id']:5} {action:16} {str(res):45} -> {'ALLOW' if ok else 'DENY '} ({why})")
```

```text
anna  invoice:approve  {'amount': 12000, 'created_by': 'ivan'}       -> ALLOW (allowed)
anna  invoice:approve  {'amount': 90000, 'created_by': 'ivan'}       -> DENY  (attribute rule failed)
anna  invoice:approve  {'amount': 5000, 'created_by': 'anna'}        -> DENY  (attribute rule failed)
oleg  salary:read      {'department': 'sales'}                       -> ALLOW (allowed)
oleg  salary:read      {'department': 'finance'}                     -> DENY  (attribute rule failed)
oleg  salary:read      {'department': 'sales'}                       -> DENY  (attribute rule failed)
oleg  invoice:approve  {'amount': 100, 'created_by': 'ivan'}         -> DENY  (no role grants it)
```

The second condition of the approval rule (you can't approve an invoice you created) is **separation of duties** (next lesson). In production, use a policy engine such as **Open Policy Agent**, **Cedar** (AWS Verified Permissions) or **OpenFGA** rather than scattering `if` statements through the code, and log every decision.

## Common mistakes

- **Authorisation checks only in the user interface**, not in the API.
- **Allow by default** when no rule matches.
- **One role per person**, causing role explosion.
- **Hard-coded user IDs** in checks.
- **No central place** to see who can do what.

## Try it

A hospital wants: doctors read records of patients assigned to them; nurses read records of patients on their ward during their shift; anyone may read records in an emergency, but this is logged and reviewed. Which models fit?

Possible answer: RBAC for doctor and nurse roles, ABAC conditions for assignment, ward and shift, and a "break-glass" rule that allows access with mandatory justification, alerting and later review. Assignment could also be modelled as a ReBAC relationship between doctor and patient.

## Summary

- DAC lets owners decide, MAC enforces labels, RBAC uses roles, ABAC evaluates attributes, ReBAC follows relationships.
- Combine RBAC for coarse rights with attribute or relationship rules for fine-grained ones, deny by default.
- Centralise decisions in a policy engine and enforce them server-side on every request.

## Key terms

- **RBAC:** Access through roles that hold permissions.
- **ABAC:** Access from rules over attributes of user, resource, action and context.
- **ReBAC:** Access from relationships between subjects and objects.
- **Deny by default:** Refusing access unless a rule allows it.
- **Role explosion:** Too many narrowly defined roles.
- **Policy engine:** A service that evaluates authorisation policies.
