---
title: Security patterns and anti-patterns
module: 5
position: 2
minutes: 30
objectives:
  - Apply common security architecture patterns
  - Recognise anti-patterns in designs
  - Choose patterns for given requirements
skills: [security-architecture-design]
sources:
  - title: "Open Security Architecture: patterns"
    url: https://www.opensecurityarchitecture.org/
  - title: "Microsoft Azure Architecture Center: security design patterns"
    url: https://learn.microsoft.com/en-us/azure/well-architected/security/design-patterns
  - title: "OWASP Cheat Sheet Series"
    url: https://cheatsheetseries.owasp.org/
---

## Why this matters

Most security problems are variations on a few themes, and so are their solutions. Patterns give names to proven designs ("put a gatekeeper in front", "use a valet key for uploads"), so architects can propose them quickly and teams can recognise them. Anti-patterns are the recurring mistakes; spotting them in a design review saves months of incident response later.

## Useful patterns

| Pattern | Problem | Solution |
|---|---|---|
| **Gatekeeper / API gateway** | Many services each exposed and each validating requests | One hardened entry point that authenticates, validates and forwards |
| **Valet key** | Clients upload or download large files through the app | Short-lived, scoped, signed URLs (presigned URLs) give direct, limited storage access |
| **Backend for frontend** | Tokens exposed in browsers | Server-side component holds tokens; browser gets a secure cookie |
| **Sidecar / service mesh** | Every service implements mTLS and policies | A proxy next to each service handles mTLS, identity and policy |
| **Bastion / jump host** | Admin access from anywhere | Single hardened, monitored entry point for administration |
| **Tokenisation vault** | Sensitive values spread across systems | Store real values in one vault, use tokens elsewhere |
| **Break-glass** | Emergency access when normal paths fail | Sealed, monitored emergency accounts with post-use review |
| **Data diode / one-way transfer** | Critical networks must send data out without accepting input | One-way hardware or strictly controlled push |
| **Quarantine and sanitise** | Untrusted files enter the organisation | Scan, sandbox, convert (content disarm and reconstruction) before release |
| **Secrets broker** | Static secrets in configuration | Dynamic, short-lived credentials issued at runtime |
| **Federated identity** | Separate accounts in each system | Central IdP with SSO and provisioning |

## Anti-patterns

| Anti-pattern | Why it's dangerous | Better |
|---|---|---|
| **Hard shell, soft centre** | Strong perimeter, flat trusted inside | Segmentation, zero trust |
| **God account / shared admin** | One credential compromises everything, no accountability | Named, tiered, just-in-time admin |
| **Security by obscurity** | Hidden URLs or secret algorithms as the control | Real authentication and open, standard crypto |
| **Client-side enforcement** | Checks only in the UI or mobile app | Enforce on the server |
| **Secrets in code** | Leaks via repositories, images, logs | Secrets manager, workload identity |
| **Trusting the internal network** | Internal APIs without authentication | Authenticate every call (mTLS, tokens) |
| **Logging sensitive data** | Logs become a data leak | Mask and minimise |
| **Single point of security failure** | One IdP, one key, one admin path, unprotected | Harden, monitor and plan recovery for tier-0 components |
| **Bolt-on security** | Controls added after launch | Security requirements and threat models at design time |
| **Exceptions forever** | "Temporary" firewall rules and exemptions never expire | Expiry dates and reviews for every exception |

## Choosing patterns

Start from the requirement and threat: "users upload 2 GB videos" → valet key with size limits, content-type checks and a quarantine step; "partners call our APIs" → gatekeeper with per-partner credentials and quotas; "factory network must report production data to ERP without being reachable" → data diode or a push-only replication through an industrial DMZ. Combine patterns, but keep the design as simple as possible (economy of mechanism).

## Common mistakes

- **Applying a pattern by name** without its essential properties (presigned URLs valid for a week aren't a valet key).
- **Too many layers** nobody understands.
- **Ignoring operational cost** (a service mesh needs skills to run).
- **Patterns without monitoring** (break-glass accounts that are never checked).
- **Copying patterns** from contexts with different threats.

## Try it

Which pattern or anti-pattern applies? (a) "Admins RDP from their laptops directly to servers using one shared 'admin' account." (b) "Our mobile app hides the admin menu for normal users." (c) "Customers download invoices via a link valid for 5 minutes, generated after login." (d) "The SCADA network sends readings to the office network; nothing can be sent back."

Possible answer: (a) anti-patterns: god/shared account and no bastion → named tiered accounts with just-in-time elevation through a bastion; (b) client-side enforcement → enforce admin authorisation on the server; (c) valet key pattern (short-lived, scoped signed URL), good; (d) data diode / one-way transfer pattern, good.

## Summary

- Patterns (gatekeeper, valet key, BFF, sidecar, bastion, tokenisation, break-glass, data diode, quarantine, secrets broker, federation) are proven solutions to recurring problems.
- Anti-patterns (hard shell soft centre, god accounts, obscurity, client-side enforcement, secrets in code, trusting the internal network, logging sensitive data, single points of failure, bolt-on security, permanent exceptions) recur in reviews.
- Choose patterns from requirements and threats, keep their essential properties, and keep designs simple.

## Key terms

- **Security pattern:** A reusable solution to a recurring security design problem.
- **Anti-pattern:** A common but harmful design approach.
- **Valet key:** A short-lived, scoped token giving direct resource access.
- **Data diode:** A device or design allowing data flow in one direction only.
- **Content disarm and reconstruction:** Rebuilding files without potentially malicious content.
