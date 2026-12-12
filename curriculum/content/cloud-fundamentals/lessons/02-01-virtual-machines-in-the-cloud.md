---
title: Virtual machines in the cloud
module: 2
position: 1
minutes: 30
objectives:
  - Choose an image, instance type and storage for a VM
  - Launch a VM and connect securely with SSH
  - Use user data to configure a VM at first boot
  - Stop, start and terminate VMs and understand what you pay for
skills: [cloud-compute-storage]
sources:
  - title: "Amazon EC2 User Guide: Get started"
    url: https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/EC2_GetStarted.html
  - title: "Amazon EC2: Instance types"
    url: https://aws.amazon.com/ec2/instance-types/
  - title: "Amazon EC2: Run commands at launch (user data)"
    url: https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/user-data.html
---

## Why this matters

Virtual machines are the most flexible cloud building block: a whole computer, created in a minute, with any software you like. They're also where beginners make the costliest mistakes: SSH open to the world, an oversized instance running for months, or a disk deleted with the only copy of the data. In this lesson you launch one properly.

## The parts of a VM

| Choice | What it is | Typical options |
| --- | --- | --- |
| **Image** (AMI at AWS) | The disk template: OS and pre-installed software | Ubuntu, Debian, Amazon Linux, Windows Server |
| **Instance type** | CPU, memory, network capacity | Small general-purpose (t-family burstable), compute-optimised, memory-optimised, GPU |
| **Storage** | The VM's disks | Block volumes (EBS at AWS), size and type (SSD) |
| **Network** | Where it lives and what can reach it | VPC, subnet, public IP or not, security group |
| **Key pair** | SSH key for the first login | Your public key |

Instance families are named by purpose and generation (for example `t3.micro`, `m7i.large`, `c7g.xlarge`; the `g` marks ARM-based Graviton processors, often cheaper for the same work). Start small: you can change the type later.

## Launching and connecting

In the console: choose an Ubuntu image, a small free-tier-eligible type, your key pair, and a **security group** that allows SSH (port 22) **only from your own IP address** ("My IP"). Then:

```bash
chmod 400 mykey.pem                       # the private key must not be readable by others
ssh -i mykey.pem ubuntu@203.0.113.25      # default user depends on the image: ubuntu, ec2-user, admin...
```

Better options than opening port 22 at all: **AWS Systems Manager Session Manager**, or EC2 Instance Connect, which give shell access through the provider's API with IAM permissions and logging (lesson 4.3).

Once in, it's a normal Linux server: update it (`sudo apt update && sudo apt upgrade`) and harden it as in the Linux and Network Security courses.

## Configuring at boot: user data

**User data** is a script that runs at first boot, so new VMs set themselves up without manual steps:

```bash
#!/bin/bash
apt-get update
apt-get install -y nginx
echo "<h1>Hello from $(hostname)</h1>" > /var/www/html/index.html
systemctl enable --now nginx
```

Paste it into "Advanced details → User data" when launching. Allow HTTP (port 80) in the security group and open the VM's public address in a browser. Never put passwords or keys in user data: anyone with read access to the instance settings can see it.

This is the first step towards treating servers as **cattle, not pets**: replaceable copies created from a recipe, rather than unique machines repaired by hand.

## Life cycle and billing

| Action | Effect | You still pay for |
| --- | --- | --- |
| **Stop** | Shuts down; can start again later | Disks (and a reserved public IP) |
| **Start** | Boots again, possibly on other hardware, often with a new public IP | Compute again |
| **Terminate** | Deletes the instance; the root disk is usually deleted too | Nothing for it (except disks set to be kept) |
| **Reboot** | Restarts the OS | Unchanged |

Data on **instance store** (local, temporary disks on some types) is lost when you stop the instance. Keep important data on block volumes with snapshots, or better, in managed services.

Public IPv4 addresses now cost money at several providers, even on running instances; release ones you don't need.

## Common mistakes

- **SSH open to 0.0.0.0/0** (the whole internet).
- **Forgetting to terminate** test instances (and their disks and IPs).
- **Losing the only copy of the private key**, or committing it to Git.
- **Picking a large instance "to be safe"**: monitor, then resize.
- **Secrets in user data.**

## Try it

Launch a small Ubuntu VM with the user-data script above, with SSH allowed only from your IP and HTTP from anywhere. Open the page, then terminate the instance and check that its volume is gone.

Possible answer: the page shows "Hello from ip-…" (the instance's internal host name). After termination, the instance shows "terminated" for a while and its root volume disappears from the volume list (unless "delete on termination" was turned off).

## Summary

- A VM = image + instance type + storage + network + key pair.
- Restrict SSH to your IP, or use the provider's session manager instead of SSH.
- User data configures VMs automatically at first boot; keep secrets out of it.
- Stop keeps disks (and their cost); terminate deletes; clean up after experiments.

## Key terms

- **Instance:** A virtual machine in the cloud.
- **Machine image (AMI):** A template for a VM's disk.
- **Instance type:** The CPU, memory and network size of a VM.
- **User data:** A script run at first boot.
- **Terminate:** Permanently delete an instance.
