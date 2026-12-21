---
title: Single sign-on with SAML
module: 2
position: 3
minutes: 30
objectives:
  - Explain identity providers and service providers
  - Trace a SAML login flow
  - Recognise SAML security pitfalls
skills: [identity-authentication]
sources:
  - title: "OASIS SAML 2.0 Technical Overview"
    url: https://docs.oasis-open.org/security/saml/Post2.0/sstc-saml-tech-overview-2.0.html
  - title: "OWASP SAML Security Cheat Sheet"
    url: https://cheatsheetseries.owasp.org/cheatsheets/SAML_Security_Cheat_Sheet.html
---

## Why this matters

Employees use dozens of SaaS apps. Separate passwords for each mean weak, reused passwords and leavers who keep access. **Single sign-on (SSO)** lets one identity provider authenticate users for every app, so MFA, policies and offboarding are applied in one place. **SAML 2.0** is the long-established enterprise standard for it, still used by most business SaaS.

## The parties

- **Identity provider (IdP)**: authenticates the user and issues assertions. Examples: Microsoft Entra ID, Okta, Keycloak, ADFS.
- **Service provider (SP)**: the application that trusts the IdP, such as Salesforce, Jira or your own app.
- **Trust** is set up in advance by exchanging **metadata**: entity IDs, endpoint URLs and the IdP's signing certificate.

## The SP-initiated flow

1. The user opens `https://app.example.com`. The SP has no session, so it creates a SAML **AuthnRequest** and redirects the browser to the IdP.
2. The IdP authenticates the user (password, MFA), or uses its existing session, which is what makes it "single" sign-on.
3. The IdP builds a signed **SAML Response** containing an **assertion** and sends it, through the browser, as an HTTP POST to the SP's **Assertion Consumer Service (ACS)** URL.
4. The SP validates the response and creates its own session.

The browser carries messages between IdP and SP; the two servers never need to talk directly.

## What's in an assertion

An assertion is signed XML with: an **Issuer** (the IdP), a **Subject** (the user's NameID), **Conditions** (`NotBefore`, `NotOnOrAfter`, **AudienceRestriction** naming the SP), the authentication time and method, and **attributes** such as email, name and groups.

The SP must check all of them:

```python
import xml.etree.ElementTree as ET
from datetime import datetime, timezone

assertion = """<saml:Assertion xmlns:saml="urn:oasis:names:tc:SAML:2.0:assertion" ID="_a1" IssueInstant="2026-12-22T09:00:00Z">
  <saml:Issuer>https://idp.example.com</saml:Issuer>
  <saml:Subject><saml:NameID>anna@example.com</saml:NameID></saml:Subject>
  <saml:Conditions NotBefore="2026-12-22T08:59:00Z" NotOnOrAfter="2026-12-22T09:05:00Z">
    <saml:AudienceRestriction><saml:Audience>https://app.example.com</saml:Audience></saml:AudienceRestriction>
  </saml:Conditions>
  <saml:AttributeStatement>
    <saml:Attribute Name="groups"><saml:AttributeValue>finance</saml:AttributeValue></saml:Attribute>
  </saml:AttributeStatement>
</saml:Assertion>"""

NS = {"saml": "urn:oasis:names:tc:SAML:2.0:assertion"}
def ts(s): return datetime.fromisoformat(s.replace("Z", "+00:00"))

def check(xml, expected_issuer, my_entity_id, now, seen_ids):
    a = ET.fromstring(xml)
    # In production a library first verifies the XML signature with the IdP certificate.
    cond = a.find("saml:Conditions", NS)
    problems = []
    if a.findtext("saml:Issuer", namespaces=NS) != expected_issuer: problems.append("wrong issuer")
    if not (ts(cond.get("NotBefore")) <= now < ts(cond.get("NotOnOrAfter"))): problems.append("expired or not yet valid")
    if cond.findtext("saml:AudienceRestriction/saml:Audience", namespaces=NS) != my_entity_id: problems.append("not meant for this SP")
    if a.get("ID") in seen_ids: problems.append("replayed assertion")
    seen_ids.add(a.get("ID"))
    return problems or ["ok: user " + a.findtext("saml:Subject/saml:NameID", namespaces=NS)]

seen = set()
now = datetime(2026, 12, 22, 9, 1, tzinfo=timezone.utc)
print(check(assertion, "https://idp.example.com", "https://app.example.com", now, seen))
print(check(assertion, "https://idp.example.com", "https://app.example.com", now, seen))
print(check(assertion, "https://idp.example.com", "https://other-app.example.com", now, set()))
later = datetime(2026, 12, 22, 9, 30, tzinfo=timezone.utc)
print(check(assertion, "https://idp.example.com", "https://app.example.com", later, set()))
```

```text
['ok: user anna@example.com']
['replayed assertion']
['not meant for this SP']
['expired or not yet valid']
```

This example shows the logic only. Never parse SAML by hand in production: use a maintained library (for example `python3-saml`, `pysaml2`, or your framework's SSO module), because XML signature handling is notoriously tricky.

## SAML security pitfalls

- **Not verifying the signature**, or verifying a signature on one element while reading data from another (**XML signature wrapping**).
- **Accepting assertions for other audiences**, or expired and replayed ones.
- **Trusting unsigned attributes** from the browser.
- **Not rotating the IdP's signing certificate** before it expires (a common cause of company-wide outages).
- **IdP-initiated SSO** (the user starts at the IdP portal) has no request to match the response against, so it's more exposed to injection; prefer SP-initiated where possible.

## Common mistakes

- Writing your own SAML parser.
- Matching users by display name instead of a stable NameID or email.
- Forgetting **single logout** or short SP sessions, so access survives IdP disablement for hours.
- Granting everyone in the IdP access to every app instead of assigning apps to groups.

## Try it

Your app receives a valid, signed assertion whose Audience is `https://crm.example.com`, but your entity ID is `https://hr.example.com`. Should you accept it? Why might an attacker send it?

Possible answer: no. The assertion was issued for a different application. An attacker who controls (or legitimately uses) the CRM could reuse their CRM assertion to log into the HR system if HR didn't check the audience.

## Summary

- SSO centralises authentication at an IdP; SAML passes signed XML assertions through the browser to SPs.
- SPs must verify the signature, issuer, audience, validity times and replay, using a proven library.
- Watch for signature wrapping, certificate expiry and weak session handling.

## Key terms

- **Single sign-on (SSO):** One authentication giving access to many applications.
- **SAML assertion:** A signed XML statement about a user from an IdP.
- **Service provider (SP):** An application relying on an IdP.
- **ACS URL:** The SP endpoint that receives SAML responses.
- **Metadata:** XML describing an IdP's or SP's endpoints and certificates.
- **XML signature wrapping:** An attack that moves signed content to trick validation.
