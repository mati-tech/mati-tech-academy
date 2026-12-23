---
title: Privacy and data protection law
module: 4
position: 1
minutes: 40
objectives:
  - Apply GDPR and 152-FZ principles
  - Handle data subject rights and transfers
  - Run data protection impact assessments
skills: [compliance-audit]
sources:
  - title: "Regulation (EU) 2016/679 (GDPR), official text"
    url: https://eur-lex.europa.eu/eli/reg/2016/679/oj
  - title: "Federal Law No. 152-FZ 'On Personal Data' (consolidated text, ConsultantPlus)"
    url: https://www.consultant.ru/document/cons_doc_LAW_61801/
  - title: "Roskomnadzor: personal data portal"
    url: https://pd.rkn.gov.ru/
  - title: "European Data Protection Board: guidelines"
    url: https://www.edpb.europa.eu/our-work-tools/general-guidance/guidelines-recommendations-best-practices_en
---

## Why this matters

Almost every organisation processes **personal data**: customers, employees, patients, students, website visitors. Data protection laws give people rights over their data and put duties on organisations, with large penalties: GDPR fines can reach €20 million or 4% of worldwide annual turnover; in Russia, amendments in force since 30 May 2025 introduced much higher fines for personal data leaks, including turnover-based fines for repeat leaks, and failing to notify the regulator is itself an offence. Security teams are central to compliance because most obligations depend on protecting and controlling data. (This lesson explains principles; it isn't legal advice, and organisations should involve their lawyers.)

## Core principles

GDPR (EU and EEA, also applying to organisations outside the EU that offer goods or services to people in the EU) and Russia's **152-FZ** share most principles:

| Principle | Meaning |
|---|---|
| Lawfulness | A legal basis for each processing (consent, contract, legal obligation, legitimate interests, and others) |
| Purpose limitation | Collect for specified purposes; don't reuse for incompatible ones |
| Data minimisation | Only what's needed |
| Accuracy | Keep data correct and up to date |
| Storage limitation | Keep only as long as needed; then delete or anonymise |
| Integrity and confidentiality | Appropriate security measures |
| Accountability | Be able to demonstrate compliance (records, policies, DPIAs) |

Key 152-FZ specifics: operators must notify **Roskomnadzor** before processing (with exceptions narrowed in recent years) and publish a **personal data processing policy**; appoint a person responsible for processing; apply security measures by protection level according to Government Decree No. 1119 and FSTEC order No. 21; and **localise**: when collecting personal data of Russian citizens, initial recording, storage and updating must use databases located in Russia. Cross-border transfers require prior notification to Roskomnadzor. Consent for processing has, since 1 September 2025, to be a separate document rather than a clause buried in other terms.

## Rights of individuals

People can ask to **access** their data, **correct** it, **delete** it ("right to be forgotten" under GDPR, with exceptions), **object** or **restrict** processing, and (GDPR) **port** it to another provider. Deadlines are short: GDPR gives one month (extendable by two in complex cases); 152-FZ requires answers to requests within 10 working days (extendable by 5 with notice). Organisations need a process: verify identity, find the data across systems (which depends on a good data inventory), respond on time, and log it.

## Breach notification

A personal data breach must be reported quickly:

```python
from datetime import datetime, timedelta

def deadlines(discovered: datetime):
    return {
        "GDPR: notify supervisory authority (Art. 33)": discovered + timedelta(hours=72),
        "152-FZ: initial notice to Roskomnadzor": discovered + timedelta(hours=24),
        "152-FZ: results of internal investigation": discovered + timedelta(hours=72),
        "NIS2: early warning to CSIRT/authority (significant incident)": discovered + timedelta(hours=24),
        "NIS2: incident notification": discovered + timedelta(hours=72),
    }

found = datetime(2026, 12, 25, 18, 40)          # discovered on the evening of a holiday
for rule, due in deadlines(found).items():
    print(f"{rule:62} {due:%a %d %b %H:%M}")
print("\nThe clock runs over weekends and holidays: plan who can make the call at 02:00 on a Saturday.")
```

```text
GDPR: notify supervisory authority (Art. 33)                   Mon 28 Dec 18:40
152-FZ: initial notice to Roskomnadzor                         Sat 26 Dec 18:40
152-FZ: results of internal investigation                      Mon 28 Dec 18:40
NIS2: early warning to CSIRT/authority (significant incident)  Sat 26 Dec 18:40
NIS2: incident notification                                    Mon 28 Dec 18:40

The clock runs over weekends and holidays: plan who can make the call at 02:00 on a Saturday.
```

GDPR also requires telling affected individuals without undue delay when the breach is likely to result in a **high risk** to them. Under 152-FZ, operators must also interact with the state system GosSOPKA about incidents. Notification needs pre-agreed roles (lesson 5.2), templates and a decision process, because the facts are always incomplete at the deadline.

## Data protection impact assessments

A **DPIA** is required under GDPR (Article 35) for processing likely to result in high risk (large-scale sensitive data, systematic monitoring, new technologies such as AI-based profiling) and is good practice anywhere. It describes the processing and its purposes, assesses necessity and proportionality, identifies risks to individuals and plans measures to reduce them. Integrate it into project approval (lesson 5.3) so privacy is designed in, not bolted on.

## The security team's part

- Maintain a **data inventory** (records of processing activities): what personal data, where, why, who has access, how long.
- Classify data and apply controls by sensitivity (encryption, access control, logging, masking in test environments).
- Support rights requests technically (search and deletion across systems).
- Run breach detection and response with notification in mind.
- Assess suppliers acting as processors (lesson 2.3).

## Common mistakes

- **Not knowing where personal data is**, making rights requests and breach assessment impossible.
- **Production personal data in test environments.**
- **Missing the notification deadline** while waiting for complete facts.
- **Storing Russian citizens' data only abroad**, violating localisation.
- **Keeping data forever** "in case it's useful".

## Try it

An online school based in Moscow with students in Russia and the EU wants to record lessons and analyse them with AI to give teachers feedback. What privacy questions must be answered first?

Possible answer: legal basis for recording (consent of students, and of parents for minors under 18 in Russia and under the national age in the EU), purpose limitation (feedback only, not marketing), minimisation (audio only? retention period?), whether AI analysis is profiling needing a DPIA (yes, likely high risk, especially with children), where recordings are stored (Russian citizens' data recorded first in Russia; EU data transfers to Russia need a GDPR transfer mechanism, which is difficult as there's no adequacy decision), which AI provider processes data and whether it trains on it, security measures (encryption, access limits), and how students exercise rights (access, deletion).

## Summary

- GDPR and 152-FZ share principles (lawfulness, purpose limitation, minimisation, accuracy, storage limitation, security, accountability); 152-FZ adds Roskomnadzor notification, localisation and specific security requirements.
- Handle rights requests within short deadlines and notify breaches fast (24 hours to Roskomnadzor, 72 hours under GDPR).
- Use DPIAs for high-risk processing, and support compliance with data inventories, classification, technical controls and supplier management.

## Key terms

- **Personal data:** Information relating to an identified or identifiable person.
- **Controller / operator:** The organisation deciding why and how data is processed (GDPR / 152-FZ terms).
- **Processor:** An organisation processing data on behalf of a controller.
- **Data localisation:** Requirement to store certain data in-country.
- **DPIA:** Data protection impact assessment.
- **Data subject rights:** Individuals' rights over their personal data.
