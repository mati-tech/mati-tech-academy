---
title: How passwords should be stored
module: 2
position: 3
minutes: 35
objectives:
  - Explain why passwords must never be stored in plain text or encrypted reversibly
  - Explain hashing, and why fast hashes such as SHA-256 alone are not enough
  - Explain salting and slow, memory-hard password hashing functions
  - Hash and verify passwords correctly in Python
skills: [identity-authentication]
sources:
  - title: "OWASP Password Storage Cheat Sheet"
    url: https://cheatsheetseries.owasp.org/cheatsheets/Password_Storage_Cheat_Sheet.html
  - title: "Python documentation: hashlib (scrypt)"
    url: https://docs.python.org/3/library/hashlib.html
  - title: "Python documentation: secrets"
    url: https://docs.python.org/3/library/secrets.html
  - title: "RFC 9106: Argon2 Memory-Hard Function"
    url: https://www.rfc-editor.org/rfc/rfc9106
---

## Why this matters

Databases get stolen: through SQL injection, a leaked backup, a misconfigured server, an insider. When that happens, what matters is what the attackers find in the password column. If they find the passwords themselves, every user is compromised on this site **and** on every other site where they reused that password. Storing passwords correctly is a basic duty of every developer, and it's easy once you know how.

## Never plain text, and not encryption either

| How it's stored | What an attacker with the database gets |
| --- | --- |
| Plain text: `password123` | Every password, immediately |
| Encrypted (reversible) | Every password, as soon as they find the key, which is usually on the same server |
| A fast hash (SHA-256) | Most passwords after a short cracking run |
| A **salted, slow password hash** (Argon2id, scrypt, bcrypt) | Only very weak passwords, very slowly |

The site never needs to know your password; it only needs to **check** it. That's what hashing is for.

## Hashing

A **hash function** turns any input into a fixed-length "fingerprint":

- The same input always gives the same output.
- A tiny change in the input changes the output completely.
- You **can't** turn the output back into the input.

To check a login, the site hashes what you typed and compares it with the stored hash.

### Why a plain fast hash isn't enough

```python
import hashlib
import time

start = time.perf_counter()
for i in range(1_000_000):
    hashlib.sha256(f"password{i}".encode()).hexdigest()
seconds = time.perf_counter() - start
print(f"SHA-256: {1_000_000 / seconds:,.0f} guesses per second on one CPU core")

print(hashlib.sha256(b"password123").hexdigest())
print(hashlib.sha256(b"password123").hexdigest())
```

```text
SHA-256: 2,788,891 guesses per second on one CPU core
ef92b778bafe771e89245b89ecbc08a44a4e166c06659911881f383d4473e94f
ef92b778bafe771e89245b89ecbc08a44a4e166c06659911881f383d4473e94f
```

(Your speed will differ.) Two problems show up:

1. **Speed.** SHA-256 is designed to be fast, which is great for checking files and terrible for passwords. Even slow Python manages millions of guesses per second on one core; attackers with graphics cards and dedicated cracking tools try **billions** per second, working through dictionaries of common and leaked passwords.
2. **Same password, same hash.** Everyone with `password123` has the identical hash. An attacker cracks it once and has all of them, or simply looks it up in precomputed tables of hashes for common passwords (**rainbow tables**).

## Salt: make every hash unique

A **salt** is a random value, different for every password, mixed in before hashing and stored **next to** the hash. It isn't secret; its job is to make identical passwords produce different hashes, so attackers can't use precomputed tables or crack many users at once.

## Slow, memory-hard hashing

The fix for speed is a function **designed to be slow and to need lots of memory**, with a setting (the **work factor**) you can raise as computers get faster. A login check taking a fraction of a second is unnoticeable for a user, but it cuts an attacker's guesses from billions per second to a handful. The OWASP Password Storage Cheat Sheet recommends, in order:

| Algorithm | OWASP minimum settings | Notes |
| --- | --- | --- |
| **Argon2id** | 19 MiB of memory, 2 iterations, 1 degree of parallelism | First choice; winner of the Password Hashing Competition (RFC 9106) |
| **scrypt** | Cost N = 2^17, block size 8, parallelism 1 | When Argon2id isn't available; built into Python's `hashlib` |
| **bcrypt** | Work factor 10 or more | For existing systems; only uses the first 72 bytes of a password |
| **PBKDF2** | 600,000 iterations with HMAC-SHA-256 | When FIPS-140 compliance is required |

## Doing it right in Python

Python's standard library includes scrypt, so this example runs without installing anything:

```python
import hashlib
import hmac
import secrets
import time

N, R, P = 2**17, 8, 1          # OWASP minimum for scrypt: about 128 MiB of memory per hash

def hash_password(password: str) -> str:
    salt = secrets.token_bytes(16)                  # a new random salt for every password
    key = hashlib.scrypt(password.encode(), salt=salt, n=N, r=R, p=P,
                         maxmem=256 * 1024 * 1024, dklen=32)
    return f"scrypt${N}${R}${P}${salt.hex()}${key.hex()}"

def verify_password(password: str, stored: str) -> bool:
    _, n, r, p, salt_hex, key_hex = stored.split("$")
    key = hashlib.scrypt(password.encode(), salt=bytes.fromhex(salt_hex), n=int(n), r=int(r),
                         p=int(p), maxmem=256 * 1024 * 1024, dklen=32)
    return hmac.compare_digest(key.hex(), key_hex)  # constant-time comparison

start = time.perf_counter()
a = hash_password("password123")
print(f"One scrypt hash took {time.perf_counter() - start:.2f} s")
b = hash_password("password123")
print(a[:60] + "...")
print(b[:60] + "...")
print("Same password, same stored value?", a == b)
print("Correct password:", verify_password("password123", a))
print("Wrong password:  ", verify_password("password124", a))
```

```text
One scrypt hash took 0.31 s
scrypt$131072$8$1$137c1f1cd9a21bab42a0966cd6932320$a71ff3892...
scrypt$131072$8$1$28b39ef93b3382f8fbba71ffa765e40b$b8a349551...
Same password, same stored value? False
Correct password: True
Wrong password:   False
```

The details that matter:

- `secrets.token_bytes(16)` makes a cryptographically random salt. Never use the `random` module for security.
- The stored value contains the **algorithm, settings, salt and hash** together, so you can raise the settings later and still check old hashes, then re-hash them with the new settings when the user next logs in.
- The same password hashed twice gives **different** stored values, thanks to the salt.
- `hmac.compare_digest` compares in **constant time**, so an attacker can't learn anything from how long the comparison takes.

In real projects, don't hand-write this: use a well-maintained library. For Argon2id in Python, `pip install argon2-cffi`; then `PasswordHasher().hash(password)` and `PasswordHasher().verify(stored, password)` do all of the above for you. Web frameworks such as Django already hash passwords correctly by default.

> [!NOTE]
> A **pepper** is an extra secret added to all passwords and stored **separately** from the database (for example in a secrets vault). If only the database is stolen, the hashes can't be cracked without it. OWASP lists it as optional defence in depth, on top of a good password hash, never instead of one.

## Try it

1. Run both programs. How many SHA-256 guesses per second does your computer manage? How long does one scrypt hash take?
2. Estimate: an attacker can try one scrypt hash per 0.3 seconds per core. How long would it take one core to test a list of 10 million leaked passwords against a single user's hash?
3. Change `N` to `2**14` and time it again. Why might a site choose a smaller value, and what's the risk?
4. Why is the salt allowed to be stored in the database next to the hash, while a pepper must be stored elsewhere?
5. A developer stores passwords encrypted with AES "so that we can email users their password if they forget it". Explain what's wrong, and what the site should do instead.

## Summary

- Never store passwords in plain text or reversibly encrypted; store a password hash.
- Fast hashes like SHA-256 can be guessed billions of times per second; identical passwords share a hash.
- A unique random salt per password defeats precomputed tables and makes every hash different.
- Use a slow, memory-hard function: Argon2id first, then scrypt, bcrypt or PBKDF2, with OWASP's minimum settings.
- Store algorithm, settings, salt and hash together; compare in constant time; prefer a trusted library.

## Key terms

- **Hash function:** A one-way function that maps any input to a fixed-length output.
- **Salt:** A unique random value combined with each password before hashing.
- **Work factor:** A setting that controls how slow and costly a password hash is to compute.
- **Rainbow table:** A precomputed table of hashes for common passwords.
- **Pepper:** A secret value added to all passwords and stored separately from the database.
- **Argon2id:** The recommended memory-hard password hashing algorithm.
