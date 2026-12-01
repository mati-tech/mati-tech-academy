---
title: The CIA triad
module: 1
position: 2
minutes: 25
objectives:
  - Explain confidentiality, integrity and availability with examples
  - Classify incidents by which property they affect
  - Match common controls to the property they protect
  - Explain authentication, authorisation and accountability
skills: [security-principles]
sources:
  - title: "NIST CSRC Glossary: confidentiality, integrity, availability"
    url: https://csrc.nist.gov/glossary
  - title: "NIST SP 800-12 Rev. 1: An Introduction to Information Security"
    url: https://csrc.nist.gov/pubs/sp/800/12/r1/final
---

## Why this matters

"Is it secure?" is too vague to answer. Security professionals break it down into three questions that cover almost every problem: can the wrong people **see** it, can it be **changed** wrongly, and can the right people **use** it when they need to? This model, the **CIA triad**, is the first tool you use to describe an incident, choose a control or design a system.

## Confidentiality: only the right people can see it

Information is disclosed only to people and systems authorised to see it.

- **Breaches:** a database of customers' emails and passwords leaks; someone reads a colleague's screen; a laptop with unencrypted files is stolen; a document is shared by link with "anyone".
- **Controls:** access control and permissions, encryption, MFA, classifying data (public, internal, confidential), privacy screens, need-to-know.

## Integrity: it hasn't been changed wrongly

Information and systems are accurate and complete, and only changed in authorised ways.

- **Breaches:** an attacker changes the bank account number on an invoice; malware modifies a program; a bug corrupts records; a student edits their grade in a badly protected system.
- **Controls:** permissions on who can change what, hashes and digital signatures to detect changes, database constraints and transactions (the SQL course), version control, audit logs, input validation.

## Availability: it works when it's needed

Systems and data are accessible to authorised users when they need them.

- **Breaches:** ransomware encrypts every file; a flood of traffic (a **DDoS** attack) takes a website offline; a server's disk fails with no backup; a power cut.
- **Controls:** backups (tested!), redundancy (spare servers, RAID disks), DDoS protection services, capacity planning, updates, incident response plans.

## Classifying incidents

Most incidents affect one property mainly, some affect several:

| Incident | Main property affected |
| --- | --- |
| Customer database published online | Confidentiality |
| Fake email changes a supplier's bank details in the payment system | Integrity |
| Website down for hours under a flood of traffic | Availability |
| Ransomware encrypts files **and** threatens to publish copies | Availability **and** confidentiality |
| A shoulder-surfer reads a password | Confidentiality (and then anything that password protects) |

> [!TIP]
> Controls can pull against each other. Encrypting everything protects confidentiality, but if the encryption key is lost, the data is unavailable forever. Strict lockouts after failed logins protect accounts, but an attacker can lock everyone out on purpose. Good security balances all three for the situation.

## Authentication, authorisation, accountability

Three more terms you'll use constantly, often called **AAA**:

| Term | Question | Example |
| --- | --- | --- |
| **Authentication** | Who are you, really? | Password plus a code from your phone |
| **Authorisation** | What are you allowed to do? | Students can read lessons; teachers can edit them |
| **Accountability** (auditing) | Who did what, and when? | A log entry: "teacher anna changed lesson 12 at 14:03" |

Authentication comes first: there's no point checking what someone may do until you know who they are. Authorisation follows the **principle of least privilege** (from the SQL course): give each person only the access they need. Accountability needs logs, which you'll meet in module 3.

Two related ideas: **authenticity** (a message really comes from who it claims to) and **non-repudiation** (someone can't later deny an action they took, for example because they signed it digitally).

## Try it

1. For each, name the main CIA property affected: a teacher's grade book is deleted with no backup; a student finds the exam answers on a shared drive; a hacker changes a product's price in an online shop to 0.01.
2. Choose one service you use daily (email, online banking, a school system). For each CIA property, describe one thing that would go wrong if it failed and one control that protects it.
3. Give an example where improving one property weakens another.
4. In this Academy, give an example each of authentication, authorisation and accountability.

## Summary

- Confidentiality: only authorised people can see information.
- Integrity: information and systems are changed only in authorised ways and stay accurate.
- Availability: systems and data work when needed.
- Incidents and controls can be classified by the property they affect; controls must balance all three.
- Authentication (who), authorisation (what they may do) and accountability (who did what) work together.

## Key terms

- **Confidentiality:** Protecting information from unauthorised disclosure.
- **Integrity:** Protecting information and systems from unauthorised or accidental change.
- **Availability:** Ensuring systems and data are accessible when needed.
- **DDoS:** A distributed denial-of-service attack that overwhelms a service with traffic from many machines.
- **Authentication:** Verifying identity.
- **Authorisation:** Deciding what an authenticated identity may do.
