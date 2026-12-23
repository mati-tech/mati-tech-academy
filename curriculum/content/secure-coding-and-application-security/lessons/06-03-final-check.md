---
title: Final check
module: 6
position: 3
minutes: 30
objectives:
  - Review the main ideas of the whole course
  - Review an application's security end to end
  - Show the course outcomes in a final quiz
skills: [application-security, secure-coding-practices, secure-sdlc-devsecops]
sources:
  - title: "OWASP Cheat Sheet Series"
    url: https://cheatsheetseries.owasp.org/
  - title: "OWASP ASVS"
    url: https://owasp.org/www-project-application-security-verification-standard/
---

## You've reached the end

You can now build applications that resist common attacks: threat-model with DFDs and STRIDE; apply secure design principles; validate and encode; prevent SQL, command and other injection and XSS; store passwords properly and add MFA; manage sessions, JWTs and CSRF; enforce access control on every object; use authenticated encryption and protect keys and secrets; minimise and protect sensitive data and logs; prevent SSRF, path traversal and unsafe uploads; avoid unsafe deserialisation and manage dependencies and the supply chain; harden configuration, headers, errors and CORS; and test and manage vulnerabilities continuously. The final quiz checks the ideas; the capstone asks you to secure a real application.

## Review: what you can now do

| Module | You can… |
| --- | --- |
| 1. Foundations | Use the Top 10 and ASVS; threat-model with STRIDE; apply secure design principles |
| 2. Input and injection | Validate and encode; parameterise queries; avoid shells; prevent XSS with CSP |
| 3. Authentication and access | Hash passwords, add MFA; secure sessions, JWTs and CSRF; enforce object-level authorisation |
| 4. Data protection | Use AEAD and KMS; manage secrets; minimise data and scrub logs |
| 5. Common flaws | Prevent SSRF, traversal and upload attacks; avoid unsafe deserialisation; harden configuration |
| 6. Secure SDLC | Combine SAST, SCA, DAST and reviews; run DevSecOps and vulnerability management |

## Review an application end to end

Before the quiz, review a small course-booking API (FastAPI, PostgreSQL, deployed in containers):

- **Threat model**: DFD with browser, API, database, payment provider and email service; STRIDE at each boundary; top risks: IDOR on bookings, credential stuffing, payment webhook spoofing.
- **Input**: Pydantic models with strict types and limits; SQLAlchemy with bound parameters; no shell calls; JSON responses only.
- **Auth**: Argon2id hashes, breached-password check, rate-limited login, passkeys or TOTP for staff; session cookies `__Host-`, `Secure`, `HttpOnly`, `SameSite=Lax`; CSRF tokens for cookie-authenticated forms.
- **Access control**: `booking.user_id == current_user.id` enforced in the repository layer; admin routes behind role checks; tests per role.
- **Data**: TLS everywhere; secrets from the platform's secret store; personal data minimised and scrubbed from logs; retention job.
- **Integrations**: webhook signatures verified with HMAC and timestamps; outbound calls only to the payment and email providers' hosts.
- **Supply chain and config**: lock file with hashes, Dependabot, pinned CI actions, signed images, non-root containers, security headers, generic errors.
- **Testing**: Semgrep, pip-audit, Gitleaks in CI; ZAP baseline on staging; security tests for access control and cookies; a security.txt.

## Where to go next

- **Courses here:** Security Operations and Incident Response, Cloud Security, Identity and Access Management, Reverse Engineering Fundamentals, Web APIs with Python and FastAPI.
- **Practice:** OWASP Juice Shop and WebGoat (deliberately vulnerable apps), PortSwigger Web Security Academy (free labs), secure code review exercises, CTF web challenges.
- **Certifications:** for example CSSLP (ISC2), GIAC GWEB, OSWE, or vendor DevSecOps certifications.

## Key terms

- **OWASP Top 10 / ASVS:** Awareness list / verification standard.
- **STRIDE:** Threat categories for threat modelling.
- **Parameterised query:** Separating SQL code from data.
- **AEAD:** Authenticated encryption.
- **DevSecOps:** Security integrated into delivery pipelines.
