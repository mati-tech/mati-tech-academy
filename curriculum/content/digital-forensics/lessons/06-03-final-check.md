---
title: Final check
module: 6
position: 3
minutes: 40
objectives:
  - Review the main ideas of the whole course
  - Plan a forensic investigation
  - Show the course outcomes in a final quiz
skills: [forensic-evidence-handling, forensic-artefact-analysis, forensic-timeline-reporting]
sources:
  - title: "NIST SP 800-86: Guide to integrating forensic techniques into incident response"
    url: https://csrc.nist.gov/pubs/sp/800/86/final
  - title: "SANS digital forensics and incident response resources"
    url: https://www.sans.org/digital-forensics-incident-response/
  - title: "NIST Computer Forensics Tool Testing (CFTT) program"
    url: https://www.nist.gov/itl/ssd/software-quality-group/computer-forensics-tool-testing-program-cftt
---

## Why this matters

You've followed digital evidence from the moment of seizure to the witness box: preserving and acquiring it, reading file systems, recovering deleted data, interpreting operating system, memory, network, email, browser, mobile and cloud artefacts, recognising anti-forensics, building timelines and reporting. This lesson pulls these together into an investigation plan and ends with the final quiz.

## The course in one page

| Module | Key ideas |
|---|---|
| 1. Foundations | The forensic process; authority and impartiality; hashes and chain of custody; order of volatility and verified acquisition |
| 2. File systems | Names, metadata and content; deleted data and carving; MAC(B) times, embedded metadata and timestomping |
| 3. OS artefacts | Windows execution, file access, USB and logon artefacts; Linux logs, histories and persistence; super timelines in UTC |
| 4. Memory, network, apps | Volatility and in-memory evidence; pcaps, flows, DNS tunnelling and beaconing; email headers and browser databases |
| 5. Specialised | Mobile extraction and app databases; cloud logs and snapshots; anti-forensics and reporting limits |
| 6. Practice | Correlating independent sources; facts versus interpretation; defensible reports and testimony |

## Worked example: an investigation plan

**Situation:** a hospital's finance server (Windows Server, on premises) and a staff member's laptop are suspected in a fraud involving altered invoices; the case may go to court.

1. **Authority and scope**: written instruction from legal counsel; questions: were invoices altered, when, from which account and device? Health data out of scope except where needed; privacy officer informed.
2. **Preservation**: legal hold on email and finance system logs; request backups from before the suspected period; photograph and document devices.
3. **Acquisition**: memory then disk image of the laptop (write blocker for the disk, SHA-256 verified); the server imaged during a maintenance window or via snapshot; export application audit logs, Security event logs, database transaction logs; chain of custody for all items.
4. **Examination**: finance application audit trail and database records for invoice changes; Windows logons (4624 types), RDP logs, program execution, file access and USB history on both machines; email for related communications; backups to compare earlier versions of the invoices.
5. **Timeline**: merge all sources in UTC with clock offsets recorded; pivot on each altered invoice.
6. **Analysis**: corroborate each claim with independent sources; consider alternatives (shared accounts, remote access by others, malware).
7. **Reporting**: numbered findings with sources, methods and tool versions, limitations, peer review, and preparation for testimony.

## Common mistakes

- **Acquiring before securing authority.**
- **Skipping memory** on running systems.
- **Single-source findings** and unlabelled interpretations.
- **Time zone and clock errors** in timelines.
- **Reports without limitations.**

## Try it

Write a seven-step plan for this case: a school's administrator account was used to change exam grades in the student information system (a cloud SaaS) at 23:40 on a Sunday.

Possible answer: (1) authority and scope from the school's leadership and legal advisor; (2) preserve SaaS audit logs (export, extend retention), identity provider sign-in logs and email; (3) acquire the administrator's workstation (memory and disk) and any device used to sign in, with custody records; (4) examine sign-in logs for IP, device and MFA details at 23:40, grade change records (old and new values), and workstation artefacts (browser history, sessions, remote access tools); (5) build a UTC timeline including the admin's known whereabouts; (6) consider alternatives: stolen credentials, shared passwords, session hijacking via malware; (7) report findings with sources, limitations and recommendations (MFA, alerts on grade changes).

## Where to go next

- Courses here: Malware Analysis in a Safe Lab (analysing the binaries you recover), Security Operations and Incident Response (DFIR in a SOC), Cloud Security (deeper cloud logging and controls), Network Security and Monitoring (capturing the traffic investigations need), Reverse Engineering Fundamentals.
- Practice: work through public forensic challenges (for example NIST's CFReDS data sets and DFIR community CTFs) with Autopsy, Volatility and Wireshark in a lab VM.

## Summary

- Sound forensics rests on authority, integrity (hashes, custody), the order of volatility and verified acquisition.
- Evidence comes from file systems, OS, memory, network, email, browser, mobile and cloud sources, each with its own formats and traps.
- Timelines, corroboration, honest limitations and clear reports turn artefacts into defensible conclusions.

## Key terms

- **Investigation plan:** A document setting authority, scope, questions, sources and methods.
- **Legal hold:** An instruction to preserve relevant data.
- **CFReDS:** NIST's Computer Forensic Reference Data Sets for practice and tool testing.
- **Tool validation:** Testing that forensic tools produce correct results.
- **Corroboration:** Support from independent sources.
