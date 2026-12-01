---
title: Packages
module: 4
position: 3
minutes: 25
objectives:
  - Explain what packages, repositories and package managers are
  - Update, search, install and remove software with apt
  - Keep a system up to date and recognise other package formats (snap, dnf)
skills: [linux-processes-services]
sources:
  - title: "Ubuntu Server documentation: Package management"
    url: https://ubuntu.com/server/docs/package-management
  - title: "Debian manual: apt(8)"
    url: https://manpages.debian.org/apt
---

## Why this matters

On Linux you rarely download installers from websites. Software comes from **repositories** maintained by the distribution, installed and updated with a **package manager**, in one command, with security updates for everything on the system at once. It's faster, safer and easier to automate than installing by hand, and it's how every server is set up.

## Packages, repositories and dependencies

- A **package** is an archive with a program's files plus information about it: its version, a description and what else it needs. On Ubuntu and Debian, packages are `.deb` files.
- A **repository** is a server that hosts thousands of packages, signed by the distribution so your system can check they haven't been tampered with. The list of repositories your system uses is in `/etc/apt/sources.list` and the files in `/etc/apt/sources.list.d/`.
- Most programs need other software, called **dependencies**. The package manager finds and installs them automatically.

## apt: the everyday commands

```bash
sudo apt update
apt list --upgradable
sudo apt upgrade
sudo apt install htop tree
sudo apt remove tree
sudo apt autoremove
```

| Command | Does |
| --- | --- |
| `sudo apt update` | Downloads the latest list of available packages. **Run it first**; it doesn't upgrade anything |
| `apt list --upgradable` | Shows which installed packages have newer versions |
| `sudo apt upgrade` | Upgrades all installed packages to their newest versions |
| `sudo apt install name` | Installs a package and its dependencies (several names allowed) |
| `sudo apt remove name` | Removes a package (`purge` also removes its system-wide configuration files) |
| `sudo apt autoremove` | Removes dependencies nothing needs any more |

### Finding packages

```bash
apt search "image viewer"
apt show htop
apt list --installed | grep python3 | head -5
```

`apt search` searches names and descriptions; `apt show` describes a package (version, size, dependencies); `apt list --installed` lists what's installed.

Package names aren't always the command's name: the `dig` command comes in the package `dnsutils` (in recent Ubuntu versions also `bind9-dnsutils`). When you type a missing command, Ubuntu often suggests the package to install.

> [!NOTE]
> `apt` is the friendly command for people. Scripts often use `apt-get`, which does the same jobs with output that doesn't change between versions; `dpkg` is the low-level tool that installs individual `.deb` files.

## Keeping a system up to date

Updates fix security holes (the software lesson in Computer Fundamentals), so:

- On a personal machine, run `sudo apt update && sudo apt upgrade` regularly.
- Ubuntu servers usually have **unattended-upgrades** installed, which applies security updates automatically.
- After kernel updates, a **reboot** is needed for the new kernel to run. Ubuntu creates the file `/var/run/reboot-required` when one is needed.

```bash
sudo apt update && sudo apt upgrade -y
ls /var/run/reboot-required 2>/dev/null && echo "Reboot needed"
```

`&&` runs the second command only if the first succeeded (module 5); `-y` answers "yes" to the confirmation.

## Other package systems

| System | Used by | Commands |
| --- | --- | --- |
| **dnf** (`.rpm` packages) | Fedora, RHEL, Rocky, AlmaLinux | `sudo dnf install htop`, `sudo dnf upgrade` |
| **pacman** | Arch Linux | `sudo pacman -S htop` |
| **snap** | Ubuntu (alongside apt) | `sudo snap install name`; self-contained packages that update themselves |
| **Flatpak** | Desktop apps on many distributions | `flatpak install name` |

The ideas are the same everywhere: update the list, install by name, upgrade everything.

> [!WARNING]
> Add third-party repositories only from vendors you trust (for example a database vendor's official repository): packages from a repository are installed with root rights. Avoid downloading random `.deb` files from websites.

## Example: setting up a new server

```bash
sudo apt update
sudo apt upgrade -y
sudo apt install -y nginx git htop
systemctl status nginx
```

Four commands later, the server is up to date and running a web server (Ubuntu starts and enables services like nginx when they're installed).

## Try it

1. Run `sudo apt update`, then list upgradable packages. How many are there?
2. Find a package with `apt search` (for example `cowsay` or `tree`), read its description with `apt show`, install it, try it, and remove it again.
3. Check whether your system needs a reboot.

## Summary

- Packages come from signed repositories; the package manager handles dependencies.
- `sudo apt update` refreshes the list; `sudo apt upgrade` upgrades everything; `install`, `remove`, `autoremove` manage packages.
- `apt search`, `apt show` and `apt list --installed` find information.
- Keep systems updated; reboot after kernel updates.
- Other distributions use dnf or pacman; snap and Flatpak are distribution-independent formats.

## Key terms

- **Package:** An archive containing a program and information about it.
- **Repository:** A server that hosts signed packages for a distribution.
- **Dependency:** Software a package needs in order to work.
- **Package manager:** A tool that installs, upgrades and removes packages, such as apt.
- **apt update / apt upgrade:** Refresh the package list / upgrade installed packages.
