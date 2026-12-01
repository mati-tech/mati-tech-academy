---
title: Threat modeling basics
module: 1
position: 3
minutes: 30
objectives:
  - Answer the four questions of threat modeling for a simple system
  - Draw a data flow diagram with trust boundaries
  - Use STRIDE to list threats systematically
  - Prioritise threats and choose mitigations
skills: [security-principles]
sources:
  - title: "OWASP Threat Modeling Cheat Sheet"
    url: https://cheatsheetseries.owasp.org/cheatsheets/Threat_Modeling_Cheat_Sheet.html
  - title: "Threat Modeling Manifesto"
    url: https://www.threatmodelingmanifesto.org/
  - title: "Microsoft Learn: Threat Modeling Tool threats (STRIDE)"
    url: https://learn.microsoft.com/en-us/azure/security/develop/threat-modeling-tool-threats
---

## Why this matters

Fixing a security flaw in a design document costs a conversation. Fixing it after the system is built costs weeks; after a breach, it can cost the company. **Threat modeling** is the habit of thinking like an attacker **before** you build: looking at a system, asking what could go wrong, and deciding what to do about it. You don't need to be a security expert to do it; you need a structured way of asking questions.

## The four questions

The Threat Modeling Manifesto, written by experienced practitioners, sums the process up in four questions:

1. **What are we working on?** Draw the system.
2. **What can go wrong?** List threats.
3. **What are we going to do about it?** Choose mitigations.
4. **Did we do a good enough job?** Review and repeat when the system changes.

We'll walk through them for a small system: a **homework submission site** where students log in and upload files, and teachers download and grade them.

## 1. What are we working on? A data flow diagram

A **data flow diagram (DFD)** shows the parts of a system and how data moves between them. It uses a few simple shapes:

| Element | Means | In our system |
| --- | --- | --- |
| External entity | A person or system outside your control | Student, teacher |
| Process | Code that handles data | The web application |
| Data store | Where data rests | Database (users, grades), file storage (uploads) |
| Data flow | Data moving, shown as an arrow | Login details, uploaded files, grades |
| **Trust boundary** | A line where the level of trust changes | Between the internet and the server; between the app and the database |

```text
                  ┊ trust boundary: internet / our server
  [Student] ──login, upload──▶┊──▶ ( Web app ) ──▶ [ Database ]
  [Teacher] ──login, grades──▶┊         │
                              ┊         └────────▶ [ File storage ]
```

Data crossing a **trust boundary** deserves the most attention: everything arriving from the internet could come from an attacker.

## 2. What can go wrong? STRIDE

Staring at a diagram and "thinking of attacks" misses things. **STRIDE**, created at Microsoft, gives six prompts. Each is the opposite of a security property:

| Threat | Violates | Question to ask | Example in our system |
| --- | --- | --- | --- |
| **S**poofing | Authenticity | Can someone pretend to be someone else? | A student logs in as a teacher with a guessed password |
| **T**ampering | Integrity | Can data be changed without permission? | A student changes their grade by editing a web request |
| **R**epudiation | Non-repudiation | Can someone deny doing something? | A student claims they uploaded on time; there's no log to check |
| **I**nformation disclosure | Confidentiality | Can data leak to the wrong people? | Students can download each other's homework by changing a number in the URL |
| **D**enial of service | Availability | Can the system be made unavailable? | Someone uploads huge files until the disk is full, just before a deadline |
| **E**levation of privilege | Authorisation | Can someone gain more rights than they should? | A student opens the teacher's grading page directly and it works |

Go through each element and each data flow, especially across trust boundaries, and ask all six questions.

## 3. What are we going to do about it?

Prioritise first, with likelihood × impact from lesson 1.1, then pick a treatment for each threat:

| Threat | Likelihood | Impact | Mitigation |
| --- | --- | --- | --- |
| Students download each other's files by changing the URL | 4 | 4 | Check on every download that the file belongs to the logged-in student, or that the user is a teacher of that class |
| Grade changed through an edited request | 3 | 5 | Check the user's role on the server for every grading action; never trust hidden form fields |
| Teacher account guessed | 3 | 5 | Long passwords, MFA for teachers, limit login attempts |
| Disk filled by huge uploads | 3 | 3 | Maximum file size and a quota per student |
| No proof of upload time | 3 | 2 | Log every upload with user, file and server time; show the student a receipt |

Notice how many threats are solved by **checking authorisation on the server for every request**. That single habit prevents a whole class of problems, which is why "broken access control" tops the OWASP list you'll meet in module 4.

## 4. Did we do a good enough job?

- Did we cover every element and every flow across a trust boundary?
- Does every high-priority threat have a mitigation, an owner and a way to test it?
- Repeat the model when the system changes: a new feature (say, peer review of homework) brings new threats.

Threat models live with the project: a page in the documentation that's updated, not a one-off report.

> [!TIP]
> Free tools exist, such as the OWASP Threat Dragon and Microsoft Threat Modeling Tool, but a whiteboard or paper works fine. The value is in the questions, not the drawing.

## Try it

1. Draw a DFD for a simple online shop: customers, the website, a payment provider, the database. Mark the trust boundaries.
2. Use STRIDE to find at least one threat per letter.
3. Score your threats and choose mitigations for the top three.
4. The homework site adds a feature: students can comment on each other's work. List two new threats it introduces.

## Summary

- Threat modeling asks: what are we working on, what can go wrong, what will we do about it, did we do enough?
- A DFD shows entities, processes, stores, flows and trust boundaries; flows crossing boundaries need the most care.
- STRIDE: Spoofing, Tampering, Repudiation, Information disclosure, Denial of service, Elevation of privilege.
- Prioritise with likelihood × impact; check authorisation on the server for every request.
- Update the model whenever the system changes.

## Key terms

- **Threat model:** A structured description of a system, what could go wrong, and the planned mitigations.
- **Data flow diagram:** A diagram of a system's entities, processes, data stores and data flows.
- **Trust boundary:** A line in a system where the level of trust changes, such as between the internet and a server.
- **STRIDE:** A mnemonic for six threat categories.
- **Mitigation:** A measure that reduces the likelihood or impact of a threat.
