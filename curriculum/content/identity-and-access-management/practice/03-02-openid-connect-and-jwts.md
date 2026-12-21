---
title: Log in with OpenID Connect
kind: homework
submit: [link, text]
points: 20
minutes: 180
---

## Task

Run **Keycloak** locally (Docker: `quay.io/keycloak/keycloak` in dev mode) or use a free developer tenant of another OIDC provider. Then:

1. Create a realm, a client for your app and two test users, one with an `admin` role.
2. Build a small web app (Flask, FastAPI, Express or Spring) that logs in with the authorisation code flow and PKCE using a maintained library.
3. Validate the ID token (signature via JWKS, `iss`, `aud`, `exp`, `nonce`) and show the user's name and roles.
4. Protect one page so only the `admin` role can open it, checked on the server.
5. Demonstrate that a token with a modified payload or the wrong audience is rejected.

## What to hand in

A link to the code and a text answer with screenshots of the login, the decoded token claims and the rejection tests.

## How it's graded

| Criterion | Points |
| --- | --- |
| Working code flow with PKCE | 6 |
| Correct token validation | 6 |
| Server-side role check | 4 |
| Rejection tests | 4 |
