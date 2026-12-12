---
title: Authentication with passwords and tokens
module: 4
position: 1
minutes: 35
objectives:
  - Store passwords safely with a slow, salted hash
  - Explain how JWT access tokens work and what they contain
  - Implement login and a current-user dependency in FastAPI
  - Choose token lifetimes and handle expiry
skills: [api-security]
sources:
  - title: "FastAPI: OAuth2 with password (and hashing), Bearer with JWT tokens"
    url: https://fastapi.tiangolo.com/tutorial/security/oauth2-jwt/
  - title: "OWASP Password Storage Cheat Sheet"
    url: https://cheatsheetseries.owasp.org/cheatsheets/Password_Storage_Cheat_Sheet.html
  - title: "RFC 7519: JSON Web Token (JWT)"
    url: https://www.rfc-editor.org/rfc/rfc7519
  - title: "PyJWT documentation"
    url: https://pyjwt.readthedocs.io/
---

## Why this matters

Most APIs need to know **who** is calling. Getting authentication wrong is one of the most damaging security failures: leaked password databases, tokens that never expire, accounts taken over by guessing. This lesson builds a standard, safe design: hashed passwords, a login endpoint and short-lived signed tokens.

## Storing passwords

Never store passwords, not even encrypted. Store a **hash** from a **slow, salted** password hashing function:

- **Salt:** random bytes per user, so identical passwords have different hashes and precomputed tables don't work.
- **Slow:** designed to take noticeable time and memory (Argon2id, scrypt, bcrypt), so attackers who steal the database can try far fewer guesses per second. Fast hashes like SHA-256 alone are not suitable.

Python's standard library includes scrypt. Production projects often use a maintained library such as **pwdlib** (Argon2) or **argon2-cffi**, which also handle parameter upgrades; the idea is the same.

## Tokens

After a successful login, the server gives the client an **access token**, which the client sends with each request:

```text
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiI3IiwiZXhwIjoxNzk...
```

A **JWT** (JSON Web Token) has three base64url parts: header, payload and signature. The payload holds **claims** such as `sub` (subject, the user ID), `iat` (issued at) and `exp` (expiry). The signature, made with the server's secret key, proves the token wasn't changed. The payload is **encoded, not encrypted**: anyone can read it, so never put secrets in it.

## The building blocks, tested

```python
import hashlib
import hmac
import secrets
from datetime import datetime, timedelta, timezone

import jwt                               # pip install pyjwt

SECRET_KEY = secrets.token_hex(32)       # in real apps: from an environment variable
ALGORITHM = "HS256"


def hash_password(password: str) -> str:
    salt = secrets.token_bytes(16)
    digest = hashlib.scrypt(password.encode(), salt=salt, n=2**14, r=8, p=1)
    return f"scrypt${salt.hex()}${digest.hex()}"


def verify_password(password: str, stored: str) -> bool:
    _, salt_hex, digest_hex = stored.split("$")
    digest = hashlib.scrypt(password.encode(), salt=bytes.fromhex(salt_hex), n=2**14, r=8, p=1)
    return hmac.compare_digest(digest.hex(), digest_hex)


def create_access_token(user_id: int, minutes: int = 15) -> str:
    now = datetime.now(timezone.utc)
    payload = {"sub": str(user_id), "iat": now, "exp": now + timedelta(minutes=minutes)}
    return jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)


def decode_token(token: str) -> int:
    payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
    return int(payload["sub"])


stored = hash_password("correct horse battery staple")
print("right password:", verify_password("correct horse battery staple", stored))
print("wrong password:", verify_password("password123", stored))

token = create_access_token(user_id=7)
print("token parts:", len(token.split(".")))
print("user from token:", decode_token(token))

expired = create_access_token(user_id=7, minutes=-1)
try:
    decode_token(expired)
except jwt.ExpiredSignatureError:
    print("expired token rejected")
```

Output:

```text
right password: True
wrong password: False
token parts: 3
user from token: 7
expired token rejected
```

Details that matter: `hmac.compare_digest` compares in constant time (no timing leaks); `jwt.decode` checks the signature **and** the expiry, and `algorithms=[...]` pins the allowed algorithm so an attacker can't switch it.

## In FastAPI

```python
from typing import Annotated
from fastapi import Depends, FastAPI, HTTPException, status
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm

app = FastAPI()
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/token")


@app.post("/auth/token")
def login(form: Annotated[OAuth2PasswordRequestForm, Depends()], session: SessionDep):
    user = session.exec(select(User).where(User.email == form.username)).first()
    if not user or not verify_password(form.password, user.password_hash):
        raise HTTPException(status_code=401, detail="Incorrect email or password",
                            headers={"WWW-Authenticate": "Bearer"})
    return {"access_token": create_access_token(user.id), "token_type": "bearer"}


def get_current_user(token: Annotated[str, Depends(oauth2_scheme)], session: SessionDep) -> User:
    unauthorized = HTTPException(status_code=401, detail="Could not validate credentials",
                                 headers={"WWW-Authenticate": "Bearer"})
    try:
        user_id = decode_token(token)
    except jwt.InvalidTokenError:          # also covers expired tokens
        raise unauthorized
    user = session.get(User, user_id)
    if user is None or not user.is_active:
        raise unauthorized
    return user


CurrentUser = Annotated[User, Depends(get_current_user)]


@app.get("/me", response_model=UserPublic)
def read_me(user: CurrentUser):
    return user
```

(`User`, `UserPublic`, `SessionDep` and `select` come from the models and database modules of lessons 3.2 and 3.3; `User` has `email`, `password_hash` and `is_active`, and `UserPublic` leaves out the hash.)

- `OAuth2PasswordRequestForm` reads `username` and `password` from a form, the standard OAuth2 "password" flow; the "Authorize" button in `/docs` uses it.
- Any endpoint with a `CurrentUser` parameter now requires a valid token.
- The login error doesn't say whether the email or the password was wrong, so attackers can't discover which emails are registered.

## Token lifetime

- Keep **access tokens short-lived** (minutes to an hour). A stolen token is then useful only briefly.
- For longer sessions, issue a **refresh token** (longer-lived, stored securely, can be revoked) to get new access tokens.
- JWTs can't easily be revoked before they expire; if you must log users out instantly, check a token version or deny-list in the database.
- For browser apps, an `HttpOnly`, `Secure` session cookie is often safer than storing tokens in JavaScript-accessible storage.

## Common mistakes

- **Storing plain or fast-hashed passwords.**
- **Secrets in the JWT payload**, or a weak or committed `SECRET_KEY`.
- **Tokens that never expire.**
- **Not limiting login attempts** (lesson 4.2).
- **Telling attackers whether an email exists.**

## Try it

1. Decode the payload of a token from your app (the middle part) with `base64.urlsafe_b64decode` (add `=` padding). What do you see, and why is that not a security problem?
2. Write `POST /auth/register` that rejects duplicate emails with 409 and stores only the hash.

Possible answers: 1. You see JSON like `{"sub": "7", "iat": …, "exp": …}`. It's readable but not changeable: any change breaks the signature, and it contains no secrets. 2. Validate a `UserCreate` body, check `select(User).where(User.email == body.email)`; if found, raise 409; otherwise create `User(email=body.email, password_hash=hash_password(body.password))`, commit, and return a `UserPublic` with status 201.

## Summary

- Store passwords as slow, salted hashes (Argon2id, scrypt, bcrypt); compare in constant time.
- JWT access tokens are signed, readable claims with an expiry; verify signature, algorithm and expiry.
- FastAPI: a login endpoint issues tokens; a `get_current_user` dependency protects endpoints.
- Keep access tokens short-lived; use refresh tokens or sessions for longer logins.

## Key terms

- **Authentication:** Verifying who a user or client is.
- **Password hash:** A one-way, salted, slow transformation of a password.
- **JWT:** A signed token carrying claims.
- **Claim:** A statement in a token, such as `sub` or `exp`.
- **Bearer token:** A token that grants access to whoever presents it.
- **Refresh token:** A longer-lived token used to obtain new access tokens.
