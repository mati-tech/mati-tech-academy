---
title: Final check
module: 6
position: 3
minutes: 30
objectives:
  - Review the main ideas of the whole course
  - Handle an incident end to end
  - Show the course outcomes in a final quiz
skills: [security-monitoring-detection, incident-response-handling, security-investigation-forensics]
sources:
  - title: "NIST SP 800-61 Rev. 3"
    url: https://csrc.nist.gov/pubs/sp/800/61/r3/final
  - title: "MITRE ATT&CK"
    url: https://attack.mitre.org/
---

## You've reached the end

You can now work in a SOC: collect and parse security logs; search and correlate in a SIEM; describe attacks with ATT&CK and use threat intelligence wisely; write, test and tune Sigma detections; triage alerts consistently; investigate endpoints and networks; hunt for hidden attackers; run incidents through the response lifecycle; communicate and meet notification duties; preserve evidence and build timelines; handle phishing, account compromise and ransomware; automate safely; and measure and improve the SOC. The final quiz checks the ideas; the capstone asks you to build a small SOC lab and handle a simulated incident.

## Review: what you can now do

| Module | You can… |
| --- | --- |
| 1. The SOC | Explain SOC roles and metrics; pick log sources; read key Windows events; query and correlate in a SIEM |
| 2. Detection | Map attacks to ATT&CK; climb the pyramid of pain; write and test Sigma rules; triage alerts |
| 3. Investigation | Read process trees and persistence; spot beaconing and exfiltration; hunt with stacking |
| 4. Incident response | Run the lifecycle; set severity; contain, eradicate and recover; communicate; review blamelessly |
| 5. Forensics and playbooks | Preserve evidence by volatility; build timelines; respond to phishing, BEC and ransomware |
| 6. Running a SOC | Automate with guardrails; measure with medians and coverage; purple-team test |

## An incident end to end

Before the quiz, walk through this case: a user reports a "shared document" email; minutes later, EDR flags `mshta.exe` launched by Outlook on her laptop; an hour later, a service account logs on to two servers at night.

Detection and triage: phishing report plus the Outlook → mshta alert are a true positive; escalate. Analysis: process tree and network logs show C2 beaconing; the service account logons indicate credential theft and lateral movement (ATT&CK T1566, T1218.005, T1003, T1021). Containment: isolate the laptop and both servers, disable the service account, block C2, purge the email from all mailboxes. Eradication: remove persistence on all three hosts (hunt the estate for the same IOCs and behaviours), reset the service account and admin credentials, rebuild the servers. Recovery and follow-up: restore services with monitoring, notify as required, run a blameless review, add detections for the gaps found, and give the service account least privilege.

## Where to go next

- **Courses here:** Network Security and Monitoring, Identity and Access Management, Cloud Security, Reverse Engineering Fundamentals (when published).
- **Certifications:** CompTIA CySA+, Blue Team Level 1, GIAC GCIH or GCIA, Microsoft SC-200, Splunk Core Certified User.
- **Practice:** Blue Team Labs Online, LetsDefend, CyberDefenders, Boss of the SOC datasets; build a home lab with Wazuh or Elastic, Sysmon and Atomic Red Team.

## Key terms

- **SOC:** Security operations centre.
- **Detection engineering:** Building and maintaining detections as code.
- **Incident response lifecycle:** Preparation, detection and analysis, containment–eradication–recovery, post-incident activity.
- **Order of volatility:** Collecting the most short-lived evidence first.
- **Purple teaming:** Joint attack simulation and defence testing.
