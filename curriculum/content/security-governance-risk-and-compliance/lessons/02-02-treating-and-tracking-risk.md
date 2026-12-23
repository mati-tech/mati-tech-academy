---
title: Treating and tracking risk
module: 2
position: 2
minutes: 35
objectives:
  - Choose to mitigate, transfer, avoid or accept
  - Maintain a risk register
  - Set and use risk appetite
skills: [security-risk-management, security-governance-policy]
sources:
  - title: "ISO 31000:2018 Risk management: guidelines"
    url: https://www.iso.org/standard/65694.html
  - title: "NIST IR 8286: Integrating cybersecurity and enterprise risk management"
    url: https://csrc.nist.gov/pubs/ir/8286/final
  - title: "NIST SP 800-39: Managing information security risk"
    url: https://csrc.nist.gov/pubs/sp/800/39/final
---

## Why this matters

An assessment that ends in a spreadsheet changes nothing. **Treatment** turns each significant risk into a decision with an owner, a plan and a deadline, and the **risk register** keeps those decisions visible until they're done. **Risk appetite** makes decisions consistent: without it, every risk becomes a negotiation between an anxious security team and a busy business.

## Four treatment options

| Option | What it means | Example |
|---|---|---|
| **Mitigate (reduce)** | Add or improve controls to lower likelihood or impact | MFA, EDR, immutable backups against ransomware |
| **Transfer (share)** | Shift financial impact to another party | Cyber insurance; contract clauses making a supplier liable; outsourcing card processing to a PCI-compliant provider |
| **Avoid** | Stop the activity causing the risk | Don't store card numbers; retire an insecure legacy system; don't enter a market |
| **Accept (retain)** | Knowingly keep the risk, within appetite | Low risks, or risks whose treatment costs more than the expected loss |

Transfer doesn't remove the risk: insurance pays money, but reputation damage and regulatory duties stay with you. Acceptance must be **explicit**, by someone with authority, recorded, and reviewed; "we never got round to it" is not acceptance.

## Risk appetite and tolerance

**Risk appetite** is the board's statement of how much risk of which kinds the organisation will take in pursuit of its goals, for example:

- "We have **no appetite** for risks that could expose patient health data or harm patient safety."
- "We have **low appetite** for service outages over 4 hours for customer-facing systems."
- "We accept **moderate** risk in adopting new technology to grow faster, with security review."

**Tolerances** turn it into thresholds: residual risks rated high or critical must be treated within 90 days or accepted by an executive; medium risks can be accepted by the department head; low risks by the risk owner.

## The risk register

A register tracks each risk from identification to closure. A small register with appetite rules applied automatically:

```python
from datetime import date

today = date(2026, 12, 23)
register = [
    {"id": "R-01", "risk": "Ransomware stops order processing", "owner": "COO", "residual": 16, "treatment": "mitigate",
     "plan": "EDR on all servers; immutable backups; restore test", "due": date(2027, 2, 28), "status": "in progress"},
    {"id": "R-02", "risk": "Customer DB leak via web app", "owner": "CTO", "residual": 15, "treatment": "mitigate",
     "plan": "WAF; fix 3 high findings from pentest", "due": date(2026, 11, 30), "status": "in progress"},
    {"id": "R-03", "risk": "Payment gateway outage", "owner": "CFO", "residual": 9, "treatment": "transfer",
     "plan": "second gateway contract; SLA credits", "due": date(2027, 4, 1), "status": "planned"},
    {"id": "R-04", "risk": "Stolen laptop exposes files", "owner": "IT manager", "residual": 6, "treatment": "accept",
     "plan": "accepted: BitLocker already on 98% of laptops", "due": None, "status": "accepted", "accepted_by": "IT manager", "review": date(2027, 6, 1)},
    {"id": "R-07", "risk": "Legacy FTP server with weak passwords", "owner": "IT manager", "residual": 12, "treatment": "accept",
     "plan": "accepted until replacement project", "due": None, "status": "accepted", "accepted_by": "IT manager", "review": date(2027, 12, 1)},
]

def required_approver(score):
    return "executive" if score >= 12 else "department head" if score >= 6 else "risk owner"

for r in register:
    issues = []
    if r["status"] != "accepted" and r["due"] and r["due"] < today:
        issues.append(f"OVERDUE since {r['due']}")
    if r["status"] == "accepted":
        need = required_approver(r["residual"])
        if need == "executive" and r["accepted_by"] not in ("CEO", "COO", "CFO", "CTO"):
            issues.append(f"acceptance by {r['accepted_by']} exceeds their authority (needs {need})")
        if (r["review"] - today).days > 365:
            issues.append("acceptance review more than a year away")
    print(f"{r['id']} [{r['residual']:2}] {r['treatment']:8} {r['status']:11} owner {r['owner']:10} " + ("; ".join(issues) if issues else "ok"))
```

```text
R-01 [16] mitigate in progress owner COO        ok
R-02 [15] mitigate in progress owner CTO        OVERDUE since 2026-11-30
R-03 [ 9] transfer planned     owner CFO        ok
R-04 [ 6] accept   accepted    owner IT manager ok
R-07 [12] accept   accepted    owner IT manager acceptance by IT manager exceeds their authority (needs executive)
```

The register flags the overdue web-app fix and an acceptance that breaks the appetite rules: a high risk (the FTP server) "accepted" by someone without the authority, with no review for almost a year. These are exactly the findings auditors look for, and the items to escalate to management.

## Good register practice

- One **owner** per risk (a person, not a team), and a **treatment plan** with actions, owners and dates.
- Residual risk **re-scored** when treatment is done, with evidence.
- Regular **review** (monthly for high risks, quarterly overall) and reporting of top risks and trends to leadership (lesson 3.3).
- Linking risks to **controls** in the SoA and to incidents that materialised.
- Keep it in a tool everyone uses (GRC platform, ticketing system) rather than a spreadsheet one person owns.

## Common mistakes

- **Treatment plans without owners or dates.**
- **Silent acceptance** of risks nobody decided to accept.
- **Insurance as the whole answer.**
- **Never closing risks**, so the register grows into hundreds of stale entries.
- **No link between the register and the budget.**

## Try it

The CFO proposes buying cyber insurance instead of the EDR and backup project for ransomware (R-01). How do you respond?

Possible answer: insurance is a useful transfer for part of the financial impact, but it doesn't prevent downtime, data loss, customer churn or regulatory consequences; insurers increasingly require controls like EDR, MFA and tested backups before covering ransomware (or charge much more without them), and policies have limits and exclusions. Present the quantitative comparison (expected loss with and without the project, premiums with and without controls) and recommend both: mitigate to bring residual risk within appetite, and insure the remainder.

## Summary

- Treat risks by mitigating, transferring, avoiding or explicitly accepting them; transfer doesn't remove non-financial impact.
- Risk appetite and tolerances define who may accept what, and when treatment is mandatory.
- Keep a living register with owners, plans, dates, re-scoring, reviews and links to controls and budget; flag overdue and improperly accepted risks.

## Key terms

- **Risk treatment:** The decision and actions taken for a risk.
- **Risk transfer:** Shifting financial consequences to another party.
- **Risk acceptance:** A recorded decision to retain a risk.
- **Risk appetite / tolerance:** Overall willingness / specific thresholds for risk.
- **Risk register:** The record of risks, owners, treatments and status.
