---
title: KVM and libvirt
module: 3
position: 1
minutes: 40
objectives:
  - Run VMs with KVM and QEMU
  - Manage them with libvirt and virsh
  - Describe a VM in XML
skills: [hypervisor-vm-management]
sources:
  - title: "libvirt: Domain XML format"
    url: https://libvirt.org/formatdomain.html
  - title: "virsh command reference (libvirt)"
    url: https://www.libvirt.org/manpages/virsh.html
  - title: "QEMU documentation"
    url: https://www.qemu.org/docs/master/
---

## Why this matters

KVM is the hypervisor built into the Linux kernel, and it powers a large share of the world's virtual machines: most public clouds' instances (directly or in derived form), OpenStack, Proxmox, oVirt, and countless Linux servers running VMs with virt-manager or Cockpit. Knowing KVM, QEMU and libvirt means you can run and troubleshoot virtual machines on any Linux host, and understand what higher-level platforms do underneath.

## The stack

- **KVM** (kernel module `kvm_intel` / `kvm_amd`): uses VT-x/AMD-V to run guest code directly on the CPU; exposes `/dev/kvm`.
- **QEMU**: the user-space process for each VM, emulating or providing devices (virtio disks and NICs, VGA, USB) and the machine model (`q35`).
- **libvirt**: a management API and daemon (`libvirtd` or modular `virtqemud`) that defines, starts, stops and monitors VMs, networks and storage pools; used by `virsh`, virt-manager, Cockpit, OpenStack Nova and others.
- VM definitions are **XML documents** describing CPU, memory, disks, NICs and more.

## Everyday commands

These need a Linux host with KVM (not available inside this course's environment, so shown rather than run):

```text
egrep -c '(vmx|svm)' /proc/cpuinfo                 # > 0 means hardware virtualization is available
sudo apt install qemu-kvm libvirt-daemon-system virtinst
virt-install --name web-01 --memory 4096 --vcpus 2 --disk size=20,bus=virtio \
  --network bridge=br0,model=virtio --os-variant ubuntu24.04 --cdrom ubuntu-24.04.iso
virsh list --all                                     # VMs and their states
virsh start web-01; virsh shutdown web-01           # graceful (needs ACPI or the guest agent)
virsh dumpxml web-01 > web-01.xml                    # the full definition
virsh edit web-01                                    # change the definition
virsh snapshot-create-as web-01 before-upgrade
virsh domblklist web-01; virsh domiflist web-01      # disks and NICs
virsh migrate --live web-01 qemu+ssh://host2/system  # live migration to another host
```

## Reading and checking domain XML

Because VM definitions are XML, they can be generated, reviewed and checked by scripts. The example builds a domain definition like `virt-install` would and audits it for common performance and reliability problems:

```python
import xml.etree.ElementTree as ET
xml = """<domain type='kvm'>
  <name>web-01</name><memory unit='GiB'>4</memory><vcpu>2</vcpu>
  <os><type arch='x86_64' machine='q35'>hvm</type><boot dev='hd'/></os>
  <cpu mode='host-passthrough'/>
  <devices>
    <disk type='file' device='disk'><driver name='qemu' type='qcow2' cache='none' discard='unmap'/>
      <source file='/var/lib/libvirt/images/web-01.qcow2'/><target dev='vda' bus='virtio'/></disk>
    <disk type='file' device='disk'><driver name='qemu' type='raw'/>
      <source file='/var/lib/libvirt/images/web-01-data.img'/><target dev='sda' bus='sata'/></disk>
    <interface type='bridge'><source bridge='br0'/><model type='e1000'/></interface>
    <channel type='unix'><target type='virtio' name='org.qemu.guest_agent.0'/></channel>
  </devices>
</domain>"""
dom = ET.fromstring(xml)
mem = int(dom.find("memory").text); print(f"VM {dom.findtext('name')}: {dom.findtext('vcpu')} vCPUs, {mem} {dom.find('memory').get('unit')}, CPU mode {dom.find('cpu').get('mode')}")
for d in dom.iter("disk"):
    t, drv = d.find("target"), d.find("driver")
    note = [] if t.get("bus") == "virtio" else [f"bus {t.get('bus')} -> use virtio for performance"]
    if drv.get("cache") not in ("none", "directsync"): note.append("cache mode not 'none'")
    if drv.get("discard") != "unmap": note.append("no discard=unmap (thin disk won't shrink after TRIM)")
    print(f"  disk {t.get('dev')}: {drv.get('type')} on {t.get('bus')}", "| " + "; ".join(note) if note else "| ok")
for nic in dom.iter("interface"):
    model = nic.find("model").get("type")
    print(f"  NIC on {nic.find('source').get('bridge')}: model {model}", "| ok" if model == "virtio" else "| use model virtio")
print("  guest agent channel:", "present" if dom.find(".//channel/target[@name='org.qemu.guest_agent.0']") is not None else "missing")
```

```text
VM web-01: 2 vCPUs, 4 GiB, CPU mode host-passthrough
  disk vda: qcow2 on virtio | ok
  disk sda: raw on sata | bus sata -> use virtio for performance; cache mode not 'none'; no discard=unmap (thin disk won't shrink after TRIM)
  NIC on br0: model e1000 | use model virtio
  guest agent channel: present
```

The audit flags the second disk on an emulated SATA bus (also missing cache and discard settings) and the emulated e1000 network card: both work but are slow compared with virtio (lesson 1.2). The guest agent channel is present, so libvirt can shut down the guest cleanly, freeze file systems for consistent snapshots and read its IP addresses. Such checks are easy to add to configuration management (Ansible, Terraform's libvirt provider) so every VM follows the same standards.

## Common mistakes

- **Running QEMU without KVM** (pure emulation, very slow), often because VT-x is disabled.
- **Emulated buses and NICs** where virtio would work.
- **No guest agent**, so shutdowns time out and snapshots aren't consistent.
- **Editing XML files directly** instead of `virsh edit` (changes lost or not validated).
- **Default NAT network** used for servers that must be reachable.

## Try it

`virsh shutdown db-01` does nothing; the VM keeps running. What could cause this and what do you do?

Possible answer: the guest isn't responding to the ACPI shutdown request (no ACPI daemon, a hung guest, or Windows set to ignore power button events) and no guest agent is configured. Check inside the guest (console via `virsh console` or VNC), install and enable qemu-guest-agent and use `virsh shutdown --mode agent`; as a last resort `virsh destroy db-01` forces it off (like pulling the plug: risky for databases, so shut down the database cleanly first if you can reach it).

## Summary

- KVM provides hardware-assisted virtualization in the Linux kernel; QEMU provides each VM's devices; libvirt manages VMs, networks and storage.
- `virt-install` and `virsh` create, control, snapshot and migrate VMs; definitions are XML.
- Audit definitions for virtio devices, sensible cache and discard settings and a guest agent.

## Key terms

- **KVM:** Kernel-based Virtual Machine, Linux's hypervisor.
- **QEMU:** The emulator and device model used with KVM.
- **libvirt:** A management API and toolkit for virtualization.
- **virsh:** libvirt's command-line tool.
- **Domain XML:** libvirt's definition of a virtual machine.
