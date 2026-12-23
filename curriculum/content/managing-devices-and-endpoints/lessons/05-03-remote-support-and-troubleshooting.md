---
title: Remote support and troubleshooting
module: 5
position: 3
minutes: 35
objectives:
  - Support users remotely and securely
  - Troubleshoot enrolment and policy problems
  - Collect logs and diagnostics
skills: [endpoint-provisioning-configuration]
sources:
  - title: "Microsoft Learn: Troubleshoot Windows device enrollment in Intune"
    url: https://learn.microsoft.com/en-us/troubleshoot/mem/intune/device-enrollment/troubleshoot-windows-enrollment-errors
  - title: "Microsoft Learn: Collect diagnostics from a Windows device"
    url: https://learn.microsoft.com/en-us/mem/intune/remote-actions/collect-diagnostics
  - title: "Microsoft Learn: Remote Help"
    url: https://learn.microsoft.com/en-us/mem/intune/fundamentals/remote-help
---

## Why this matters

When a device misbehaves, the user is usually somewhere else: at home, in another city, on a train. Endpoint teams support them through **remote tools** and **diagnostics** rather than desk visits. Enrolment failures, policies not applying and apps not installing are the most common problems in managed fleets; knowing where the logs are and how the pieces fit turns hours of guessing into minutes.

## Secure remote support

- Use tools integrated with identity and logging: Intune Remote Help, Quick Assist (consumer-grade, beware of scams), business editions of TeamViewer or AnyDesk, self-hosted RustDesk, or tools built into the UEM.
- **Verify the user** and get consent before connecting; show who's connecting.
- **Role-based access**: tier 1 can view and control, only specific roles can elevate.
- **Record sessions** or at least log who connected to what and when.
- Never ask users for their passwords; use your own admin credentials through elevation features.
- Beware **support scams**: attackers impersonate IT and ask users to start Quick Assist. Tell users how real IT contacts them.

## Remote actions

Most UEMs offer: sync, restart, collect diagnostics, run a remediation, rotate BitLocker key or LAPS password, locate (mobile), lock, reset passcode, retire, wipe, and **fresh start** (reinstall Windows keeping user data optional). For many hard problems, **reset and re-provision** with Autopilot is faster than repair.

## Troubleshooting map

| Symptom | Check first | Where |
|---|---|---|
| Device won't enrol | Licence, enrolment restrictions (platform, personal devices), device limit per user, MDM user scope, network/proxy to enrolment endpoints | Enrolment error code; Event Viewer → DeviceManagement-Enterprise-Diagnostics-Provider |
| Autopilot profile not applied | Hardware hash registered? Profile assigned to the device group? | Autopilot devices list; `mdmdiagnosticstool.exe -area Autopilot -cab` |
| Policy not applying | Assignment (groups, filters), conflict, applicability (OS edition), sync time | Device configuration report; MDM diagnostic report (Settings → Accounts → Access work or school → Export) |
| App not installing | Requirements, detection rule, install command, dependencies, content download | Intune Management Extension logs: `C:\ProgramData\Microsoft\IntuneManagementExtension\Logs\` |
| Device non-compliant | Which setting fails; grace period; last check-in | Compliance report per device |
| macOS profile/app issue | Profiles installed, MDM commands queued | `profiles status -type enrollment`, `log show --predicate 'subsystem == "com.apple.ManagedClient"'`, Jamf/MDM logs |

## Reading logs

Logs are long; search for errors around the time of the problem and match them to the component. A small helper that pulls errors and app results out of an Intune Management Extension-style log excerpt:

```python
import re

log = r"""
<![LOG[[Win32App] Processing app (id=6f1c..., name = 7-Zip 24.09)]LOG]!><time="09:12:04.112" date="12-23-2026" component="AppWorkload">
<![LOG[[Win32App] Requirement met: OS 10.0.26100, x64, free disk 48 GB]LOG]!><time="09:12:04.220" date="12-23-2026" component="AppWorkload">
<![LOG[[Win32App] Download content: completed, hash verified]LOG]!><time="09:12:15.904" date="12-23-2026" component="AppWorkload">
<![LOG[[Win32App] Launch Win32AppInstaller in machine session: msiexec /i "7z2409-x64.msi" /qn]LOG]!><time="09:12:16.010" date="12-23-2026" component="AppWorkload">
<![LOG[[Win32App] Installation is done, collecting result, exit code = 0]LOG]!><time="09:12:21.488" date="12-23-2026" component="AppWorkload">
<![LOG[[Win32App] Detection: file C:\Program Files\7-Zip\7z.exe version 24.09 >= 24.09: detected]LOG]!><time="09:12:21.530" date="12-23-2026" component="AppWorkload">
<![LOG[[Win32App] Processing app (id=a93e..., name = TaxReport 2026.4)]LOG]!><time="09:13:02.004" date="12-23-2026" component="AppWorkload">
<![LOG[[Win32App] Launch Win32AppInstaller in machine session: setup.exe /S]LOG]!><time="09:13:02.300" date="12-23-2026" component="AppWorkload">
<![LOG[[Win32App] Installation is done, collecting result, exit code = 0]LOG]!><time="09:13:40.120" date="12-23-2026" component="AppWorkload">
<![LOG[[Win32App] Detection: registry HKLM\SOFTWARE\TaxReport\Version = <not found>: not detected]LOG]!><time="09:13:40.200" date="12-23-2026" component="AppWorkload">
<![LOG[[Win32App] App TaxReport 2026.4 failed: The application was not detected after installation completed successfully (0x87D1041C)]LOG]!><time="09:13:40.210" date="12-23-2026" component="AppWorkload">
"""
entry = re.compile(r'<!\[LOG\[(?P<msg>.*?)\]LOG\]!><time="(?P<time>[\d:]+)\.\d+"')
current = None
for m in entry.finditer(log):
    msg, t = m["msg"], m["time"]
    if app := re.search(r"name = (.+?)\)", msg): current = app[1]
    if "exit code" in msg or "Detection:" in msg or "failed" in msg:
        print(f"{t} [{current}] {msg.split('] ', 1)[1]}")
```

```text
09:12:21 [7-Zip 24.09] Installation is done, collecting result, exit code = 0
09:12:21 [7-Zip 24.09] Detection: file C:\Program Files\7-Zip\7z.exe version 24.09 >= 24.09: detected
09:13:40 [TaxReport 2026.4] Installation is done, collecting result, exit code = 0
09:13:40 [TaxReport 2026.4] Detection: registry HKLM\SOFTWARE\TaxReport\Version = <not found>: not detected
09:13:40 [TaxReport 2026.4] App TaxReport 2026.4 failed: The application was not detected after installation completed successfully (0x87D1041C)
```

The second app installed successfully (exit code 0) but its **detection rule** looks for a registry value the installer doesn't write, so the tool reports failure (error 0x87D1041C) and will retry. The fix is in the app's detection rule (lesson 3.1), not on the device. Tools like **CMTrace** or **OneTrace** make these logs readable interactively.

## Escalation and knowledge

Write what you learn into knowledge articles (symptom → cause → fix) for the service desk, and feed recurring issues into problem management: if 50 devices fail the same way, fix the package, policy or process, not 50 devices one at a time.

## Common mistakes

- **Remote sessions without consent or logging.**
- **Fixing symptoms device by device** when the cause is central.
- **Not checking assignments** before digging into device logs.
- **Waiting for sync** instead of triggering it and checking timestamps.
- **Asking for user passwords** during support.

## Try it

A new hire's laptop finished Autopilot but Outlook and the VPN app never installed. Where do you look?

Possible answer: check in the console that the user/device is in the groups the apps are assigned to (and that filters match); check the device's app install status and errors; on the device, read the Intune Management Extension logs (`AppWorkload.log`) for download, install exit code and detection results; check requirements (OS build, architecture) and dependencies; trigger a sync; if the ESP blocked on them, look at ESP timeout settings. If the problem affects other new hires, fix the assignment or package centrally.

## Summary

- Support remotely with identity-integrated, consented, role-based and logged tools; protect users from support scams.
- Use remote actions (sync, diagnostics, remediation, reset) and re-provisioning when faster than repair.
- Troubleshoot enrolment, policies, apps and compliance by checking assignments first, then device logs; turn findings into knowledge and central fixes.

## Key terms

- **Remote Help / remote control:** Tools to view and control a user's device remotely.
- **MDM diagnostic report:** A device-side report of applied MDM policies.
- **Intune Management Extension (IME):** The Windows agent that installs Win32 apps and scripts.
- **Exit code:** A number returned by an installer or script indicating success or failure.
- **Fresh start / reset:** Reinstalling the OS to resolve problems.
