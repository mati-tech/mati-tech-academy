---
title: Final check
module: 6
position: 3
minutes: 30
objectives:
  - Review the main ideas of the whole course
  - "Assess an organisation's identity security"
  - Show the course outcomes in a final quiz
skills: [identity-authentication, access-control-design, identity-security-operations]
sources:
  - title: "NIST SP 800-63-4: Digital Identity Guidelines"
    url: https://pages.nist.gov/800-63-4/
  - title: "CISA Zero Trust Maturity Model"
    url: https://www.cisa.gov/zero-trust-maturity-model
---

## You've reached the end

You can now design, run and defend identity systems: explain the four As and the identity lifecycle; store passwords correctly; deploy MFA and passkeys; integrate apps with SAML, OAuth 2.0 and OpenID Connect and validate tokens; work with directories, LDAP and Kerberos; design RBAC and ABAC with least privilege and separation of duties; manage privileged access, cloud IAM and workload identities; automate provisioning with SCIM; detect identity attacks; and apply zero trust with conditional access. The final quiz checks the ideas; the capstone asks you to secure a real environment.

## Review: what you can now do

| Module | You can… |
| --- | --- |
| 1. Foundations | Explain IAM's scope; separate identification, authentication, authorisation and accounting; run joiner–mover–leaver |
| 2. Authentication | Apply NIST password guidance and slow hashing; choose MFA; explain passkeys; validate SAML |
| 3. Modern protocols | Use the code flow with PKCE; validate JWTs; query directories; explain Kerberos |
| 4. Authorisation | Combine RBAC and ABAC; enforce SoD; run reviews; apply PAM and tiering |
| 5. Cloud and machines | Write and evaluate cloud policies; use workload federation and secrets managers; provision with SCIM |
| 6. Defending identity | Detect spraying, impossible travel and MFA fatigue; respond to compromise; design conditional access |

## Assess an organisation

Before the quiz, think through a quick assessment of a 300-person company: SSO covers 60% of apps, MFA uses SMS, 22 people are Domain Admins, leavers are disabled by ticket within a week, CI uses static AWS keys, and nobody reviews access.

Priorities: (1) MFA for everyone with number matching, phishing-resistant MFA for admins, block legacy authentication; (2) cut Domain Admins to a handful with separate admin accounts and JIT; (3) HR-driven automatic leaver processing with SCIM and session revocation; (4) bring the remaining apps under SSO; (5) replace CI keys with OIDC federation; (6) start quarterly reviews of privileged and sensitive access; (7) alert on spraying, impossible travel and privileged group changes.

## Where to go next

- **Courses here:** Cloud Security, Security Operations and Incident Response, Secure Coding and Application Security, Windows and Active Directory Administration.
- **Certifications:** Microsoft SC-300 (Identity and Access Administrator), Okta Certified Professional, CISSP (domain 5), AWS Certified Security – Specialty.
- **Practice:** run Keycloak locally and connect an app with OIDC; build a small AD lab; try the AWS IAM policy simulator.

## Key terms

- **IAM:** Controlling who and what can access which resources.
- **MFA:** Authentication with factors from different categories.
- **OpenID Connect:** The login layer on OAuth 2.0.
- **Least privilege:** Minimum access for the minimum time.
- **Zero trust:** No implicit trust; verify every request.
