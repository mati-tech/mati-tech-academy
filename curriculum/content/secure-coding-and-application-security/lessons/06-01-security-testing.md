---
title: Security testing
module: 6
position: 1
minutes: 35
objectives:
  - Use SAST, DAST and dependency scanning
  - Review code for security
  - Write security unit tests
skills: [secure-sdlc-devsecops]
sources:
  - title: "OWASP Web Security Testing Guide"
    url: https://owasp.org/www-project-web-security-testing-guide/
  - title: "Semgrep documentation"
    url: https://semgrep.dev/docs/
  - title: "OWASP ZAP"
    url: https://www.zaproxy.org/
---

## Why this matters

You can't rely on intentions: security must be **verified**. Different testing techniques find different flaws, and the cheapest ones run automatically on every commit. Combined with security-focused code review and tests that encode security requirements, they catch most common vulnerabilities long before an attacker does.

## Techniques

| Technique | What it does | Finds well | Misses |
|---|---|---|---|
| **SAST** (static analysis): Semgrep, CodeQL, Bandit, SonarQube | Analyses source code for dangerous patterns and data flows | Injection sinks, weak crypto, hard-coded secrets | Logic flaws, configuration, runtime behaviour |
| **SCA** (dependency scanning): pip-audit, npm audit, OSV-Scanner, Dependabot | Matches dependencies against vulnerability databases | Known CVEs in libraries | Your own code |
| **Secret scanning**: Gitleaks, TruffleHog | Finds credentials in code and history | Leaked keys | Secrets elsewhere |
| **DAST** (dynamic scanning): OWASP ZAP, Burp Suite, Nuclei | Attacks a running app over HTTP | XSS, missing headers, misconfiguration, some injection | Access-control logic, hidden endpoints |
| **IaC and container scanning**: Checkov, Trivy | Checks Terraform, Kubernetes manifests, images | Misconfiguration, outdated packages | Application logic |
| **Fuzzing** | Feeds random or mutated input | Parser crashes, edge cases | Logic flaws |
| **Manual testing / penetration tests** | Humans thinking like attackers | Business logic, chained issues, access control | Breadth (time-limited) |

## SAST in miniature

SAST tools parse code and look for patterns such as "user input flows into a SQL string". A toy version with Python's `ast` module shows the idea:

```python
import ast

SOURCE = '''
import subprocess, sqlite3, pickle, hashlib
def search(db, q):
    return db.execute(f"SELECT * FROM products WHERE name LIKE '%{q}%'")
def ping(host):
    subprocess.run("ping -c1 " + host, shell=True)
def load(blob):
    return pickle.loads(blob)
def fingerprint(pw):
    return hashlib.md5(pw.encode()).hexdigest()
def safe(db, q):
    return db.execute("SELECT * FROM products WHERE name LIKE ?", (f"%{q}%",))
'''

class Checker(ast.NodeVisitor):
    def __init__(self): self.findings = []
    def report(self, node, msg): self.findings.append(f"line {node.lineno}: {msg}")
    def visit_Call(self, node):
        name = ast.unparse(node.func)
        if name.endswith(".execute") and node.args and isinstance(node.args[0], (ast.JoinedStr, ast.BinOp)):
            self.report(node, "SQL built with f-string/concatenation passed to execute()  [CWE-89]")
        if name.startswith("subprocess.") and any(k.arg == "shell" and getattr(k.value, "value", False) for k in node.keywords):
            self.report(node, "subprocess with shell=True  [CWE-78]")
        if name in ("pickle.loads", "pickle.load"):
            self.report(node, "deserialisation with pickle  [CWE-502]")
        if name in ("hashlib.md5", "hashlib.sha1"):
            self.report(node, f"weak hash {name}  [CWE-328]")
        self.generic_visit(node)

c = Checker(); c.visit(ast.parse(SOURCE))
print("\n".join(c.findings))
```

```text
line 4: SQL built with f-string/concatenation passed to execute()  [CWE-89]
line 6: subprocess with shell=True  [CWE-78]
line 8: deserialisation with pickle  [CWE-502]
line 10: weak hash hashlib.md5  [CWE-328]
```

Real tools (Semgrep rules, CodeQL queries) do proper **taint tracking** from sources (request parameters) to sinks (queries, commands) across functions and files, and let you write custom rules for your codebase's own dangerous APIs. Expect **false positives** (the MD5 call might be for non-security checksums): triage them, suppress with justification, and tune rules.

## Security code review

Reviewers look for things tools miss. A checklist per pull request:

- Is every new endpoint authenticated and authorised, including object ownership?
- Is untrusted input validated, and is output encoded or parameterised?
- Are secrets, tokens and personal data kept out of code and logs?
- Are errors handled securely (fail closed, no leaks)?
- Are new dependencies necessary, maintained and pinned?
- Does the change alter the threat model (new trust boundary, new data store)?

Mark security-sensitive files (auth, payments, crypto) with CODEOWNERS so experienced reviewers are required.

## Security unit and integration tests

Encode security requirements as tests so they can't silently regress:

```text
def test_student_cannot_read_other_students_submission(client, anna, ivan_submission):
    r = client.get(f"/submissions/{ivan_submission.id}", auth=anna)
    assert r.status_code == 404

def test_search_is_not_injectable(client):
    r = client.get("/products", params={"q": "x' OR '1'='1"})
    assert r.status_code == 200 and r.json() == []

def test_session_cookie_flags(client, login_response):
    cookie = login_response.headers["set-cookie"]
    assert "HttpOnly" in cookie and "Secure" in cookie and "SameSite=Lax" in cookie
```

Access-control matrices (every endpoint × every role) are especially valuable as automated tests (lesson 3.3).

## Common mistakes

- **Running scanners without triaging results**, so everyone ignores them.
- **Only an annual penetration test.**
- **DAST without authentication**, scanning only the login page.
- **No regression tests** after fixing a vulnerability.
- **Treating "no findings" as "secure".**

## Try it

You have one week to set up security testing for a Django application with a CI pipeline. What do you add, in order?

Possible answer: day 1: secret scanning (Gitleaks pre-commit and in CI) and dependency scanning (pip-audit, Dependabot) failing on high-severity issues; day 2: SAST (Bandit plus Semgrep's Django rules) with a baseline so only new findings fail builds; day 3: Django's `check --deploy` and container scanning (Trivy); day 4: an authenticated ZAP baseline scan against the staging deployment; day 5: security tests for access control on the most sensitive endpoints, cookie flags and headers, plus a PR review checklist and CODEOWNERS for auth code.

## Summary

- Combine SAST, SCA, secret scanning, DAST, IaC/container scanning, fuzzing and manual testing: each finds different flaws.
- Triage and tune tool findings; add human security review with a checklist for each change.
- Write security tests (access control, injection, cookies, headers) so fixed issues stay fixed.

## Key terms

- **SAST:** Static application security testing of source code.
- **DAST:** Dynamic testing of a running application.
- **SCA:** Software composition analysis of dependencies.
- **Taint tracking:** Following untrusted data from sources to sinks.
- **CWE:** Common Weakness Enumeration, a catalogue of weakness types.
- **Penetration test:** An authorised simulated attack by security testers.
