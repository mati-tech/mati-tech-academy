---
title: The OWASP Top 10
module: 4
position: 1
minutes: 35
objectives:
  - Explain what OWASP and the OWASP Top 10 are, and how the list is made
  - Name the ten risk categories of the OWASP Top 10:2025
  - Give an example and a main prevention for each category
  - Explain what changed from the 2021 edition
skills: [application-security]
sources:
  - title: "OWASP Top 10:2025"
    url: https://owasp.org/Top10/2025/
  - title: "The Register: OWASP Top 10, broken access control still tops app security list (November 2025)"
    url: https://www.theregister.com/2025/11/11/new_owasp_top_ten_broken/
  - title: "OWASP Cheat Sheet Series"
    url: https://cheatsheetseries.owasp.org/
---

## Why this matters

Most applications are not attacked with exotic techniques. They fall to the same few kinds of mistake, over and over: missing permission checks, insecure settings, outdated components, injection. The **OWASP Top 10** lists the most important of these risks, and it's the shared vocabulary of developers, testers, auditors and security teams. Knowing it is expected of any developer who builds for the web.

## What OWASP is

The **Open Worldwide Application Security Project (OWASP)** is a non-profit foundation and community that produces free, open security resources: the Top 10, the Cheat Sheet Series used throughout this course, testing guides, and tools such as Threat Dragon (threat modeling) and Dependency-Check (finding vulnerable dependencies).

The **Top 10** is an awareness document, updated every few years from data contributed by companies that test applications, plus a survey of practitioners. The current edition is the **OWASP Top 10:2025**, the eighth, released in November 2025. Each entry is a **category** of related weaknesses, not a single bug.

## The OWASP Top 10:2025

| # | Category | Example | Main prevention |
| --- | --- | --- | --- |
| A01 | **Broken Access Control** | Changing `/invoice/1041` to `/invoice/1042` shows another customer's invoice; a normal user opens an admin page | Check on the server, for every request, that this user may do this to this object; deny by default |
| A02 | **Security Misconfiguration** | Default admin password left on; detailed error pages with stack traces shown to users; a storage bucket open to the public | Hardened, repeatable configuration; remove defaults and unused features; review settings |
| A03 | **Software Supply Chain Failures** | Using a library with a known vulnerability; installing a malicious package with a name similar to a popular one; a compromised build system | Inventory your dependencies, update them, use trusted sources, check for known vulnerabilities in your pipeline |
| A04 | **Cryptographic Failures** | Passwords stored with a fast hash; data sent over plain HTTP; a hard-coded encryption key | Encrypt in transit (TLS) and at rest; proper password hashing; keys out of code (lessons 2.3 and 3.3) |
| A05 | **Injection** | SQL injection in a login form; cross-site scripting (XSS) in a comment field | Parameterized queries; output encoding; validate input (next lesson) |
| A06 | **Insecure Design** | A password reset that only asks for a pet's name; no limit on how many gift cards can be tried | Threat modeling (lesson 1.3), secure design patterns, abuse cases in requirements |
| A07 | **Authentication Failures** | No protection against credential stuffing; weak password rules; sessions that never expire | MFA, rate limiting, blocklists of leaked passwords, secure session handling (lesson 2.2) |
| A08 | **Software or Data Integrity Failures** | An app auto-updates without checking signatures; untrusted data is loaded as objects ("insecure deserialization") | Verify signatures and checksums; don't deserialize untrusted data; protect the build and update pipeline |
| A09 | **Security Logging and Alerting Failures** | Failed logins aren't logged; nobody is alerted during an attack | Log security events, centralise them and alert on them (lesson 3.4) |
| A10 | **Mishandling of Exceptional Conditions** | An error during a payment check lets the order through anyway ("fail open"); an exception reveals internal details | Handle errors deliberately; fail safely (deny when in doubt); don't leak details in error messages |

## What changed since 2021

- **Broken Access Control** stays at number 1. **Server-side request forgery (SSRF)**, a separate category in 2021, is now part of it.
- **Security Misconfiguration** rose to number 2, reflecting how much behaviour is now controlled by configuration (cloud settings, frameworks).
- **Software Supply Chain Failures** is new at number 3. It widens 2021's "Vulnerable and Outdated Components" to the whole chain: dependencies, build systems and distribution.
- **Injection** dropped from 3 to 5; it's still common, but frameworks with safe defaults help.
- **Mishandling of Exceptional Conditions** is new at number 10.

## Patterns behind the list

Look across the ten and a few habits prevent most of them:

1. **Never trust the client.** Everything from the browser can be changed by an attacker: URLs, form fields, hidden fields, cookies, headers. Check on the server.
2. **Deny by default.** For access, for firewall rules, and when errors happen.
3. **Separate data from code.** Parameters for SQL, encoding for HTML.
4. **Know and update what you depend on.**
5. **Secure defaults and configuration**, kept in code and reviewed.
6. **Log and watch.**

> [!NOTE]
> The Top 10 is a starting point for awareness, not a complete standard. For detailed requirements to build and test against, OWASP publishes the Application Security Verification Standard (ASVS).

## Try it

1. Open the OWASP Top 10:2025 site and read the page for A01. Find two of its prevention recommendations not mentioned in this lesson.
2. For each category, decide whether the homework submission site from lesson 1.3 could suffer from it, with one concrete example.
3. Which three categories does good **logging** help with, and how?
4. A shop's checkout calls a fraud-check service. If the service times out, the code approves the order. Which category is this, and how would you fix it?

## Summary

- OWASP is a non-profit community producing free application security resources; the Top 10 is its awareness list.
- The OWASP Top 10:2025: Broken Access Control, Security Misconfiguration, Software Supply Chain Failures, Cryptographic Failures, Injection, Insecure Design, Authentication Failures, Software or Data Integrity Failures, Security Logging and Alerting Failures, Mishandling of Exceptional Conditions.
- New in 2025: supply chain failures and exceptional conditions; SSRF merged into access control; misconfiguration rose to 2.
- Never trust the client, deny by default, separate data from code, update dependencies, configure securely, log and watch.

## Key terms

- **OWASP:** The Open Worldwide Application Security Project, a non-profit security community.
- **Broken access control:** Users able to act outside their permissions.
- **Software supply chain:** Everything that goes into building and delivering software: dependencies, tools and pipelines.
- **SSRF:** Server-side request forgery, tricking a server into making requests on the attacker's behalf.
- **Fail open / fail safe:** Allowing (unsafe) or denying (safe) an action when an error occurs.
