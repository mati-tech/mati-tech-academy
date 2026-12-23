---
title: Deserialisation and supply chain
module: 5
position: 2
minutes: 35
objectives:
  - Avoid unsafe deserialisation
  - Manage dependency vulnerabilities
  - Protect the software supply chain
skills: [secure-sdlc-devsecops]
sources:
  - title: "OWASP Deserialization Cheat Sheet"
    url: https://cheatsheetseries.owasp.org/cheatsheets/Deserialization_Cheat_Sheet.html
  - title: "Python docs: pickle security warning"
    url: https://docs.python.org/3/library/pickle.html
  - title: "SLSA: Supply-chain Levels for Software Artifacts"
    url: https://slsa.dev/
---

## Why this matters

Modern applications are mostly **other people's code**: a typical project has hundreds of direct and transitive dependencies. Attackers exploit that through known vulnerabilities in old libraries (Log4Shell), malicious packages (typosquatting, hijacked maintainer accounts, the 2024 xz-utils backdoor attempt) and compromised build systems (SolarWinds). Closely related are **integrity failures** in how apps trust data, such as deserialising untrusted objects.

## Unsafe deserialisation

Some serialisation formats reconstruct arbitrary objects and can run code while doing so: Python `pickle`, Java native serialisation, .NET `BinaryFormatter`, PHP `unserialize`, Ruby `Marshal`, YAML loaders that construct objects.

```python
import json, pickle

class Exploit:
    def __reduce__(self):                       # pickle calls this to learn how to rebuild the object
        return (print, ("!!! code chosen by the attacker ran during unpickling",))

payload = pickle.dumps(Exploit())               # what an attacker would send as a "session" or "cache" value
print("payload bytes:", len(payload))
result = pickle.loads(payload)                  # the victim only loads data... and code runs
print("loads returned:", result)

# Safe alternative: data-only format plus explicit validation
data = json.loads('{"user_id": 42, "theme": "dark"}')
assert set(data) <= {"user_id", "theme"} and isinstance(data["user_id"], int)
print("json gives plain data:", data)
```

```text
payload bytes: 93
!!! code chosen by the attacker ran during unpickling
loads returned: None
json gives plain data: {'user_id': 42, 'theme': 'dark'}
```

Here the "attack" only prints a message, but `__reduce__` could return `os.system` and any command. Rules:

- **Never deserialise untrusted data** with object-reconstructing formats; use data-only formats (JSON, Protocol Buffers, MessagePack) and validate with a schema.
- Use safe loaders (`yaml.safe_load`, not `yaml.load` with the full loader).
- If objects must cross trust boundaries, **sign** them (HMAC) and verify before parsing; still prefer data formats.
- Watch for hidden deserialisation: caches, session stores, message queues, ML model files (pickle-based `.pkl`/`.pt` files; prefer `safetensors`).

## Dependency vulnerabilities

- Keep an **inventory**: lock files (`poetry.lock`, `package-lock.json`, `go.sum`) and an **SBOM** (software bill of materials, in CycloneDX or SPDX format).
- **Scan** continuously against vulnerability databases (OSV, GitHub Advisory Database, NVD): `pip-audit`, `npm audit`, `osv-scanner`, Dependabot, Renovate, Trivy for container images.
- **Prioritise** by real risk: is the vulnerable function reachable? Is it exposed to the internet? Is it in the CISA KEV (known exploited) catalogue? What's the EPSS score?
- **Update regularly** in small steps (automated pull requests with tests) instead of rare, painful upgrades.
- **Minimise dependencies**: each one is code you trust with your users' data.

## Supply-chain attacks and defences

| Attack | Defence |
|---|---|
| Typosquatting (`reqeusts` instead of `requests`) | Review new dependencies; use allow-lists or internal mirrors |
| Dependency confusion (public package with an internal package's name) | Scoped/namespaced packages, registry configuration that pins internal names to the internal registry |
| Hijacked maintainer account publishing a malicious version | Lock files with hashes (`pip install --require-hashes`), delayed adoption of new versions, provenance checks |
| Malicious install scripts | Disable install scripts where possible (`npm --ignore-scripts`), sandboxed builds |
| Compromised CI/CD | Least-privilege CI tokens, OIDC instead of static secrets, pinned actions by commit SHA, protected branches, required reviews |
| Tampered artefacts | Sign artefacts and images (Sigstore cosign), verify signatures at deploy, SLSA provenance |

**SLSA** (Supply-chain Levels for Software Artifacts) defines levels of build integrity, from documented builds to hardened, isolated builders producing signed provenance. **OpenSSF Scorecard** rates open-source projects' security practices, useful when choosing dependencies.

## Common mistakes

- **Pickle, Java serialisation or BinaryFormatter on untrusted input.**
- **No lock files**, so builds pull whatever is newest.
- **Ignoring scanner results** for months, or treating every finding as critical.
- **Unpinned CI actions** (`uses: some/action@main`).
- **Adding a dependency for a one-line function.**

## Try it

`pip-audit` reports a critical vulnerability in an XML library used by your invoice importer. How do you decide what to do, and how fast?

Possible answer: read the advisory: which versions and functions are affected, and what the impact is (for example XXE allowing file reads). Check reachability: the importer parses uploaded XML from customers, so it's exposed to untrusted input, and check if it's in the KEV catalogue or has a high EPSS score. If exploitable, upgrade immediately (or apply the fixed version's configuration, such as disabling external entities with defusedxml) with tests, deploy, and look in logs for signs of exploitation; if not reachable, schedule the upgrade in the normal cycle and document the reasoning.

## Summary

- Never deserialise untrusted data with object-reconstructing formats; use data formats with schema validation, and safe loaders.
- Manage dependencies with lock files, SBOMs, continuous scanning, risk-based prioritisation and regular small updates.
- Defend the supply chain with dependency review, hash pinning, protected CI/CD, signed artefacts and provenance (SLSA).

## Key terms

- **Deserialisation:** Rebuilding objects from serialised data.
- **SBOM:** Software bill of materials, a list of components in a product.
- **Transitive dependency:** A dependency of a dependency.
- **Typosquatting:** Malicious packages with names similar to popular ones.
- **Dependency confusion:** Tricking builds into using a public package instead of an internal one.
- **SLSA:** A framework of supply-chain integrity levels.
- **KEV / EPSS:** Known exploited vulnerabilities catalogue / exploit prediction scoring.
