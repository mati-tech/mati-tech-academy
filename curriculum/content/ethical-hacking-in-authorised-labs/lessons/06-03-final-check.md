---
title: Final check
module: 6
position: 3
minutes: 40
objectives:
  - Review the main ideas of the whole course
  - Plan an authorised test
  - Show the course outcomes in a final quiz
skills: [pentest-planning, pentest-discovery-exploitation, pentest-reporting]
sources:
  - title: "NIST SP 800-115: Technical guide to information security testing and assessment"
    url: https://csrc.nist.gov/pubs/sp/800/115/final
  - title: "OWASP Web Security Testing Guide"
    url: https://owasp.org/www-project-web-security-testing-guide/
  - title: "MITRE ATT&CK"
    url: https://attack.mitre.org/
---

## Why this matters

You've followed the whole professional cycle of ethical hacking: authorisation and scope, safe labs, reconnaissance, scanning and vulnerability assessment, web, password, Linux and Active Directory weaknesses, social engineering, cloud and APIs, purple teaming and reporting. This lesson ties it into a test plan and ends with the final quiz.

## The course in one page

| Module | Key ideas |
|---|---|
| 1. Foundations | Authorisation and law; scope and rules of engagement; isolated, resettable labs |
| 2. Recon and scanning | Passive recon (DNS, CT logs); safe scanning and banners; CVE matching, CVSS and verification |
| 3. Web | Mapping and proxies; injection and its real fixes; authentication and access control (IDOR) |
| 4. Systems | Online and offline password attacks; Linux misconfigurations; AD attack paths and tiering |
| 5. Wider surfaces | Ethical social engineering; API and cloud configuration testing; purple teaming with ATT&CK |
| 6. Practice | Chaining findings; prioritising fixes; clear, reproducible reports |

## Worked example: a test plan

**Situation:** a university wants to know whether its new student portal (web and mobile API, hosted in a public cloud) is ready to launch.

1. **Authorisation and scope**: signed by the CIO; staging environment `portal-staging.uni.example` and its API; cloud account read-only review; production and the identity provider excluded; two weeks; test accounts for student, lecturer and admin.
2. **Rules**: no denial of service, no real student data (staging uses synthetic data), daily status, stop word, critical findings reported within an hour.
3. **Recon**: CT logs and DNS for related hosts (ask about anything outside scope); the mobile app's API endpoints from traffic and the OpenAPI file.
4. **Testing**: WSTG categories; BOLA and function-level checks across the three roles; injection in search and filters; file uploads; session and token handling; rate limits on login and password reset.
5. **Cloud review**: IAM policies, storage exposure, logging (Prowler or ScoutSuite).
6. **Purple element**: share times with the SOC to check which tests were detected.
7. **Report and retest**: executive summary for the launch decision, reproducible findings, roadmap, retest before go-live.

## Common mistakes

- **Starting before authorisation is signed.**
- **Treating tools' output as findings.**
- **Missing access control tests across roles.**
- **Harmful proofs** where a gentle one would do.
- **Reports that executives can't act on.**

## Try it

Write a five-line plan for an authorised test of a small company's office Wi-Fi and file server.

Possible answer: (1) signed authorisation and scope: SSIDs, the file server's IP, dates, no deauthentication attacks without agreement; (2) recon: SSIDs, encryption (WPA2/WPA3), guest network separation, captured handshake only with permission; (3) test guest-to-office isolation and the file server's shares, permissions and patch level from a normal user account; (4) check password strength of Wi-Fi and server accounts against breached lists (offline, results protected); (5) report with prioritised fixes (WPA3 or strong PSK, guest isolation, least-privilege shares, patching) and a retest.

## Where to go next

- Courses here: Secure Coding and Application Security (fix what you find), Security Operations and Incident Response (the defender's side), Reverse Engineering Fundamentals and Malware Analysis in a Safe Lab (understanding attacker tools), Cloud Security, Identity and Access Management, Digital Forensics.
- Practice: PortSwigger Web Security Academy (free), Hack The Box and TryHackMe learning paths, OWASP Juice Shop, and bug bounty programmes once you're confident with their rules.
- Certifications to consider: OSCP (OffSec), PNPT (TCM Security), eJPT (INE), CREST CRT, and BSCP (PortSwigger) for web.

## Summary

- Ethical hacking depends on authorisation, careful scope, safe methods and honest reporting.
- Technical work moves from recon and scanning to validating web, credential, system, directory, cloud and human weaknesses.
- Its value comes from fixes and detections: chain findings, prioritise, work with defenders and retest.

## Key terms

- **Test plan:** The document setting objectives, scope, rules and methods for a test.
- **Go-live:** The moment a system is launched for real users.
- **Bug bounty:** A programme rewarding researchers for reporting vulnerabilities under rules.
- **Retest letter:** Confirmation that fixes were verified.
- **Rules of engagement:** Agreed rules for how a test is conducted.
