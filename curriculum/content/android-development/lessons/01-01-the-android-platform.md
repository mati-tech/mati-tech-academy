---
title: The Android platform
module: 1
position: 1
minutes: 25
preview: true
objectives:
  - Describe Android's architecture
  - Explain API levels and fragmentation
  - Choose minimum and target SDK versions
skills: [android-ui-development]
sources:
  - title: "Android Developers: Platform architecture"
    url: https://developer.android.com/guide/platform
  - title: "Android Developers: Meet Google Play's target API level requirement"
    url: https://developer.android.com/google/play/requirements/target-sdk
  - title: "Android Developers: uses-sdk (minSdk, targetSdk, compileSdk)"
    url: https://developer.android.com/guide/topics/manifest/uses-sdk-element
---

## Why this matters

Android runs on billions of devices from hundreds of manufacturers: phones, tablets, foldables, watches, TVs, cars and headsets, with screen sizes from 1 to 100 inches and Android versions several years apart. That reach is Android's great strength and its main engineering challenge. Before writing code, you need to know how the platform is built, what an **API level** is, and how to choose which devices your app supports.

## How Android is built

From the bottom up:

1. **Linux kernel**: processes, memory, drivers, security (each app runs as its own Linux user in a sandbox).
2. **Hardware abstraction layer (HAL)**: standard interfaces to cameras, sensors, audio, implemented by device makers.
3. **Android Runtime (ART)**: runs app code compiled to DEX bytecode, with ahead-of-time and just-in-time compilation and garbage collection; native libraries (C/C++) alongside.
4. **Java/Kotlin API framework**: activities, services, content providers, the window and package managers, notifications, location and more.
5. **Apps**: system apps and yours, distributed as **APKs** (built from **Android App Bundles** by Google Play) and installed per user.

An app is made of components declared in its **manifest**: **activities** (screens/entry points), **services** (background work), **broadcast receivers** (system events) and **content providers** (shared data); components talk through **intents**. Modern apps usually have one activity and build all screens with Jetpack Compose.

## API levels and SDK versions

Every Android release has an **API level** (Android 14 is API 34, Android 15 is API 35, Android 16 is API 36). Your build declares:

- **minSdk**: the oldest version your app installs on. Lower reaches more devices but means handling missing APIs.
- **targetSdk**: the version you've tested against; the system applies that version's behaviour changes to your app. Google Play requires a recent one: from 31 August 2026, new apps and updates must target API 36 (Android 16) for most app types.
- **compileSdk**: the API level you compile against (usually the latest), so you can use new APIs behind version checks.

Jetpack libraries (AndroidX) backport many features to older versions, which is why most new APIs come through libraries rather than the platform.

## Choosing minSdk

The example uses an illustrative distribution of active devices by API level (Android Studio shows current figures in the new-project wizard) to see how many users each minSdk reaches, and what features each choice gives you without workarounds:

```python
share = {24: 1.5, 25: 0.6, 26: 1.4, 27: 1.6, 28: 3.8, 29: 7.5, 30: 11.0, 31: 9.5, 32: 2.0, 33: 15.5, 34: 21.0, 35: 18.5, 36: 6.1}  # % of devices (illustrative)
features = {24: "baseline for most Jetpack libraries", 26: "adaptive icons, notification channels", 29: "scoped storage, dark theme",
            31: "Material You dynamic colour, exact-alarm limits", 33: "per-app language, notification permission"}
total = sum(share.values())
for min_sdk in (24, 26, 29, 31, 33):
    reach = sum(v for k, v in share.items() if k >= min_sdk) / total
    print(f"minSdk {min_sdk}: reaches {reach:6.1%} of the devices listed; new at this level: {features[min_sdk]}")
```

```text
minSdk 24: reaches 100.0% of the devices listed; new at this level: baseline for most Jetpack libraries
minSdk 26: reaches  97.9% of the devices listed; new at this level: adaptive icons, notification channels
minSdk 29: reaches  91.1% of the devices listed; new at this level: scoped storage, dark theme
minSdk 31: reaches  72.6% of the devices listed; new at this level: Material You dynamic colour, exact-alarm limits
minSdk 33: reaches  61.1% of the devices listed; new at this level: per-app language, notification permission
```

Moving minSdk from 24 to 26 loses only a couple of percent of devices; going to 31 or 33 loses a large share. Most teams choose a minSdk that covers roughly 95% or more of their target market, then use version checks (`if (Build.VERSION.SDK_INT >= ...)`) and AndroidX for newer features. Your own user analytics matter more than global figures: an app for a company's new devices can use a high minSdk; an app for a market with many older phones needs a lower one.

## Common mistakes

- **Targeting an old SDK** and hitting Play's requirements at release time.
- **Choosing minSdk by habit** instead of from your users.
- **Calling new APIs without version checks**, crashing on older devices.
- **Testing only on one flagship phone.**
- **Ignoring other form factors** (tablets, foldables, Chromebooks) that run your app anyway.

## Try it

A charity is building an app for community health workers who mostly use donated, older phones. How would you choose minSdk and what would you test on?

Possible answer: find out which devices and Android versions the workers actually have (a short survey or the charity's device inventory), choose a minSdk covering almost all of them (possibly 24–26), check that key libraries support it, and test on the oldest and lowest-memory devices in use, with slow networks and small screens; keep the app small, offline-capable and light on memory, while still targeting the latest SDK for Play requirements.

## Summary

- Android layers apps over the framework, ART, HAL and Linux kernel; apps are sandboxed and built from manifest-declared components.
- API levels identify releases; minSdk sets reach, targetSdk sets behaviour (and must meet Play's requirements), compileSdk enables new APIs.
- Choose minSdk from your users' devices; use AndroidX and version checks for newer features.

## Key terms

- **API level:** An integer identifying an Android framework version.
- **minSdk / targetSdk / compileSdk:** Oldest supported, tested-against and compiled-against API levels.
- **ART:** The Android Runtime that executes app code.
- **Android App Bundle:** The publishing format from which Play generates optimised APKs.
- **AndroidX (Jetpack):** Libraries that provide modern APIs across Android versions.
