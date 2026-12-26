---
title: Testing web applications
module: 3
position: 1
minutes: 40
objectives:
  - Map an application
  - Use an intercepting proxy
  - Follow the OWASP testing guide
skills: [pentest-discovery-exploitation]
sources:
  - title: "OWASP Web Security Testing Guide"
    url: https://owasp.org/www-project-web-security-testing-guide/
  - title: "OWASP Top 10 (2021)"
    url: https://owasp.org/Top10/
  - title: "PortSwigger: Burp Suite documentation"
    url: https://portswigger.net/burp/documentation
---

## Why this matters

Web applications are the front door of most organisations: shops, portals, APIs and admin panels, all reachable from the internet and all custom code that no vendor patch will fix. Most serious breaches involve a web application weakness at some point. Testing them well needs method: map everything the application does, then test each function against known weakness classes, guided by the OWASP Web Security Testing Guide (WSTG).

## Method

1. **Map the application**: pages, parameters, forms, API endpoints, roles, file uploads, third-party scripts. Crawl, read JavaScript for hidden endpoints, check `robots.txt`, `sitemap.xml` and API documentation (`/openapi.json`).
2. **Intercept traffic** with a proxy (Burp Suite, OWASP ZAP, Caido) to see and modify every request, including headers, cookies and JSON bodies the browser hides.
3. **Test by category** (WSTG chapters): configuration and headers, identity and authentication, authorisation, session management, input validation (injection, XSS), error handling, cryptography, business logic, client-side issues, APIs.
4. **Record** each request/response pair that proves a finding.

## Mapping a lab application

The example starts a tiny lab web application on this machine, then maps it the way a crawler does: follow links, list forms and parameters, and check security headers:

```python
import http.server, threading, urllib.request, re, time
PAGES = {
 "/": '<a href="/products?id=1">Product</a> <a href="/login">Login</a> <a href="/search?q=bags">Search</a>',
 "/login": '<form method="post" action="/login"><input name="user"><input name="password" type="password"></form>',
 "/products?id=1": '<a href="/">Home</a> <a href="/admin/reports">Reports</a>',
 "/search?q=bags": 'Results for bags',
 "/admin/reports": 'Admin reports',
 "/robots.txt": "User-agent: *\nDisallow: /backup/",
}
class App(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        body = PAGES.get(self.path, "not found").encode()
        self.send_response(200 if self.path in PAGES else 404)
        self.send_header("Content-Type", "text/html"); self.send_header("Server", "LabApp/0.1")
        if self.path == "/login": self.send_header("Set-Cookie", "session=abc123; Path=/")
        self.end_headers(); self.wfile.write(body)
    def log_message(self, *a): pass
srv = http.server.HTTPServer(("127.0.0.1", 8081), App); threading.Thread(target=srv.serve_forever, daemon=True).start(); time.sleep(0.2)
BASE = "http://127.0.0.1:8081"
seen, queue, params, forms, headers = set(), ["/", "/robots.txt"], {}, [], {}
while queue:
    path = queue.pop(0)
    if path in seen: continue
    seen.add(path)
    with urllib.request.urlopen(BASE + path) as r:
        html = r.read().decode(); headers[path] = dict(r.headers)
    for link in re.findall(r'href="([^"]+)"', html):
        queue.append(link)
        if "?" in link: params.setdefault(link.split("?")[0], set()).update(p.split("=")[0] for p in link.split("?")[1].split("&"))
    for action, inputs in re.findall(r'<form[^>]*action="([^"]+)"[^>]*>(.*?)</form>', html):
        forms.append((action, re.findall(r'name="([^"]+)"', inputs)))
    for d in re.findall(r"Disallow: (\S+)", html): print("robots.txt hides:", d)
print("pages found:", sorted(seen))
print("parameters:", {k: sorted(v) for k, v in params.items()})
print("forms:", forms)
wanted = ["Content-Security-Policy", "Strict-Transport-Security", "X-Content-Type-Options", "X-Frame-Options"]
print("missing security headers:", [h for h in wanted if h not in headers["/"]])
print("login cookie flags:", headers["/login"]["Set-Cookie"], "-> no HttpOnly, Secure or SameSite")
srv.shutdown()
```

```text
robots.txt hides: /backup/
pages found: ['/', '/admin/reports', '/login', '/products?id=1', '/robots.txt', '/search?q=bags']
parameters: {'/products': ['id'], '/search': ['q']}
forms: [('/login', ['user', 'password'])]
missing security headers: ['Content-Security-Policy', 'Strict-Transport-Security', 'X-Content-Type-Options', 'X-Frame-Options']
login cookie flags: session=abc123; Path=/ -> no HttpOnly, Secure or SameSite
```

Even this tiny map gives a test plan: parameters `id` and `q` (injection and XSS candidates, lessons 3.2), a login form (authentication tests, lesson 3.3), an `/admin/reports` page linked from a normal page (does it check roles?), a hidden `/backup/` path from `robots.txt`, missing security headers and a session cookie without protective flags. A proxy and an authenticated crawl would show far more, including API calls made by JavaScript.

## The OWASP Top 10 as a checklist

The 2021 list: broken access control, cryptographic failures, injection, insecure design, security misconfiguration, vulnerable and outdated components, identification and authentication failures, software and data integrity failures, security logging and monitoring failures, and server-side request forgery. Use it to make sure nothing is forgotten, and the WSTG for how to test each.

## Common mistakes

- **Testing only what the browser shows**, missing API endpoints and hidden parameters.
- **Unauthenticated testing only** when most functions sit behind a login.
- **Ignoring business logic** (negative quantities, skipping payment steps).
- **Automated scanning only**: scanners miss access control and logic flaws.
- **Testing production** with destructive inputs.

## Try it

You're testing an online shop's checkout. List four business logic tests a scanner wouldn't do.

Possible answer: (1) change the price or quantity in the intercepted request (negative quantity, 0.01 price); (2) apply a discount code twice or after payment; (3) skip the payment step by requesting the order confirmation URL directly; (4) change the order ID or user ID in the request to view or modify another customer's order; also race conditions (submit the same gift card twice in parallel).

## Summary

- Web testing starts by mapping every page, parameter, form, API and role, with an intercepting proxy to see and change traffic.
- Test systematically by WSTG category, using the OWASP Top 10 as a coverage check.
- Combine tools with manual testing, especially for access control and business logic.

## Key terms

- **Intercepting proxy:** A tool that captures and modifies HTTP traffic.
- **WSTG:** OWASP's Web Security Testing Guide.
- **Attack surface mapping:** Listing everything an application exposes.
- **Security headers:** HTTP headers that enable browser protections.
- **Business logic flaw:** A weakness in how an application's rules are implemented.
