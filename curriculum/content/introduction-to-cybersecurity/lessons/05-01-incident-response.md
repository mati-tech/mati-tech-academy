---
title: Incident response
module: 5
position: 1
minutes: 35
objectives:
  - Define a security incident and explain why preparation matters
  - Describe the incident response life cycle, and how NIST SP 800-61r3 maps it to the CSF 2.0 functions
  - Work through containment, eradication and recovery for a realistic incident
  - Explain evidence, communication, legal duties and lessons learned
skills: [incident-response]
sources:
  - title: "NIST SP 800-61 Rev. 3: Incident Response Recommendations and Considerations for Cybersecurity Risk Management (April 2025)"
    url: https://csrc.nist.gov/pubs/sp/800/61/r3/final
  - title: "NIST news: NIST revises SP 800-61"
    url: https://csrc.nist.gov/news/2025/nist-revises-sp-800-61
  - title: "CISA: #StopRansomware Guide"
    url: https://www.cisa.gov/stopransomware/ransomware-guide
  - title: "GDPR Article 33: Notification of a personal data breach to the supervisory authority"
    url: https://gdpr-info.eu/art-33-gdpr/
---

## Why this matters

Sooner or later, something will go wrong: an account will be phished, a laptop stolen, a server infected. The difference between an organisation that loses a day and one that loses everything is usually decided **before** the incident: whether people know whom to call, what to do first, and whether backups really work. **Incident response** is that plan, and the calm, structured work of carrying it out.

## What counts as an incident

An **event** is anything observable: a login, a failed login, a file change. A **security incident** is an event (or several) that actually or potentially harms the confidentiality, integrity or availability of systems or data, or breaks security policy. Examples: a phished account sending fake invoices, ransomware on a file server, customer data published online, a lost unencrypted laptop.

## The life cycle

The classic incident response life cycle, from NIST's earlier guide (SP 800-61 Rev. 2), is still the most common way to describe the work:

```text
 Preparation ──▶ Detection & analysis ──▶ Containment, eradication & recovery ──▶ Post-incident activity
      ▲                                                                                 │
      └──────────────────────────────── lessons learned ─────────────────────────────────┘
```

In April 2025, NIST replaced that guide with **SP 800-61 Rev. 3**, which places incident response inside overall risk management and organises it with the six **CSF 2.0 functions** from lesson 1.1:

| Rev. 3 layer | CSF 2.0 functions | Matches the classic phase |
| --- | --- | --- |
| Preparation | Govern, Identify, Protect | Preparation |
| Incident response | Detect, Respond, Recover | Detection and analysis; containment, eradication and recovery |
| Lessons learned (continuous improvement) | Identify (improvement) | Post-incident activity |

The message of Rev. 3: incident response isn't a separate emergency procedure but part of everyday security, and every incident should improve preparation.

## 1. Preparation

- An **incident response plan**: what counts as an incident, who's on the team, who decides, how to escalate.
- **Contacts** ready: IT, management, legal, communications, the hosting provider, the bank, and (where relevant) the police and the data protection authority. Keep a copy **offline**: during ransomware, the shared drive with the plan may be encrypted.
- **Playbooks** for common incidents: a phished account, ransomware, a lost device, a data leak.
- The tools from this course: logging and alerts, tested backups (with at least one offline or unchangeable copy), an asset inventory, MFA.
- **Practice**: a tabletop exercise, where the team talks through a scenario around a table, finds gaps cheaply.

## 2. Detection and analysis

Incidents are noticed through alerts (lesson 3.4), user reports ("I clicked something"), or outsiders (a customer, a researcher, the press). Then analyse:

- Is it real, or a false alarm?
- **What** is affected, **since when**, and **how** did they get in?
- How serious is it: which data, how many systems, is it still going on?

Record everything as you go in an **incident log**: time, what was observed, what was done, by whom.

## 3. Containment, eradication and recovery

A worked example: **Ben's email account has been phished.** It's sending fake invoices to customers.

| Step | Goal | Actions in the example |
| --- | --- | --- |
| **Contain** | Stop the damage spreading, fast | Reset Ben's password; sign out all his sessions; check that MFA is on and the attacker didn't add their own MFA device; warn the finance team and customers not to pay the fake invoices |
| **Eradicate** | Remove the attacker's foothold | Look for **persistence**: mail forwarding rules to an outside address, new inbox rules hiding replies, app passwords or OAuth apps the attacker granted; check whether the same password was used elsewhere |
| **Recover** | Return to normal safely | Restore deleted mail if needed; monitor the account and finance processes closely for a few weeks |

For a ransomware incident, containment means **disconnecting infected machines from the network** (but don't switch them off; memory may hold evidence), and recovery means rebuilding systems and restoring from clean backups. Authorities such as CISA and the FBI advise against paying ransoms: payment doesn't guarantee recovery and funds further attacks.

> [!TIP]
> Act fast, but don't destroy evidence. Before wiping or rebuilding, preserve what you need to understand the attack: logs, disk images of key machines, the phishing email with its headers. If the incident may lead to legal action, keep a record of who handled each piece of evidence (the **chain of custody**).

## 4. Post-incident activity: lessons learned

Within a few days, hold a **blameless review**:

- What happened, in what order (the timeline from the incident log)?
- What went well, and what didn't?
- What would have prevented it, or caught it sooner?
- Which actions follow, each with an owner and a date? In Ben's case, perhaps phishing-resistant MFA for staff, a rule blocking automatic forwarding outside the company, and a payment process that confirms bank changes by phone.

Blameless matters: if people expect punishment, they stop reporting, and the next incident is found much later.

## Communication and legal duties

- Decide **who speaks** to staff, customers and the press, and say only what you know.
- Use a separate channel if the attacker might be reading company email.
- Many laws require reporting breaches of **personal data**. Under the EU's GDPR, for example, organisations must notify the supervisory authority within **72 hours** of becoming aware of a breach (unless it's unlikely to put people at risk), and inform affected people directly when the risk is high. Other countries have their own rules and deadlines; know yours before an incident.

## Try it

1. Write a one-page playbook for "an employee reports they typed their password into a phishing page". Include who does what in the first hour.
2. Put these ransomware actions in order and explain why: restore from backups; disconnect affected machines; find how the attackers got in; tell management; hold a lessons-learned meeting.
3. In Ben's case, why is checking mail forwarding rules part of eradication rather than containment?
4. Run a 20-minute tabletop exercise with a friend or classmate: one of you describes "your laptop was stolen on a train", the other responds. What questions couldn't you answer?

## Summary

- An incident harms or threatens confidentiality, integrity or availability; events become incidents after analysis.
- The life cycle: preparation; detection and analysis; containment, eradication and recovery; lessons learned.
- NIST SP 800-61r3 (2025) organises incident response with the CSF 2.0 functions inside overall risk management.
- Contain fast, remove persistence, recover carefully, and preserve evidence.
- Hold blameless reviews, communicate deliberately, and know your legal reporting duties.

## Key terms

- **Security incident:** An event that harms or threatens the security of systems or data.
- **Containment:** Limiting an incident's spread and damage.
- **Eradication:** Removing the attacker's access and any malicious changes.
- **Persistence:** Ways an attacker keeps access, such as forwarding rules or added accounts.
- **Playbook:** Step-by-step instructions for handling a specific type of incident.
- **Tabletop exercise:** A discussion-based practice of responding to a scenario.
