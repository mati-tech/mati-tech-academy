---
title: Publishing on Google Play
module: 6
position: 2
minutes: 40
objectives:
  - Prepare a release build
  - Use testing tracks and staged rollouts
  - Meet store policies
skills: [android-data-quality-release]
sources:
  - title: "Play Console Help: App testing requirements for new personal developer accounts"
    url: https://support.google.com/googleplay/android-developer/answer/14151465
  - title: "Android Developers: Prepare your app for release"
    url: https://developer.android.com/studio/publish/preparing
  - title: "Play Console Help: Release app updates with staged rollouts"
    url: https://support.google.com/googleplay/android-developer/answer/6346149
---

## Why this matters

Publishing isn't a button at the end: it's a process with signing keys you must never lose, store listings, content ratings, data-safety declarations, testing requirements, policy reviews and gradual rollouts. Mistakes here cost weeks (a rejected review, a policy strike) or users (a crashing update sent to everyone at once). Planning the release process early makes launch day calm and every later update safe.

## Preparing a release

- **Build an Android App Bundle** (`.aab`) in release mode with R8 enabled; Play generates optimised APKs per device.
- **App signing**: Play App Signing keeps the app signing key in Google's infrastructure; you sign uploads with an **upload key** (which can be reset if lost). Store keystores and passwords securely, never in the repository.
- Increase **versionCode** for every upload; set a user-facing **versionName**.
- Meet the **target API level** requirement (API 36 for most new apps and updates from 31 August 2026).
- Remove debug logging, test endpoints and debuggable flags; test the release build itself.

## The Play Console

- **Store listing**: title, short and full description, screenshots for phones and tablets, feature graphic, icon; localised where possible.
- **Policy declarations**: content rating questionnaire, target audience, **Data safety** form (what data you collect, share, why, and security practices), sensitive permissions justification (location in the background, SMS, accessibility), ads, government or financial app requirements.
- **Testing tracks**: internal (up to 100 testers, fast), closed (invited groups), open (public beta), then production. **New personal developer accounts** must run a closed test with at least 12 testers opted in for at least 14 days before applying for production access.
- **Pre-launch report**: Play runs your app on real devices and reports crashes, accessibility and security warnings.

## Staged rollouts

A **staged rollout** releases an update to a percentage of users and increases it while you watch crash and ANR rates; you can halt it if something goes wrong. The example simulates rolling out an update with a hidden crash affecting one device family, with automatic halt rules:

```python
import numpy as np
rng = np.random.default_rng(31)
users = 400_000
baseline_crash = 0.0030                                   # crash rate of the current version per user-day
bad_device_share, bad_device_crash = 0.04, 0.08           # one device family hits a new crash
stages = [0.01, 0.05, 0.20, 0.50, 1.00]
def crash_rate(n):
    on_bad = rng.binomial(n, bad_device_share)
    crashes = rng.binomial(n - on_bad, baseline_crash) + rng.binomial(on_bad, bad_device_crash)
    return crashes / n
for pct in stages:
    n = int(users * pct)
    rate = crash_rate(n)
    status = "halt rollout, fix and release a new version" if rate > baseline_crash * 1.5 else "continue"
    print(f"stage {pct:4.0%}: {n:7,d} users, crash rate {rate:.3%} vs baseline {baseline_crash:.3%} -> {status}")
    if status != "continue":
        print(f"  users exposed to the bad build: {n:,} instead of {users:,}")
        break
```

```text
stage   1%:   4,000 users, crash rate 0.675% vs baseline 0.300% -> halt rollout, fix and release a new version
  users exposed to the bad build: 4,000 instead of 400,000
```

The crash affects only 4% of devices, but it more than doubles the overall crash rate, so the very first stage shows it and the rollout halts with only 1% of users affected, instead of everyone at once. In practice teams also watch Android vitals per device model, Firebase Crashlytics, reviews and business metrics, and use **in-app updates** to move users off a bad version quickly.

## After launch

- Respond to reviews; use Play's **pre-registration**, **custom store listings** and **store listing experiments** to improve conversion.
- Track **Android vitals** (crash rate, ANR rate, excessive wake-ups) against bad-behaviour thresholds.
- Plan regular updates: target API changes each year, dependency updates, security patches.
- Consider other stores and distribution channels (Galaxy Store, enterprise MDM) where relevant.

## Common mistakes

- **Losing the upload key** without enrolling in Play App Signing.
- **Incomplete or inaccurate Data safety forms** (rejections and enforcement).
- **Requesting sensitive permissions** without a clear core-feature justification.
- **Releasing to 100% at once.**
- **Testing only debug builds** before release.

## Try it

You're launching your first app from a new personal developer account in three weeks. Plan the release steps.

Possible answer: this week: finish a release build (AAB, R8, target API 36), enrol in Play App Signing, prepare the store listing, content rating, target audience and Data safety form; start a closed test immediately with at least 12 committed testers who stay opted in for 14 days, collecting feedback and fixing crashes from the pre-launch report and testers; in week three, apply for production access, then release with a staged rollout (for example 5%, 20%, 50%, 100%) while watching vitals and reviews; prepare a quick-fix process in case of problems.

## Summary

- Release builds are signed AABs with R8, increasing versionCode and a current target API level; Play App Signing protects the signing key.
- Complete store listing and policy declarations accurately; use internal, closed and open testing tracks (new personal accounts need a 12-tester, 14-day closed test).
- Roll out in stages with halt criteria and keep monitoring vitals, crashes and reviews after launch.

## Key terms

- **Android App Bundle:** The publishing format from which Play generates device-specific APKs.
- **Play App Signing:** Google managing the app signing key while you sign uploads.
- **Testing track:** A release channel for internal, closed or open testers.
- **Staged rollout:** Releasing an update to a growing percentage of users.
- **Data safety form:** Play's declaration of an app's data collection and sharing.
