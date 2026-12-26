---
title: Writing the penetration test report
module: 6
position: 2
minutes: 40
objectives:
  - Write an executive summary
  - Document findings reproducibly
  - Support remediation and retesting
skills: [pentest-reporting]
sources:
  - title: "PTES: Reporting"
    url: https://www.pentest-standard.org/index.php/Reporting
  - title: "SANS: Writing a penetration testing report"
    url: https://www.sans.org/white-papers/33343/
  - title: "FIRST: CVSS v3.1 specification"
    url: https://www.first.org/cvss/v3.1/specification-document
---

## Why this matters

The report is what the client pays for. Executives use it to decide budgets and accept risk; engineers use it to fix issues; auditors use it as evidence. A brilliant test with a confusing report changes nothing, while a clear report with reproducible findings and practical fixes leads to real improvements. Writing it well is a core professional skill, not paperwork.

## Structure

1. **Executive summary** (one or two pages, no jargon): objective, overall result, the most important risks in business terms, top recommendations, positive observations.
2. **Scope and methodology**: what was tested, when, from where, test type, standards followed (PTES, OWASP WSTG, NIST SP 800-115), limitations.
3. **Attack narrative**: the story of the main attack paths, with a diagram.
4. **Findings**: one section each, ordered by severity.
5. **Remediation roadmap**: quick wins, short-term and structural fixes, with suggested owners.
6. **Appendices**: tool output, host lists, evidence, test accounts used, cleanup confirmation.

## Anatomy of a finding

| Field | Content |
|---|---|
| Title | Short and specific: "Insecure direct object reference in invoice API exposes all customers' invoices" |
| Severity | CVSS score and vector, plus a contextual rating with justification |
| Affected assets | Hosts, URLs, parameters |
| Description | What the weakness is and why it matters |
| Evidence | Exact request and response, screenshots, timestamps, redacted sensitive data |
| Reproduction steps | Numbered, so engineers can confirm and verify the fix |
| Impact | What an attacker could do in this environment |
| Remediation | Specific fix, plus the general pattern and references |
| References | CWE, CVE, OWASP pages |

## Generating the summary from findings

Keeping findings as structured data avoids inconsistencies between the summary, tables and finding sections. The example builds the severity overview and a remediation table from finding records:

```python
from collections import Counter
findings = [
 {"id": "F-01", "title": "Weak domain passwords crackable offline", "cvss": 8.8, "rating": "High", "effort": "medium", "owner": "IT security"},
 {"id": "F-02", "title": "Tier 0 credentials exposed on workstations", "cvss": 8.1, "rating": "Critical", "effort": "medium", "owner": "AD team"},
 {"id": "F-03", "title": "Kerberoastable privileged service account", "cvss": 8.8, "rating": "Critical", "effort": "low", "owner": "AD team"},
 {"id": "F-04", "title": "LLMNR/NBT-NS enabled", "cvss": 6.5, "rating": "Medium", "effort": "low", "owner": "Workplace IT"},
 {"id": "F-05", "title": "SMB signing not required", "cvss": 5.9, "rating": "Medium", "effort": "medium", "owner": "Workplace IT"},
 {"id": "F-06", "title": "Verbose error pages on intranet app", "cvss": 3.7, "rating": "Low", "effort": "low", "owner": "App team"},
]
order = ["Critical", "High", "Medium", "Low"]
counts = Counter(f["rating"] for f in findings)
print("Severity overview: " + ", ".join(f"{counts[r]} {r}" for r in order))
for f in findings:
    if f["rating"] != ("Critical" if f["cvss"] >= 9 else "High" if f["cvss"] >= 7 else "Medium" if f["cvss"] >= 4 else "Low"):
        print(f"  note: {f['id']} rated {f['rating']} (CVSS {f['cvss']}): contextual rating differs, justification required")
print("\n| ID | Finding | Rating | Effort | Owner |\n| --- | --- | --- | --- | --- |")
for f in sorted(findings, key=lambda f: (order.index(f["rating"]), f["effort"] != "low", -f["cvss"])):
    print(f"| {f['id']} | {f['title']} | {f['rating']} | {f['effort']} | {f['owner']} |")
```

```text
Severity overview: 2 Critical, 1 High, 2 Medium, 1 Low
  note: F-02 rated Critical (CVSS 8.1): contextual rating differs, justification required
  note: F-03 rated Critical (CVSS 8.8): contextual rating differs, justification required

| ID | Finding | Rating | Effort | Owner |
| --- | --- | --- | --- | --- |
| F-03 | Kerberoastable privileged service account | Critical | low | AD team |
| F-02 | Tier 0 credentials exposed on workstations | Critical | medium | AD team |
| F-01 | Weak domain passwords crackable offline | High | medium | IT security |
| F-04 | LLMNR/NBT-NS enabled | Medium | low | Workplace IT |
| F-05 | SMB signing not required | Medium | medium | Workplace IT |
| F-06 | Verbose error pages on intranet app | Low | low | App team |
```

Two findings are rated Critical although their CVSS scores are High, because in this environment they led directly to domain compromise. The script flags those so the report explains the contextual rating rather than leaving readers to wonder about the mismatch. Quick wins (low effort) come first within each severity.

## Writing well

- **Executives**: business impact ("an attacker could read all 2.1 million customer records"), not tool names.
- **Engineers**: exact, reproducible detail and specific fixes.
- **Accuracy over drama**: no exaggeration, clear statement of what wasn't tested.
- **Redact** passwords, personal data and secrets; deliver the report encrypted to named recipients.
- **Peer review** every report: a second tester checks findings, severity and wording.
- **Retest**: offer to verify fixes and issue a retest letter.

## Common mistakes

- **Pasting raw scanner output** as findings.
- **Unexplained severity ratings.**
- **Executive summaries full of jargon.**
- **Missing reproduction steps**, so fixes can't be verified.
- **Unredacted sensitive data** in evidence.

## Try it

Rewrite this finding title and impact for an executive reader: "SQLi in /api/v2/search?q= (time-based blind, MySQL 8)".

Possible answer: title: "Search feature allows attackers to read the customer database". Impact: "Anyone on the internet, without logging in, can extract data from the shop's database through the search box, including customer names, addresses and order history (about 180,000 customers). This could lead to a reportable data breach and regulatory fines." The technical detail (endpoint, parameter, technique, database version) stays in the finding body for engineers.

## Summary

- A report combines an executive summary, scope and method, attack narrative, detailed findings, a remediation roadmap and appendices.
- Each finding has severity with justification, evidence, reproduction steps, impact, remediation and references.
- Keep findings as structured data, write for each audience, redact, peer review and offer retesting.

## Key terms

- **Executive summary:** A short, non-technical overview of results and risks.
- **Attack narrative:** The story of how the main attack paths unfolded.
- **Contextual rating:** Severity adjusted for the specific environment.
- **Remediation roadmap:** A prioritised plan of fixes.
- **Retest:** Verifying that reported issues have been fixed.
