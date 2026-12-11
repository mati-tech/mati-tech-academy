---
title: DNS security
module: 3
position: 2
minutes: 25
objectives:
  - Explain why DNS is a target and a source of evidence
  - Recognise DNS spoofing, hijacking, tunnelling and lookalike domains
  - Describe DNSSEC, DNS over TLS and DNS over HTTPS
  - Use DNS logs and filtering for defence
skills: [system-network-defense, network-traffic-analysis]
sources:
  - title: "ICANN: DNSSEC – What Is It and Why Is It Important?"
    url: https://www.icann.org/resources/pages/dnssec-what-is-it-why-important-2019-03-05-en
  - title: "CISA: Protective DNS"
    url: https://www.cisa.gov/resources-tools/services/protective-domain-name-system-resolver
  - title: "dig(1) manual page"
    url: https://linux.die.net/man/1/dig
---

## Why this matters

Almost every connection begins with a DNS lookup. If attackers control the answer, they control where users go. Malware also uses DNS to find its servers and sometimes to sneak data out. And because almost everything uses DNS, **DNS logs are one of the best sources of evidence** a defender has.

## Attacks on and through DNS

| Attack | How it works | Defence |
| --- | --- | --- |
| **Spoofing / cache poisoning** | Forged answers stored by a resolver send users to the wrong IP | Randomised ports and IDs (standard today), DNSSEC validation |
| **Domain hijacking** | Attacker takes over the registrar account and changes the records | MFA and registrar lock on domain accounts; monitor records |
| **Local resolver changes** | Malware or a compromised router changes which DNS server a device uses | Force DNS through approved resolvers; block outbound port 53 to others |
| **Lookalike domains (typosquatting)** | `rnicrosoft.com`, `paypa1.com` used for phishing | User awareness, protective DNS, monitoring new registrations of similar names |
| **DNS tunnelling** | Data hidden in query names, such as `aGVsbG8.t.evil.example` | Watch for long, random-looking names and unusual volumes of TXT or NULL queries to one domain |
| **Open resolvers in DDoS** | Your resolver answers anyone and amplifies attacks | Only answer your own networks |

## Securing DNS

- **DNSSEC** adds signatures to DNS records, so a validating resolver can detect forged answers. It protects **integrity**, not privacy. Check with `dig +dnssec example.com`; an `ad` (authenticated data) flag in the answer from a validating resolver means the answer was validated.
- **DNS over TLS (DoT, port 853)** and **DNS over HTTPS (DoH, port 443)** encrypt queries between client and resolver, protecting **privacy** on the network path.
- In companies, there's a tension: encrypted DNS sent straight from browsers to public resolvers bypasses the company's DNS logging and filtering. The usual approach is to run (or choose) an approved resolver that supports encryption, configure devices to use it, and block other resolvers.
- **Protective DNS** resolvers refuse to resolve known malicious domains and log attempts; this is cheap and effective.

## Looking at DNS

```bash
dig example.com A +short        # IPv4 address
dig example.com MX              # mail servers
dig -x 93.184.215.14            # reverse lookup
dig @1.1.1.1 example.com        # ask a specific resolver
```

In logs or captures, suspicious patterns include: a host querying thousands of unique subdomains of one domain; very long labels full of random characters; many failed lookups (NXDOMAIN) for random-looking names, typical of malware's domain generation algorithms (DGA); and newly registered domains.

## Common mistakes

- **Registrar accounts without MFA**: one stolen password moves your whole domain.
- **Allowing any device to use any DNS server**, losing visibility.
- **Not logging DNS queries** at the resolver.
- **Thinking DNSSEC encrypts** queries (it doesn't) or that DoH alone stops malware (it can hide it).

## Try it

Which of these queries from one laptop deserve investigation, and why?

```text
www.google.com
mail.company.example
q3l9vb0x2kz7a1p0d8sjw4e6r5t2y9u1i3o7p.updates-cdn.example
xk2fhq.net (NXDOMAIN), pq9zzt.org (NXDOMAIN), lm4cba.info (NXDOMAIN) ... 200 more within a minute
```

Possible answer: the long random label under one domain may be DNS tunnelling; hundreds of failed lookups for random short domains suggest malware using a DGA. The first two look normal.

## Summary

- Controlling DNS answers means controlling where users go; DNS is also great evidence.
- Threats: spoofing, hijacking, resolver changes, lookalike domains, tunnelling, open resolvers.
- DNSSEC protects integrity; DoT and DoH protect privacy; protective DNS blocks known-bad domains.
- Log DNS centrally and watch for long random names, NXDOMAIN storms and new domains.

## Key terms

- **Resolver:** The DNS server that looks up answers for clients.
- **Cache poisoning:** Getting a resolver to store a forged answer.
- **DNSSEC:** Signed DNS records that allow validation of answers.
- **DoT / DoH:** DNS encrypted with TLS or carried over HTTPS.
- **DNS tunnelling:** Hiding data or commands inside DNS queries and answers.
