---
title: Privacy, safety and ethics in XR
module: 6
position: 2
minutes: 40
objectives:
  - Identify sensitive XR data
  - Protect bystanders and users
  - Design for physical safety
skills: [xr-application-development]
sources:
  - title: "Nair et al.: Unique identification of 50,000+ virtual reality users from head and hand motion data (USENIX Security 2023)"
    url: https://arxiv.org/abs/2302.08927
  - title: "XR Safety Initiative (XRSI): Privacy and Safety Framework"
    url: https://xrsi.org/
  - title: "European Data Protection Supervisor: TechSonar, extended reality"
    url: https://edps.europa.eu/press-publications/publications/techsonar/extended-reality_en
---

## Why this matters

An XR device is a sensor platform worn on the face: cameras see the user's home and the people in it, microphones listen, eye trackers measure where attention goes and how pupils react, and motion sensors record how the body moves. Much of this is more revealing than it looks. At the same time, users are physically blind to their surroundings in VR, and immersive social spaces can make harassment feel physically real. Responsible XR developers treat privacy and safety as design requirements, not legal footnotes.

## Sensitive XR data

- **Camera and spatial data**: room meshes and images reveal homes, workplaces, documents on desks, bystanders' faces.
- **Eye tracking**: gaze reveals interests and attention; pupil responses and gaze patterns may reveal emotional state or health conditions.
- **Motion data**: body proportions and movement patterns are biometric. Nair et al. (USENIX Security 2023) identified 55,541 VR users with 94.33% accuracy from 100 seconds of head and hand motion (73.20% from 10 seconds).
- **Voice and hands**: biometric too.
- **Location** (outdoor AR) and **social interactions**.

## How identifying is motion?

The example creates a population of simulated users described by a few stable body and movement features (height, arm span, typical head tilt, hand-speed habits), then measures how often a nearest-neighbour classifier recognises a user from a new, noisy session, and how much coarsening the data (a privacy defence) reduces it:

```python
import numpy as np
from sklearn.neighbors import KNeighborsClassifier
rng = np.random.default_rng(12)
n = 2000
traits = np.c_[rng.normal(1.70, 0.09, n), rng.normal(1.72, 0.10, n), rng.normal(-8, 4, n), rng.normal(1.1, 0.3, n), rng.normal(0.35, 0.06, n)]
noise = np.array([0.005, 0.01, 0.8, 0.06, 0.012])           # session-to-session variation of each feature
def session(): return traits + rng.normal(0, noise, traits.shape)
def accuracy(transform):
    clf = KNeighborsClassifier(1).fit(transform(session()), np.arange(n))
    return (clf.predict(transform(session())) == np.arange(n)).mean()
scale = traits.std(axis=0)
identity = lambda x: x / scale
print(f"{n} users, 5 features, raw data:             re-identified {accuracy(identity):.1%}")
print(f"                  height and arm span only:  re-identified {accuracy(lambda x: x[:, :2] / scale[:2]):.1%}")
coarse = lambda x: np.round(x / (scale * 0.5)) * 0.5           # round each feature to half a standard deviation
print(f"                  features coarsened:        re-identified {accuracy(coarse):.1%}")
noisy = lambda x: (x + rng.normal(0, scale * 0.4, x.shape)) / scale
print(f"                  noise added before upload: re-identified {accuracy(noisy):.1%}")
print(f"chance level: {1 / n:.2%}")
```

```text
2000 users, 5 features, raw data:             re-identified 69.2%
                  height and arm span only:  re-identified 13.8%
                  features coarsened:        re-identified 46.0%
                  noise added before upload: re-identified 8.6%
chance level: 0.05%
```

Even five crude features re-identify a large share of 2,000 simulated users from a new session, more than a thousand times better than chance; just height and arm span already narrow it down substantially. Coarsening or adding noise reduces the risk but also reduces usefulness, and real motion data has far more detail than these five numbers, which is why the real study reached 94% among over 55,000 people. Treat motion telemetry as biometric data: collect only what you need, process it on the device where possible, aggregate it, and never sell or share it for profiling.

## Privacy by design

- **Minimise**: request only the permissions you need (scene, camera, eye tracking), when you need them, with clear explanations.
- **Process on device**: platforms often don't give apps raw camera access; use the runtime's derived data (planes, anchors) instead.
- **Retention and consent**: delete raw data quickly; explicit consent for eye tracking and recording; follow GDPR and local laws (biometric data is special-category data in the EU).
- **Bystanders**: indicate recording (lights, UI), blur faces in shared captures, avoid recording in private spaces.
- **Security**: encrypt stored maps and recordings, protect shared anchors and multi-user sessions.

## Physical and social safety

- Respect **boundaries** (guardian systems), warn users before fast or large movements, use passthrough for transitions, keep play areas clear.
- Avoid content that encourages running, jumping or leaning on virtual objects that don't exist.
- AR outdoors: don't distract users near traffic; limit use while walking.
- **Social VR**: personal space bubbles, mute and block, report tools, moderation, safe defaults for new users and minors (age-appropriate design).
- **Photosensitivity**: avoid rapid flashing; follow seizure-safety guidelines.

## Common mistakes

- **Uploading raw camera, eye or motion data** "for analytics".
- **Vague permission requests** at first launch.
- **No harassment protections** in social spaces.
- **Ignoring bystanders** in AR capture features.
- **Encouraging movement** beyond the play area.

## Try it

Your multiplayer VR fitness app wants to show friends' avatars moving in real time and keep workout statistics. What privacy and safety measures would you design?

Possible answer: send only the avatar pose data needed for rendering (at reduced precision) to friends the user has approved, not to everyone; compute workout statistics on the device and upload aggregates (calories estimate, duration) with consent, not raw motion streams; delete raw data; let users hide body proportions (avatar scaling) and play privately; offer mute, block and personal-space options; check the play boundary before high-intensity exercises and remind users to clear their space; provide age-appropriate defaults and a clear privacy notice.

## Summary

- XR collects highly sensitive data: room scans, gaze, voice and identifying motion; motion alone can identify users.
- Minimise, process on device, aggregate, get consent, protect bystanders and secure stored data.
- Design for physical safety (boundaries, passthrough, movement) and social safety (blocking, moderation, safe defaults).

## Key terms

- **Biometric data:** Data from physical or behavioural characteristics that can identify a person.
- **Data minimisation:** Collecting only data necessary for a purpose.
- **Guardian / boundary system:** A runtime feature warning users near the edge of their play area.
- **Personal space bubble:** A social VR feature keeping others' avatars at a distance.
- **Bystander privacy:** Protecting people who are captured by a device but aren't its user.
