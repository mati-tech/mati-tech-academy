---
title: Modern endpoint management
module: 1
position: 1
minutes: 25
preview: true
objectives:
  - Explain MDM, UEM and co-management
  - Compare on-premises and cloud management
  - Describe the endpoint team's responsibilities
skills: [endpoint-provisioning-configuration]
sources:
  - title: "Microsoft Learn: What is Microsoft Intune"
    url: https://learn.microsoft.com/en-us/mem/intune/fundamentals/what-is-intune
  - title: "Microsoft Learn: Co-management for Windows devices"
    url: https://learn.microsoft.com/en-us/mem/configmgr/comanage/overview
  - title: "Wikipedia: Mobile device management"
    url: https://en.wikipedia.org/wiki/Mobile_device_management
---

## Why this matters

Every laptop, phone and tablet in an organisation is a door into its data. When people worked in one office on domain-joined desktops, Group Policy and imaging handled most of it. Today devices live in homes, cafés and airports, run several operating systems and connect straight to cloud services. **Endpoint management** is how IT keeps them configured, updated, secure and supportable without touching each one by hand.

## What counts as an endpoint

Laptops and desktops (Windows, macOS, Linux), phones and tablets (iOS/iPadOS, Android), shared devices (kiosks, meeting room PCs, warehouse scanners), virtual desktops, and increasingly specialised devices (rugged tablets, point-of-sale terminals). Servers and IoT devices are usually managed by other teams with different tools, though the ideas overlap.

## The tools, from old to new

| Approach | How it works | Typical tools |
|---|---|---|
| **Imaging and Group Policy** | Build a "golden image", join devices to AD, configure with GPOs on the corporate network | WDS/MDT, Group Policy |
| **Client management** | An agent on each PC handles software, updates, inventory; best on the corporate network | Microsoft Configuration Manager (SCCM/MECM), Ivanti, ManageEngine Endpoint Central |
| **MDM (mobile device management)** | The OS's built-in management channel receives policies from the cloud over the internet | Intune, Jamf, Workspace ONE, Kandji, Google endpoint management |
| **UEM (unified endpoint management)** | One console for all platforms: MDM plus app management, security and analytics | Intune, Workspace ONE, Ivanti Neurons, ManageEngine |
| **MAM (mobile application management)** | Protects corporate data inside apps, without managing the whole device (BYOD) | Intune app protection policies |

**Co-management** lets Windows devices be managed by Configuration Manager and Intune at the same time, moving workloads (updates, compliance, apps) to the cloud one by one: a common path for organisations with a large on-premises estate.

In Russia and other markets where Western cloud services are restricted, organisations often use local or self-hosted tools (for example Kaspersky Security Center for protection and inventory, or self-hosted UEM products) together with Group Policy and configuration management. The concepts in this course apply to all of them; the examples mostly use Intune because it's widely documented.

## Cloud versus on-premises

| | Cloud MDM/UEM | On-premises management |
|---|---|---|
| Reaches devices | Anywhere with internet | Mainly on the corporate network or VPN |
| Infrastructure | Vendor-run | Your servers, databases, distribution points |
| Identity | Cloud identity (Entra ID, Okta) or hybrid | Active Directory |
| Strengths | Remote work, zero-touch provisioning, conditional access | Deep control, large software deployments, offline sites |
| Concerns | Data residency, vendor dependence, internet bandwidth | Maintenance effort, VPN dependence |

## What the endpoint team does

- **Provisioning**: new devices ready on day one.
- **Configuration**: policies for security, network, productivity.
- **Applications**: packaging, deployment, licence tracking.
- **Updates**: OS, apps, drivers, firmware.
- **Security**: encryption, hardening, protection, compliance.
- **Support**: remote help, troubleshooting, reporting.
- **Lifecycle**: inventory, repairs, replacements, secure disposal.

It works closely with the service desk (lesson 5.3), security operations (EDR alerts), identity (accounts and access) and procurement.

## Common mistakes

- **Managing by hand**: remote-desktop into each device to change a setting.
- **Two tools fighting**: a GPO and an MDM profile setting the same thing differently.
- **Ignoring non-Windows devices** ("we only manage PCs") while executives read email on unmanaged phones.
- **Treating MDM as only a security tool** and forgetting user experience.
- **No owner** for endpoint management, so policies grow without review.

## Try it

A 600-person company has domain-joined Windows PCs managed by Group Policy and a WSUS server, 120 MacBooks managed by nobody, and personal phones reading email. Half the staff now work remotely. Sketch a target approach.

Possible answer: adopt a UEM (for example Intune, or a self-hosted equivalent where cloud use is restricted) with hybrid or cloud identity; move Windows update and compliance workloads to it (co-management if Configuration Manager exists, otherwise directly), replacing WSUS with update rings; enrol Macs with Apple Business Manager and an MDM; protect email on personal phones with app protection policies rather than full device management; tie access to device compliance; migrate in pilots, not all at once.

## Summary

- Endpoints include laptops, desktops, phones, tablets and shared devices; managing them at scale needs tools, not hands.
- Approaches range from imaging and Group Policy, to client management agents, to MDM, UEM and MAM; co-management bridges old and new.
- The endpoint team owns provisioning, configuration, apps, updates, security, support and lifecycle.

## Key terms

- **Endpoint:** A user or shared device that connects to organisational resources.
- **MDM:** Mobile device management through the OS's built-in management channel.
- **UEM:** Unified endpoint management across all device types.
- **MAM:** Mobile application management, protecting data inside apps.
- **Co-management:** Managing Windows devices with Configuration Manager and Intune together.
