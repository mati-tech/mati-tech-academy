---
title: Responsible computer vision
module: 6
position: 2
minutes: 35
objectives:
  - Identify privacy and bias risks
  - Apply laws and policies to face and person analysis
  - Design for consent and minimisation
skills: [vision-systems-deployment]
sources:
  - title: "Buolamwini and Gebru (2018): Gender Shades"
    url: https://proceedings.mlr.press/v81/buolamwini18a.html
  - title: "NIST FRVT/FRTE: Face recognition demographic effects (NISTIR 8280)"
    url: https://nvlpubs.nist.gov/nistpubs/ir/2019/NIST.IR.8280.pdf
  - title: "EU AI Act (Regulation (EU) 2024/1689)"
    url: https://eur-lex.europa.eu/eli/reg/2024/1689/oj
---

## Why this matters

Cameras see people. Vision systems can identify individuals in crowds, track them across a city, infer age or emotion, and make decisions about them, often without their knowledge. Errors aren't evenly spread: the Gender Shades study found commercial gender classifiers erred far more often on darker-skinned women than on lighter-skinned men, and NIST's evaluations found demographic differences in many face recognition algorithms. Wrongful arrests based on face recognition matches have been reported. Engineers who build vision systems carry real responsibility for how they're designed and used.

## Risks

- **Privacy and surveillance**: images of people are personal data; faces are **biometric** data (special categories under GDPR, and biometric personal data under Russia's 152-FZ, which generally requires written consent).
- **Bias**: unequal error rates across skin tones, genders, ages, disabilities, clothing, cultures, caused by unrepresentative training data, label bias and sensor issues (exposure tuned for lighter skin).
- **Function creep**: a system bought for safety ends up used for monitoring employees or tracking protesters.
- **Misplaced trust**: operators over-trust a match score ("the computer said so").
- **Security**: adversarial patches, spoofing (photos or masks fooling face login), and leaks of stored images.
- **Inferences of dubious validity**: "emotion recognition" or "criminality" prediction from faces rests on weak science.

## Law and policy

- **EU AI Act**: bans some practices (untargeted scraping of facial images to build databases, emotion recognition in workplaces and schools, most real-time remote biometric identification in public by police with narrow exceptions) and classes many biometric systems as high-risk with strict requirements.
- **GDPR / 152-FZ**: lawful basis and often explicit consent for biometrics, purpose limitation, minimisation, storage limits, data subject rights, notices for video surveillance.
- **Local rules**: some cities and states restrict police or government use of face recognition; workplace laws limit employee monitoring.
- **Organisational policy**: acceptable-use rules, impact assessments (DPIA), human review requirements.

## Measuring bias

Report error rates per group, with uncertainty, on a test set annotated for the relevant attributes (collected with consent):

```python
import numpy as np
groups = {  # group: (genuine comparisons, false non-matches, impostor comparisons, false matches)
    "group A": (4000, 60, 200000, 20),
    "group B": (4000, 132, 200000, 96),
    "group C": (1200, 54, 60000, 41),
}
def wilson(k, n, z=1.96):
    p = k / n; d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d; h = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return c - h, c + h
base_fmr = groups["group A"][3] / groups["group A"][2]
for g, (gen, fnm, imp, fm) in groups.items():
    fnmr, fmr = fnm / gen, fm / imp
    lo, hi = wilson(fm, imp)
    print(f"{g}: false non-match {fnmr:.2%}  false match {fmr * 1e4:.1f} per 10,000 "
          f"(95% CI {lo * 1e4:.1f}-{hi * 1e4:.1f}), {fmr / base_fmr:.1f}x group A")
```

```text
group A: false non-match 1.50%  false match 1.0 per 10,000 (95% CI 0.6-1.5), 1.0x group A
group B: false non-match 3.30%  false match 4.8 per 10,000 (95% CI 3.9-5.9), 4.8x group A
group C: false non-match 4.50%  false match 6.8 per 10,000 (95% CI 5.0-9.3), 6.8x group A
```

(The numbers are illustrative.) A single threshold produces very different false match rates across groups; in an identification system used by police, a higher false match rate means more innocent people from that group flagged. Mitigations: better training data, per-condition evaluation, operating thresholds chosen for the worst group, human review with clear guidance, or deciding not to deploy.

## Designing responsibly

- **Question the need**: can the goal be reached without identifying people (count heads from overhead, detect queues without faces)?
- **Minimise**: process on the device, keep only aggregates, blur faces and plates by default, delete images quickly.
- **Consent and notice**: clear signs, opt-in for biometric features (face login), alternatives for people who decline.
- **Human oversight**: no consequential decision on a match alone; record reviewer decisions.
- **Document**: purpose, data sources, evaluation by group, limitations (model cards, datasheets), and an impact assessment.
- **Secure**: access controls, encryption, audit logs, anti-spoofing (liveness detection).

## Common mistakes

- **"It's only cameras we already have"**: new analytics change the risk.
- **Reporting average accuracy only.**
- **Scraped datasets** with no consent or licence.
- **Emotion or personality inference** treated as reliable.
- **No exit**: systems that can't be switched off or limited after concerns arise.

## Try it

An office building wants face recognition at the entrance instead of badges. List the questions you'd ask and a design that reduces risk.

Possible answer: questions: what problem does it solve that badges don't; lawful basis and consent (152-FZ/GDPR treat face templates as biometric data); can employees opt out; who can access data; retention; accuracy by group; spoofing protection; could it be used for attendance monitoring (function creep). Design: opt-in with badges or PIN as an equal alternative; templates stored encrypted on the access system (or on the employee's badge/phone), not raw images; liveness detection; no use beyond door access, written in policy; evaluation across demographic groups; deletion when employment ends; DPIA before launch.

## Summary

- Vision systems that see people raise privacy, bias, function-creep, over-trust, security and validity risks.
- Laws (EU AI Act, GDPR, 152-FZ and local rules) restrict biometric and surveillance uses and require consent, minimisation and assessments.
- Measure errors per group with uncertainty, minimise data, ensure consent and human oversight, document limitations, and be willing not to deploy.

## Key terms

- **Biometric data:** Data from physical characteristics used to identify people.
- **False match / false non-match:** Wrongly matching different people / failing to match the same person.
- **Function creep:** Using a system beyond its original purpose.
- **DPIA:** Data protection impact assessment.
- **Liveness detection:** Checking that a real, present person is in front of the camera.
- **Model card:** Documentation of a model's intended use, performance and limitations.
