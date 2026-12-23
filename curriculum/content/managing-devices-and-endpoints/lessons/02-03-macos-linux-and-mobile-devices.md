---
title: macOS, Linux and mobile devices
module: 2
position: 3
minutes: 35
objectives:
  - Manage macOS with profiles and Jamf-style tools
  - Manage Linux with configuration management
  - Protect BYOD data with app protection policies
skills: [endpoint-provisioning-configuration, endpoint-security-compliance]
sources:
  - title: "Apple Platform Deployment guide"
    url: https://support.apple.com/guide/deployment/welcome/web
  - title: "Ansible documentation"
    url: https://docs.ansible.com/
  - title: "Microsoft Learn: App protection policies overview"
    url: https://learn.microsoft.com/en-us/mem/intune/apps/app-protection-policy
---

## Why this matters

Most organisations aren't Windows-only. Designers and developers use Macs, engineers use Linux, and everyone has a phone. Unmanaged platforms become the gap attackers use and auditors find. Each platform has its own management model; the goals (inventory, configuration, updates, security, compliance) stay the same.

## macOS

- **Enrolment** via Automated Device Enrollment (lesson 1.3) into an MDM: Jamf Pro, Kandji, Mosyle, Intune, Workspace ONE.
- **Configuration profiles** (.mobileconfig payloads): Wi-Fi, VPN, certificates, FileVault, firewall, passcode, restrictions, **PPPC** (privacy preferences: pre-approving security tools' access to files, screen recording), system extensions, login items.
- **Declarative Device Management** (DDM): newer Apple model where devices apply and report state autonomously, used for software update enforcement and status reporting.
- **Software updates**: MDM-enforced deadlines via DDM; apps via the App Store (Apple Business Manager volume purchase) or packages (.pkg) deployed by the MDM.
- **Scripts and extension attributes** (Jamf) gather extra inventory and fix gaps, like PowerShell remediations on Windows.
- **Platform SSO** and Kerberos single sign-on extensions integrate Macs with Entra ID or AD.
- A configuration profile is an XML plist; a fragment enforcing a screen saver password:

```xml
<dict>
  <key>PayloadType</key>             <string>com.apple.screensaver</string>
  <key>PayloadIdentifier</key>       <string>com.example.screensaver.lock</string>
  <key>idleTime</key>                <integer>600</integer>
  <key>askForPassword</key>          <true/>
  <key>askForPasswordDelay</key>     <integer>0</integer>
</dict>
```

## Linux

Linux desktops and workstations are often managed with **configuration management** rather than MDM: **Ansible**, Puppet, Chef or Salt, plus package repositories, with some UEMs (Intune for Ubuntu and RHEL, others) offering inventory and compliance. An Ansible playbook expresses the desired state, and Ansible changes only what differs:

```yaml
# workstation.yml
- hosts: linux_workstations
  become: true
  tasks:
    - name: Security updates applied automatically (Debian/Ubuntu)
      ansible.builtin.apt:
        name: unattended-upgrades
        state: present
    - name: Screen locks after 10 minutes (GNOME)
      ansible.builtin.copy:
        dest: /etc/dconf/db/local.d/00-screensaver
        content: |
          [org/gnome/desktop/session]
          idle-delay=uint32 600
          [org/gnome/desktop/screensaver]
          lock-enabled=true
      notify: update dconf
    - name: Firewall enabled
      community.general.ufw:
        state: enabled
        policy: deny
        direction: incoming
  handlers:
    - name: update dconf
      ansible.builtin.command: dconf update
```

Disk encryption (LUKS) is set at installation; inventory and EDR agents complete the picture. In Russia, domestic distributions (Astra Linux, RED OS, ALT) are common in government and state companies, with their own management tools, but the same configuration-management principles apply.

## Mobile devices

| Model | Who owns the device | IT controls | Typical use |
|---|---|---|---|
| Fully managed (corporate) | Organisation | Whole device: apps, settings, wipe, location for lost devices | Corporate phones, frontline devices |
| Dedicated / kiosk | Organisation | Locked to one or a few apps | Warehouse scanners, signage |
| Work profile / User Enrollment | Employee | Work container only | BYOD with work apps |
| **App protection (MAM) without enrolment** | Employee | Data inside managed apps only | BYOD email and Office apps |

**App protection policies** keep corporate data inside managed apps: require a PIN or biometrics to open them, block copy-paste and "save as" to personal apps, encrypt app data, and **selectively wipe** corporate data if the user leaves or the device is lost, without touching personal photos. Combined with conditional access (lesson 4.3) requiring approved apps, they protect email on personal phones without managing them.

## Common mistakes

- **Unmanaged Macs** because "Macs don't get viruses".
- **Forgetting PPPC profiles**, so security tools can't see files and users get confusing prompts.
- **Manual Linux configuration** that drifts between machines.
- **Full management of personal phones** when app protection would do.
- **Allowing copy-paste** from work apps to personal apps, defeating app protection.

## Try it

A design team of 30 uses Macs; engineers have 15 Ubuntu laptops; everyone reads email on personal phones. Propose management for each group.

Possible answer: Macs: Apple Business Manager + MDM (Jamf or Intune) with ADE, FileVault with escrowed recovery keys, firewall, PPPC for the EDR, OS update deadlines via DDM, apps via VPP and packages. Ubuntu: Ansible playbooks in Git for baseline settings, unattended security upgrades, LUKS at install, EDR agent, inventory via the UEM or an agent; changes reviewed through pull requests. Phones: app protection policies on Outlook and Teams with PIN, copy-paste restrictions and selective wipe, enforced by conditional access requiring approved apps.

## Summary

- macOS is managed through ADE, configuration profiles, DDM, PPPC and MDM scripts; Linux through configuration management with encryption and agents.
- Mobile devices are fully managed, dedicated, work-profile or MAM-only depending on ownership and use.
- App protection policies with conditional access protect corporate data on personal phones without managing the device.

## Key terms

- **Configuration profile (Apple):** An XML payload of settings installed by MDM.
- **PPPC:** Privacy Preferences Policy Control for approving app access on macOS.
- **DDM:** Apple's Declarative Device Management.
- **Configuration management:** Tools that enforce desired state (Ansible, Puppet).
- **App protection policy:** Rules protecting data inside managed mobile apps.
- **Selective wipe:** Removing only corporate data from a device.
