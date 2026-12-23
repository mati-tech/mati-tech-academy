---
title: Ransomware response
module: 5
position: 3
minutes: 30
objectives:
  - Recognise ransomware stages
  - Contain and recover from ransomware
  - Prepare backups and decisions in advance
skills: [incident-response-handling]
sources:
  - title: "CISA #StopRansomware Guide"
    url: https://www.cisa.gov/stopransomware/ransomware-guide
  - title: "No More Ransom project"
    url: https://www.nomoreransom.org/
  - title: "MITRE ATT&CK T1486: Data Encrypted for Impact"
    url: https://attack.mitre.org/techniques/T1486/
---

## Why this matters

Ransomware is the incident that stops whole organisations: hospitals divert ambulances, factories halt, shops close. Modern groups also steal data and threaten to publish it ("double extortion"). Most of the outcome is decided by preparation, and in the first hour of response.

## How modern ransomware attacks unfold

Human-operated ransomware is a full intrusion, usually over days or weeks:

1. **Initial access**: phishing, stolen VPN or RDP credentials, exploited internet-facing systems, or access bought from an initial access broker.
2. **Establish and expand**: C2 tools (Cobalt Strike, Sliver, remote management tools such as AnyDesk), credential theft, discovery, lateral movement to domain admin.
3. **Exfiltration**: data copied out with `rclone`, MEGA or cloud storage, for extortion.
4. **Prepare for impact**: delete or encrypt **backups**, delete shadow copies (`vssadmin delete shadows`), disable security tools, push the ransomware through Group Policy, PsExec or management tools.
5. **Encrypt** (T1486) everything at once, often at night or on a weekend, and leave ransom notes.

Every stage before 5 is a chance to detect and stop it. Ransomware isn't really the beginning of an incident; it's the end.

## Signs that need immediate action

- Shadow copy deletion, backup deletion or tampering with backup software.
- Mass file renames or modifications, new extensions, ransom notes.
- Security tools being disabled; new GPOs; PsExec or similar tools deployed to many hosts.
- Large outbound transfers to cloud storage.

```python
from collections import Counter

file_events = [("FILE-01", "rename", f"\\\\FILE-01\\finance\\doc{i}.xlsx.locked") for i in range(1800)] + \
              [("FILE-02", "write", f"\\\\FILE-02\\hr\\cv{i}.pdf") for i in range(40)] + \
              [("FIN-07", "rename", "C:\\Users\\anna\\report.docx.bak")]
proc_events = [("FILE-01", "vssadmin.exe delete shadows /all /quiet"), ("FILE-01", "wbadmin delete catalog -quiet"),
               ("FIN-07", "notepad.exe")]

renames = Counter(h for h, act, path in file_events if act == "rename")
exts = Counter(path.rsplit(".", 1)[-1] for h, act, path in file_events if act == "rename")
for host, n in renames.items():
    if n > 500:
        print(f"ALERT {host}: {n} renames in the window; top new extension: .{exts.most_common(1)[0][0]}")
for host, cmd in proc_events:
    if any(x in cmd for x in ("delete shadows", "delete catalog", "shadowcopy delete")):
        print(f"ALERT {host}: recovery inhibition (T1490): {cmd}")
```

```text
ALERT FILE-01: 1800 renames in the window; top new extension: .locked
ALERT FILE-01: recovery inhibition (T1490): vssadmin.exe delete shadows /all /quiet
ALERT FILE-01: recovery inhibition (T1490): wbadmin delete catalog -quiet
```

## The first hour

1. **Declare a SEV1**, start the ransomware playbook and bring in leadership, legal and (if you have one) your IR retainer.
2. **Contain fast**: isolate affected hosts with EDR; if spread is ongoing, disconnect network segments or the internet link; disable compromised accounts (especially admins); block known C2.
3. **Protect backups**: confirm offline or immutable backups are intact and disconnect backup systems from the network.
4. **Preserve evidence**: don't wipe machines yet; capture memory on a sample of hosts; keep ransom notes and samples.
5. **Don't** power off everything at once without thinking (memory evidence and sometimes encryption keys are lost), and don't contact the attackers without legal and leadership involvement.

## Recovery and the ransom question

- **Identify the variant** (ID Ransomware, the note, file extension) and check **No More Ransom** for free decryptors.
- **Eradicate first** (lesson 4.2): find the entry point and every foothold, or the attackers will encrypt again after you restore.
- **Restore** from clean backups in dependency order, rebuilding identity infrastructure first.
- **Paying** is a business and legal decision, not the SOC's: payment doesn't guarantee working decryption or deletion of stolen data, funds criminals, and may be illegal if the group is sanctioned. Many governments, including CISA, advise against paying.
- **Notification** duties apply if personal data was stolen (lesson 4.3).

## Preparation that changes the outcome

- **Backups** following 3-2-1 (three copies, two media, one offsite) with at least one **offline or immutable** copy, separate credentials, and **regular restore tests**.
- MFA on remote access and admin accounts; patch internet-facing systems quickly; remove exposed RDP.
- Least privilege and tiered admin accounts (attackers need domain admin to deploy widely).
- EDR everywhere with tamper protection; detections for the precursor stages above.
- A rehearsed playbook, including offline copies of contact lists and network diagrams.

## Common mistakes

- **Backups reachable with domain admin credentials**, so they're encrypted too.
- **Never testing restores.**
- **Restoring before eradicating**, leading to re-encryption.
- **Treating encryption as the start** rather than looking for the weeks of intrusion before it.
- **Contacting attackers without legal advice.**

## Try it

At 02:00 on a Saturday the EDR reports `vssadmin delete shadows` on one file server and mass renames on two others. List your first five actions.

Possible answer: (1) declare SEV1, page the on-call IR lead and incident commander; (2) isolate the three servers and any host showing the same activity; (3) disable the account that ran the commands and other admin accounts used recently, and block C2 indicators; (4) check that offline or immutable backups are safe and disconnect the backup network; (5) start scoping (patient zero, entry point, exfiltration) while preserving memory and the ransom note, and inform leadership and legal.

## Summary

- Human-operated ransomware is a long intrusion ending in data theft and encryption; detect the earlier stages.
- In the first hour: declare, contain fast, protect backups, preserve evidence, involve leadership and legal.
- Recover by eradicating first and restoring clean backups; prepare with immutable, tested backups, MFA, least privilege and EDR.

## Key terms

- **Double extortion:** Encrypting data and threatening to publish stolen copies.
- **Initial access broker:** A criminal selling access to compromised networks.
- **Immutable backup:** A backup that can't be modified or deleted for a set period.
- **3-2-1 rule:** Three copies, two media, one offsite.
- **Recovery inhibition:** Deleting backups and shadow copies to prevent restoration.
