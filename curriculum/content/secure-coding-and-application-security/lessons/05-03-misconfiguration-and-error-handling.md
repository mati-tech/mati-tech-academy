---
title: Misconfiguration and error handling
module: 5
position: 3
minutes: 30
objectives:
  - Harden frameworks and headers
  - Handle errors without leaking details
  - Configure CORS correctly
skills: [application-security]
sources:
  - title: "OWASP HTTP Security Response Headers Cheat Sheet"
    url: https://cheatsheetseries.owasp.org/cheatsheets/HTTP_Headers_Cheat_Sheet.html
  - title: "MDN: Cross-Origin Resource Sharing (CORS)"
    url: https://developer.mozilla.org/en-US/docs/Web/HTTP/CORS
  - title: "OWASP Error Handling Cheat Sheet"
    url: https://cheatsheetseries.owasp.org/cheatsheets/Error_Handling_Cheat_Sheet.html
---

## Why this matters

Secure code can still be deployed insecurely: debug mode on in production, default admin passwords, open storage buckets, verbose stack traces, permissive CORS. **Security misconfiguration** (A05) is common because configuration is spread across frameworks, servers, containers and cloud services, and it changes often. The cure is secure defaults, automation and checks.

## Hardening checklist

- **Debug off** in production (`DEBUG=False` in Django, no Flask debugger, no `NODE_ENV=development`); debug consoles allow code execution.
- **No default credentials**, sample apps, unused admin panels or management ports exposed.
- **Least-privilege** service accounts, containers as non-root, read-only filesystems.
- **Storage** buckets private by default, with explicit, reviewed public access.
- **Patch** the OS, runtime and server software; remove unused components.
- **Configuration as code** (Terraform, Helm, Ansible) reviewed and scanned (Checkov, tfsec, kube-bench), so production matches what was approved.

## Security headers

```python
RECOMMENDED = {
    "strict-transport-security": lambda v: "max-age=" in v and int(v.split("max-age=")[1].split(";")[0]) >= 15552000,
    "content-security-policy": lambda v: "default-src" in v and "'unsafe-inline'" not in v,
    "x-content-type-options": lambda v: v.lower() == "nosniff",
    "referrer-policy": lambda v: v.lower() in ("no-referrer", "strict-origin-when-cross-origin", "same-origin"),
    "permissions-policy": lambda v: len(v) > 0,
}
LEAKY = ("server", "x-powered-by", "x-aspnet-version")

def audit(headers: dict) -> list[str]:
    h = {k.lower(): v for k, v in headers.items()}
    issues = [f"missing or weak: {name}" for name, ok in RECOMMENDED.items() if name not in h or not ok(h[name])]
    issues += [f"reveals software: {k}: {h[k]}" for k in LEAKY if k in h and any(c.isdigit() for c in h[k])]
    if h.get("access-control-allow-origin") == "*" and h.get("access-control-allow-credentials") == "true":
        issues.append("CORS: wildcard origin with credentials")
    return issues

before = {"Server": "nginx/1.18.0", "X-Powered-By": "Express 4.17.1", "Access-Control-Allow-Origin": "*",
          "Content-Security-Policy": "default-src * 'unsafe-inline'"}
after = {"Strict-Transport-Security": "max-age=31536000; includeSubDomains",
         "Content-Security-Policy": "default-src 'self'; script-src 'self' 'nonce-abc'; object-src 'none'; frame-ancestors 'none'",
         "X-Content-Type-Options": "nosniff", "Referrer-Policy": "strict-origin-when-cross-origin",
         "Permissions-Policy": "camera=(), microphone=(), geolocation=()", "Server": "nginx"}
for label, hdrs in [("before", before), ("after", after)]:
    found = audit(hdrs)
    print(f"{label}: {len(found)} issue(s)")
    for i in found: print("  -", i)
```

```text
before: 7 issue(s)
  - missing or weak: strict-transport-security
  - missing or weak: content-security-policy
  - missing or weak: x-content-type-options
  - missing or weak: referrer-policy
  - missing or weak: permissions-policy
  - reveals software: server: nginx/1.18.0
  - reveals software: x-powered-by: Express 4.17.1
after: 0 issue(s)
```

`frame-ancestors 'none'` in CSP (or the older `X-Frame-Options: DENY`) prevents **clickjacking** by forbidding other sites from framing your pages. Tools such as Mozilla Observatory and securityheaders.com check deployed sites.

## Error handling

- Show users a **generic message** with a reference ID ("Something went wrong. Reference: r-81f2"); log the details server-side with that ID.
- Never return stack traces, SQL errors, file paths or library versions to clients.
- Use consistent error responses (for APIs, RFC 9457 Problem Details) that don't reveal whether resources exist where that matters (lesson 3.3).
- **Fail securely** (lesson 1.3): an exception in an authorisation check must deny.
- Handle errors at boundaries in one place (framework exception handlers), not ad hoc.

## CORS correctly

The browser's same-origin policy stops a script on `evil.example` from reading responses from `api.example`. **CORS** relaxes it when your server sends `Access-Control-Allow-Origin`. Rules:

- Allow-list exact trusted origins (`https://app.example`); never reflect the request's `Origin` blindly.
- `Access-Control-Allow-Origin: *` is fine only for truly public, unauthenticated data, and browsers refuse it with credentials anyway; reflecting arbitrary origins *with* `Allow-Credentials: true` lets any site read users' data.
- Don't trust `null` origins or suffix matches (`evil-app.example` matches `endswith("app.example")`).
- CORS is not CSRF protection or authentication: it controls who can **read** responses in browsers.

## Common mistakes

- **Debug mode or verbose errors in production.**
- **Reflecting Origin with credentials** in CORS.
- **Version banners** (`Server: nginx/1.18.0`) helping attackers pick exploits.
- **Manual server configuration** that drifts from reviewed settings.
- **Public cloud storage** by accident.

## Try it

A penetration test report lists: stack traces on 500 errors, `X-Powered-By: PHP/7.4.3`, missing HSTS, CORS reflecting any origin with credentials, and an exposed `/phpinfo.php`. Prioritise the fixes.

Possible answer: first the CORS misconfiguration (any website can read logged-in users' data: replace reflection with an exact allow-list) and `/phpinfo.php` (remove it: it reveals configuration and sometimes secrets); then stack traces (generic errors with reference IDs and server-side logging) and HSTS (add with a long max-age after confirming HTTPS everywhere); then remove version banners and plan an upgrade, since PHP 7.4 is end-of-life and no longer receives security fixes. Add header and configuration checks to CI so they don't regress.

## Summary

- Harden deployments: no debug, no defaults or samples, least privilege, private storage, patching, configuration as code with scanning.
- Send security headers (HSTS, CSP with frame-ancestors, nosniff, Referrer-Policy, Permissions-Policy) and hide version banners.
- Return generic errors with reference IDs, and configure CORS with exact origin allow-lists.

## Key terms

- **Security misconfiguration:** Insecure settings in software, servers or cloud services.
- **Security headers:** HTTP response headers that enable browser protections.
- **Clickjacking:** Tricking users into clicking framed content.
- **CORS:** Cross-Origin Resource Sharing, controlled relaxation of the same-origin policy.
- **Same-origin policy:** Browser rule isolating content from different origins.
- **Problem Details:** A standard JSON format for HTTP API errors (RFC 9457).
