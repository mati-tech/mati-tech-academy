---
title: "Case study: an internal penetration test"
module: 6
position: 1
minutes: 45
objectives:
  - Follow a test from kickoff to debrief
  - Chain findings into an attack path
  - Prioritise remediation
skills: [pentest-discovery-exploitation, pentest-reporting]
sources:
  - title: "NIST SP 800-115: Technical guide to information security testing and assessment"
    url: https://csrc.nist.gov/pubs/sp/800/115/final
  - title: "CISA: Red team shares key findings to improve monitoring and hardening (AA23-059A)"
    url: https://www.cisa.gov/news-events/cybersecurity-advisories/aa23-059a
  - title: "MITRE ATT&CK Enterprise matrix"
    url: https://attack.mitre.org/matrices/enterprise/
---

## Why this matters

Individual techniques make sense only inside a whole engagement: planning, discovery, chaining small weaknesses into a serious path, deciding when to stop, and explaining results so the organisation fixes the right things first. This case study follows a realistic internal test (a composite of common findings, similar to those CISA describes in its published red team advisories) from kickoff to debrief.

## The engagement

**Client:** a logistics company with 800 staff. **Objective:** "If an attacker gets onto one office laptop (for example through phishing), can they reach the customer database or take control of the domain?" **Type:** internal grey box, one standard user account and a laptop on the office network, two weeks, SOC informed but not told the schedule (detection is measured too). **Excluded:** warehouse automation network, production database writes, denial of service.

## What happened

| Day | Activity | Finding |
|---|---|---|
| 1 | Kickoff, scope check, laptop on the network | — |
| 1–2 | Host discovery and scanning of in-scope ranges | 1,140 hosts; SMB signing not required on 92% |
| 2 | LLMNR/NBT-NS poisoning (agreed in RoE) captures a NetNTLMv2 hash of `j.morgan` | Legacy name resolution enabled |
| 3 | Hash cracked offline in 40 minutes: `Logistics2024!` | Weak password, no breached-password check |
| 3 | BloodHound: `j.morgan` is local admin on 60 workstations via the IT-SUPPORT group | Over-broad admin rights |
| 5 | On one of those workstations, a backup administrator's session; Kerberoastable `svc_backup` cracked | Tier 0 credentials exposed on workstations |
| 6 | `svc_backup` is a member of Backup Operators: can read the domain controller's database | Path to domain compromise, demonstrated by reading one test object's attributes |
| 7 | Customer database server reachable with `svc_backup`'s rights; record count read (2.1 million) | Objective reached |
| 8–9 | Purple team review with the SOC | Poisoning and spraying not detected; LSASS access alerted on day 5 but closed as false positive |
| 10 | Debrief, draft report | — |

## Prioritising remediation

Many findings, but which fixes break the most paths? The example scores each finding by how many of the attack steps it would have prevented and by effort, a simple way to order the remediation plan:

```python
findings = {  # finding: (steps in the chain it breaks, effort 1 = low .. 3 = high)
    "Disable LLMNR/NBT-NS via Group Policy": ({"initial credential capture"}, 1),
    "Block breached/common passwords, 14+ char minimum": ({"initial credential capture", "service account cracked"}, 2),
    "Remove IT-SUPPORT local admin on all workstations; LAPS": ({"lateral movement to 60 workstations"}, 2),
    "Tier 0 accounts never log on to workstations": ({"Tier 0 credentials exposed"}, 2),
    "gMSA for svc_backup, remove from Backup Operators": ({"service account cracked", "domain database readable"}, 2),
    "Require SMB signing everywhere": ({"relay attacks (not used, but possible)"}, 2),
    "Tune SOC: LSASS access alerts escalated, spraying rule": ({"detection gap"}, 1),
}
chain = ["initial credential capture", "lateral movement to 60 workstations", "Tier 0 credentials exposed",
         "service account cracked", "domain database readable"]
ranked = sorted(findings.items(), key=lambda kv: (-len(kv[1][0] & set(chain)), kv[1][1]))
for i, (fix, (breaks, effort)) in enumerate(ranked, 1):
    hits = [s for s in chain if s in breaks]
    print(f"{i}. {fix:55} breaks {len(hits)} chain step(s), effort {'low' if effort == 1 else 'medium'}")
```

```text
1. Block breached/common passwords, 14+ char minimum       breaks 2 chain step(s), effort medium
2. gMSA for svc_backup, remove from Backup Operators       breaks 2 chain step(s), effort medium
3. Disable LLMNR/NBT-NS via Group Policy                   breaks 1 chain step(s), effort low
4. Remove IT-SUPPORT local admin on all workstations; LAPS breaks 1 chain step(s), effort medium
5. Tier 0 accounts never log on to workstations            breaks 1 chain step(s), effort medium
6. Tune SOC: LSASS access alerts escalated, spraying rule  breaks 0 chain step(s), effort low
7. Require SMB signing everywhere                          breaks 0 chain step(s), effort medium
```

The fixes that cut the chain at more than one point (password controls, the service account) come first, followed by quick wins like disabling LLMNR, then structural changes. The SMB signing fix matters but didn't affect this chain, so it ranks lower here, though it would still be in the plan. Every link in the chain had to hold for the attack to succeed, so fixing **any** of them would have stopped this particular path; fixing several makes the environment resilient to the next path.

## The debrief

- Lead with the story: "from one phished laptop to 2.1 million customer records in seven days, without exploiting a single software vulnerability".
- Show the chain diagram and the top five fixes with owners.
- Acknowledge what worked (the LSASS alert fired) and what didn't (it was closed).
- Agree a retest date for the critical items.

## Common mistakes

- **Stopping at the first critical finding** without understanding the full path.
- **Reporting findings in scanner order** instead of by impact on the chain.
- **Going beyond the objective** (dumping all customer data instead of a count).
- **Not involving the SOC** in reviewing what they saw.
- **No retest plan.**

## Try it

On day 4 you find a file share readable by all staff containing `passwords.xlsx` with 300 entries, including firewall admin credentials. How do you handle it within this engagement?

Possible answer: treat it as a critical finding to report immediately to the client's contact (it's an exposure any employee or attacker can use now). Record its path, permissions and a redacted screenshot proving the content type; don't copy the file or use the firewall credentials unless the RoE explicitly allow it; recommend removing it, rotating every credential in it, checking access logs for who opened it, and moving credentials to a password manager. Include it in the report as a separate finding and as part of the attack surface.

## Summary

- An engagement runs from objective and scope through discovery, chaining, objective proof, purple team review and debrief.
- Serious compromises often chain several moderate weaknesses rather than one critical vulnerability.
- Prioritise fixes that break the most chain steps, add quick wins and structural changes, and plan a retest.

## Key terms

- **Attack chain:** A sequence of steps leading from initial access to an objective.
- **Objective-based test:** A test aiming to reach a defined goal.
- **LLMNR/NBT-NS poisoning:** Answering legacy name lookups to capture credentials.
- **Backup Operators:** A Windows group able to back up (and so read) domain controller data.
- **Debrief:** The meeting presenting results to the client.
