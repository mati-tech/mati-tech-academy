---
title: Installing, updating and removing software
module: 3
position: 3
minutes: 25
objectives:
  - Install software from trustworthy sources
  - Explain why updates matter and turn on automatic updates
  - Remove software you no longer need
skills: [software-maintenance]
sources:
  - title: "CISA: Update software"
    url: https://www.cisa.gov/secure-our-world/update-software
  - title: "Microsoft Support: Windows Update FAQ"
    url: https://support.microsoft.com/en-us/windows/windows-update-faq-8a903416-6f45-0718-f5c7-375e92dddeb2
  - title: "Apple Support: Update macOS on Mac"
    url: https://support.apple.com/en-us/108382
  - title: "Microsoft Learn: Use WinGet to install and manage applications"
    url: https://learn.microsoft.com/en-us/windows/package-manager/winget/
---

## Why this matters

Installing the wrong file can give an attacker control of your computer, and skipping updates leaves known security holes open. Developers install and update tools constantly, so learning to do it safely now will protect you and your future work.

## Where to get software

Install software only from sources you can trust:

1. **The official app store** for your system: Microsoft Store, the Mac App Store, or the software centre on Linux. Apps there are checked before they are listed.
2. **The developer's official website.** Type the address yourself or use a link from a source you trust, rather than clicking an advert.
3. **A package manager**, a tool that installs and updates software from a trusted list with one command. Windows has **WinGet**; most Linux systems have one built in, such as **apt** on Ubuntu.

```powershell
# Windows: search for an app, then install it
winget search vlc
winget install VideoLAN.VLC
```

```bash
# Ubuntu Linux: refresh the list of packages, then install one
sudo apt update
sudo apt install vlc
```

> [!WARNING]
> Download sites full of big green "Download" buttons are often adverts that lead to unwanted or harmful programs. If you didn't go looking for a download, don't run it. A pop-up in your browser saying "Your computer is infected, install this now" is a scam.

### While installing

- Read each screen. Some installers try to add extra toolbars or apps; untick anything you didn't ask for.
- If your system asks for permission ("Do you want to allow this app to make changes?"), make sure the publisher name is the one you expect.

## Updates

Updates fix bugs and, most importantly, close **security holes** that attackers already know about. That's why security agencies recommend:

- **Turn on automatic updates** for your operating system and apps.
- **Install updates promptly**, especially security updates, instead of pressing "Remind me later" again and again.
- **Update everything**, especially the web browser, because it's the program that touches the internet most.

| System | Where to find updates |
| --- | --- |
| Windows 11 | Start → Settings → Windows Update |
| macOS | System Settings → General → Software Update |
| Ubuntu Linux | The Software Updater app, or `sudo apt update` then `sudo apt upgrade` |
| Apps on Windows | Microsoft Store → Library, or `winget upgrade --all` |

## Removing software

Unused software takes space and can still have security holes, so remove what you don't use:

- **Windows 11:** Settings → Apps → Installed apps → the **⋯** button next to the app → **Uninstall**.
- **macOS:** drag the app from the Applications folder to the Bin, or run the app's own uninstaller if it came with one.
- **Ubuntu Linux:** `sudo apt remove <package-name>`, or remove it in the software centre.

## Example: installing a code editor safely

You want **Visual Studio Code**:

1. Search for it, and check that the result goes to the official site (`code.visualstudio.com`), not an advert.
2. Or, on Windows, run `winget install Microsoft.VisualStudioCode`.
3. During installation, check that the publisher shown is Microsoft.
4. Open it and check that updates are switched on.

## Try it

Open the update settings on your computer (see the table above). Write down when it was last updated and whether updates are waiting. If they are, install them.

## Summary

- Install from official stores, official websites or a package manager.
- Ignore adverts and pop-ups that push downloads.
- Turn on automatic updates and install updates promptly.
- Remove software you no longer use.

## Key terms

- **Package manager:** A tool that installs and updates software from a trusted list.
- **Security update:** An update that closes a known weakness attackers could use.
- **Installer:** A program that copies an app onto your computer and sets it up.
- **Uninstall:** Remove an app and its files from the computer.
