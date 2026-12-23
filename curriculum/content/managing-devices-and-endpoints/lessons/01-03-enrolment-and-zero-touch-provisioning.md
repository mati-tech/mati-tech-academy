---
title: Enrolment and zero-touch provisioning
module: 1
position: 3
minutes: 30
objectives:
  - Explain Autopilot, Apple ADE and Android zero-touch
  - Choose enrolment methods for corporate and BYOD devices
  - Design a first-day setup experience
skills: [endpoint-provisioning-configuration]
sources:
  - title: "Microsoft Learn: Windows Autopilot overview"
    url: https://learn.microsoft.com/en-us/autopilot/overview
  - title: "Apple Platform Deployment: Automated Device Enrollment"
    url: https://support.apple.com/guide/deployment/welcome/web
  - title: "Android Enterprise: zero-touch enrollment"
    url: https://www.android.com/enterprise/management/zero-touch/
---

## Why this matters

The old way to prepare a laptop was to unbox it in IT, wipe it, install an image, join the domain, install apps, and hand it over a few days later. With remote staff and hundreds of new devices a year, that doesn't scale. **Zero-touch provisioning** lets a device ship straight from the vendor to the employee, who signs in and gets a fully managed, configured device in under an hour, while IT never touches it.

## How zero-touch works

1. The reseller or vendor **registers the device's hardware ID** (hardware hash or serial) with your organisation's tenant when you buy it.
2. The device ships to the user, sealed.
3. On first boot and internet connection, the device contacts the vendor's service, which says "this device belongs to Example Ltd, enrol it in their MDM".
4. The user signs in with their work account; enrolment is **mandatory and can't be skipped**.
5. Policies, certificates, Wi-Fi and VPN profiles and required apps install; the device is ready.

| Platform | Service | Registration | Notes |
|---|---|---|---|
| Windows | **Windows Autopilot** | Hardware hash uploaded by OEM/reseller or by IT | User-driven, self-deploying (kiosks), pre-provisioned ("white glove") modes; Enrollment Status Page blocks use until required apps install |
| macOS, iOS, iPadOS | **Automated Device Enrollment** via Apple Business Manager (or School Manager) | Purchased from Apple or authorised resellers, or added with Apple Configurator | Supervised mode allows deeper control; MDM profile can't be removed by the user |
| Android | **Zero-touch enrollment** (or Samsung Knox Mobile Enrollment) | Reseller assigns devices to your account | Fully managed or dedicated (kiosk) modes |
| ChromeOS | Zero-touch enrolment | Reseller | Managed through Google Admin |

Because the hardware is registered, a stolen device that's wiped and reset still enrols back into your management on next boot, which is a useful anti-theft property.

## Enrolment methods for other cases

- **Existing Windows PCs**: hybrid join with Group Policy auto-enrolment, Configuration Manager co-management, or register them for Autopilot and reset.
- **BYOD Windows/macOS**: user-initiated enrolment ("work or school account"), with less control; often better to use virtual desktops or browser access.
- **BYOD phones**: Android **work profile** (separate container for work apps and data) or iOS **User Enrollment** / account-driven enrolment, which give IT control of work data only; or MAM without enrolment (lesson 2.3).
- **Shared and kiosk devices**: self-deploying modes, single-app or multi-app kiosk profiles.

## Choosing by ownership

| | Corporate-owned | Personally owned (BYOD) |
|---|---|---|
| Enrolment | Zero-touch, mandatory, supervised | Optional, user-initiated, or none |
| IT control | Full device | Work data/apps only |
| Wipe | Full wipe allowed | Selective wipe of work data only |
| Privacy | Corporate policy applies | IT can't see personal apps, photos, location |

Tell users clearly what IT can and can't see; this builds trust and is required by privacy law in many countries (GDPR, 152-FZ).

## Designing the first day

- **Ship to the user** with a printed one-page guide ("connect to Wi-Fi, sign in with your email, wait about 30 minutes").
- **Pre-create the account** with a temporary access method (temporary access pass or a one-time password delivered securely) so passwordless sign-in or MFA can be set up during setup.
- **Install only essentials during setup** (security agent, VPN, browser, Office); the rest installs later in the background, so setup doesn't take two hours.
- **Show progress** (Enrollment Status Page) and have a helpline ready for the first week.
- **Measure**: setup time, failures, tickets per new device.

## Common mistakes

- **Devices bought outside the registration channel**, so zero-touch doesn't work.
- **Too many required apps** during setup, causing timeouts and failures.
- **Letting users skip enrolment** on corporate devices.
- **Full device management of personal phones**, which users resent and privacy law may limit.
- **Never testing** the end-to-end experience with a real new device.

## Try it

A company is hiring 80 remote employees across Russia over three months, each getting a Windows laptop and a corporate Android phone. Design provisioning.

Possible answer: buy laptops from a reseller that registers Autopilot hashes to the tenant and ships directly to employees; Autopilot user-driven mode with an Enrollment Status Page requiring only the security agent, VPN and core apps; temporary access passes sent to the employee's personal email or by the manager for first sign-in and MFA setup. Phones via Android zero-touch (or Knox) in fully managed mode with work apps assigned. A one-page guide in the box, support hotline for day one, and a pilot with five new hires first; measure setup time and tickets.

## Summary

- Zero-touch provisioning (Autopilot, Apple ADE, Android zero-touch) registers devices at purchase so they enrol automatically and mandatorily on first boot.
- Choose enrolment by ownership: full control for corporate devices, work-only control or app protection for BYOD, special modes for kiosks.
- Design the first day around a short setup, essential apps first, secure first sign-in and measured outcomes.

## Key terms

- **Zero-touch provisioning:** Devices configure themselves from the vendor to the user without IT handling them.
- **Windows Autopilot:** Microsoft's zero-touch provisioning for Windows.
- **Automated Device Enrollment (ADE):** Apple's zero-touch enrolment via Apple Business Manager.
- **Supervised mode:** A higher level of control on Apple devices.
- **Work profile:** A separate container for work data on Android.
- **Enrollment Status Page:** A setup screen that waits for required policies and apps.
