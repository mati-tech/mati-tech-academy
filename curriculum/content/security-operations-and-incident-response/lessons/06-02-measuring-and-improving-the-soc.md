---
title: Measuring and improving the SOC
module: 6
position: 2
minutes: 30
objectives:
  - Track SOC metrics
  - Measure ATT&CK detection coverage
  - Run purple-team exercises
skills: [security-monitoring-detection]
sources:
  - title: "MITRE ATT&CK Navigator"
    url: https://mitre-attack.github.io/attack-navigator/
  - title: "DeTT&CT: mapping detection and data source coverage"
    url: https://github.com/rabobank-cdc/DeTTECT
  - title: "SOC-CMM: SOC capability maturity model"
    url: https://www.soc-cmm.com/
---

## Why this matters

A SOC that can't show what it detects and how fast it responds can't justify its budget or know where to improve. Good metrics, an honest view of detection coverage and regular testing turn "we have a SIEM" into evidence that attacks will be caught.

## Metrics that matter

| Category | Metrics |
|---|---|
| **Speed** | MTTD, mean time to acknowledge, MTTR (contain), time to close |
| **Quality** | False-positive rate per rule, escalation accuracy, missed detections found later |
| **Workload** | Alerts per analyst per shift, queue age, after-hours pages |
| **Coverage** | Log sources onboarded, ATT&CK techniques with tested detections, asset coverage of EDR |
| **Outcomes** | Incidents contained before impact, dwell time |

Avoid vanity metrics ("we blocked 4 million attacks", mostly automated scanning noise). Use **medians and percentiles** (a few huge incidents distort means), and review metrics to change things, not to rank analysts.

```python
import statistics

# minutes from alert to containment for last quarter's true-positive incidents
mttr = [12, 18, 25, 9, 40, 22, 15, 300, 17, 30, 11, 26]
print(f"mean {statistics.mean(mttr):.0f} min, median {statistics.median(mttr):.0f} min, "
      f"90th percentile {statistics.quantiles(mttr, n=10)[-1]:.0f} min")

# per-rule precision from closed alerts
rules = {"Office spawns shell": (48, 6), "Rare service install": (310, 4), "Impossible travel": (95, 3), "LSASS access": (12, 5)}
for rule, (alerts, true_pos) in sorted(rules.items(), key=lambda kv: kv[1][1] / kv[1][0]):
    print(f"{rule:22} {alerts:4} alerts, precision {true_pos / alerts:5.1%}")

# ATT&CK coverage of prioritised techniques
priority = {"T1566.001", "T1059.001", "T1053.005", "T1003.001", "T1021.001", "T1567.002", "T1486", "T1490"}
detected_and_tested = {"T1566.001", "T1059.001", "T1003.001", "T1486", "T1490"}
print(f"coverage of priority techniques: {len(detected_and_tested & priority)}/{len(priority)}; gaps: {sorted(priority - detected_and_tested)}")
```

```text
mean 44 min, median 20 min, 90th percentile 222 min
Rare service install    310 alerts, precision  1.3%
Impossible travel        95 alerts, precision  3.2%
Office spawns shell      48 alerts, precision 12.5%
LSASS access             12 alerts, precision 41.7%
coverage of priority techniques: 5/8; gaps: ['T1021.001', 'T1053.005', 'T1567.002']
```

The mean MTTR is pulled up by one five-hour incident; the median shows typical performance, and the 90th percentile shows the slow tail worth investigating. "Rare service install" is the noisiest rule and the first tuning target.

## Detection coverage

Map detections to ATT&CK in **ATT&CK Navigator** (colour layers for "detected and tested", "partially", "no data"). Tools such as **DeTT&CT** also score data source quality. Be honest: a rule that exists but has never been tested counts for little. Focus on **prioritised** techniques (from threat intelligence about attackers in your sector), not the whole matrix.

## Testing: purple teaming

**Purple teaming** means red team (attack simulation) and blue team (defenders) working **together**: the red side runs a technique, the blue side checks whether it was logged, detected and handled, and they fix gaps on the spot. Tools: **Atomic Red Team**, **MITRE Caldera**, commercial breach-and-attack simulation. Run regular, small exercises (a few techniques per month) rather than one big test a year, and re-test after changes.

## Maturity and improvement

Models such as **SOC-CMM** score people, process, technology and services. Common improvement priorities: fill critical log source gaps, tune the noisiest rules, write playbooks for the top incident types, automate enrichment, run tabletop and purple-team exercises, and invest in analyst training and rotation to prevent burnout.

## Common mistakes

- **Vanity metrics** and averages hiding the tail.
- **Coverage maps based on rule existence**, not testing.
- **Testing once a year.**
- **Metrics used to blame analysts.**
- **Ignoring burnout**: tired analysts miss attacks.

## Try it

Your SOC has 2 000 alerts per week, median MTTR of 6 hours, and 3 of 12 priority techniques detected and tested. Choose three improvements for next quarter.

Possible answer: tune or retire the noisiest rules (precision below 2%) to cut alert volume, and automate enrichment so triage is faster; build and purple-team test detections for the top missing priority techniques (for example credential dumping and lateral movement over RDP); write and automate playbooks for the most common true-positive alert types to reduce MTTR.

## Summary

- Measure speed, quality, workload, coverage and outcomes with medians and percentiles; avoid vanity metrics.
- Map tested detections to ATT&CK and focus on prioritised techniques.
- Improve continuously with purple-team testing, tuning, playbooks, automation and attention to analyst wellbeing.

## Key terms

- **Detection coverage:** Which attack techniques you can detect.
- **ATT&CK Navigator:** A tool for colouring ATT&CK matrices.
- **Purple teaming:** Red and blue teams testing detections together.
- **Precision (per rule):** True positives divided by alerts.
- **Percentile:** The value below which a given share of observations fall.
