---
title: Virtualization in the cloud
module: 6
position: 2
minutes: 40
objectives:
  - Explain how clouds use virtualization
  - Compare instance types and pricing
  - Decide between on-premises and cloud
skills: [hypervisor-vm-management, virtual-infrastructure-operations]
sources:
  - title: "AWS Nitro System"
    url: https://aws.amazon.com/ec2/nitro/
  - title: "Amazon EC2 instance types"
    url: https://aws.amazon.com/ec2/instance-types/
  - title: "Microsoft Learn: Azure VM sizes"
    url: https://learn.microsoft.com/en-us/azure/virtual-machines/sizes/overview
---

## Why this matters

Public clouds are the largest virtualization platforms ever built: when you start an EC2 instance, an Azure VM or a Google Compute Engine VM, a hypervisor on a provider's host creates it in seconds from an image, with virtual disks on networked storage and virtual NICs in a software-defined network. Everything in this course applies, but someone else runs the hosts, and you pay per second for what you use. Knowing what's underneath helps you choose instance types, predict performance and decide what belongs in the cloud and what doesn't.

## How clouds virtualize

- **Custom hypervisors and offload**: AWS Nitro uses a lightweight KVM-based hypervisor and moves networking, storage and management onto dedicated Nitro cards, so nearly all host CPU and memory go to customers; Azure uses a customised Hyper-V; Google uses KVM.
- **Instance families** map to hardware ratios: general purpose, compute-optimised, memory-optimised, storage-optimised, GPU/accelerator; sizes double vCPUs and memory within a family. A cloud vCPU is usually one hardware thread (half a physical core).
- **Burstable instances** (AWS T, Azure B) accumulate CPU credits when idle and spend them in bursts.
- **Bare-metal instances** give the whole server, for your own hypervisor (for example VMware Cloud on AWS) or licensing needs.
- **Storage**: network block volumes (EBS, Azure Managed Disks) with chosen IOPS and throughput, or local NVMe instance storage that disappears when the instance stops.
- **Networking**: VPCs/VNets, security groups, load balancers, all software-defined on top of the virtual NICs.

## Comparing costs

The example compares three years of running a steady workload on-premises versus in the cloud on demand and with a commitment discount, for a fleet equivalent to the case-study cluster (prices are illustrative round numbers; real ones vary by provider, region and date):

```python
years = 3
vms_vcpu, vms_gb = 40, 180                                    # steady fleet after right-sizing (vCPUs, GB RAM)
on_prem = {"hardware": 3 * 14000 + 18000, "power and cooling": 1.6 * 1.8 * 24 * 365 * 0.25 * years,
           "support and licences": 4000 * years, "admin time (share of a person)": 0.2 * 70000 * years}
price_vcpu_h, price_gb_h = 0.024, 0.0032                     # illustrative on-demand price components per hour
cloud_hourly = vms_vcpu * price_vcpu_h + vms_gb * price_gb_h
storage_month = 6000 * 0.08                                  # 6 TB block storage per month
cloud = {"compute on demand": cloud_hourly * 24 * 365 * years, "storage": storage_month * 12 * years,
         "egress and backups": 150 * 12 * years, "admin time (share of a person)": 0.1 * 70000 * years}
committed = dict(cloud, **{"compute on demand": cloud["compute on demand"] * 0.6})   # ~40% discount for 3-year commitment
for name, costs in [("on-premises", on_prem), ("cloud on demand", cloud), ("cloud, 3-year commitment", committed)]:
    print(f"{name:26} {sum(costs.values()):9,.0f}   " + ", ".join(f"{k} {v:,.0f}" for k, v in costs.items()))
office_hours = (12 * 5 * 52) / (24 * 365)
print(f"if half the fleet (dev/test) only runs office hours ({office_hours:.0%} of the time), on-demand compute falls to "
      f"{cloud['compute on demand'] * (0.5 + 0.5 * office_hours):,.0f}")
```

```text
on-premises                  132,922   hardware 60,000, power and cooling 18,922, support and licences 12,000, admin time (share of a person) 42,000
cloud on demand               84,046   compute on demand 40,366, storage 17,280, egress and backups 5,400, admin time (share of a person) 21,000
cloud, 3-year commitment      67,900   compute on demand 24,220, storage 17,280, egress and backups 5,400, admin time (share of a person) 21,000
if half the fleet (dev/test) only runs office hours (36% of the time), on-demand compute falls to 27,372
```

With these assumptions the cloud is cheaper, even on demand, and a three-year commitment lowers it further. The reason is the fleet's small size: for a handful of right-sized VMs, the fixed costs of owning hosts (hardware bought with N+1 spare capacity, power, support and especially staff time) dominate. The balance shifts for large, steady fleets that keep owned hosts well utilised, for heavy data egress, or for licences that are cheaper on owned hardware; there, on-premises often wins. Variable usage favours the cloud: running dev/test only in office hours cuts on-demand compute by about a third here. Real decisions also weigh skills, risk, compliance and data location, and cost models must use current prices and your own measured numbers.

## Lift and shift, or modernise?

- **Rehost (lift and shift)**: move VMs as they are (AWS Application Migration Service, Azure Migrate); fast, but keeps old inefficiencies.
- **Replatform**: small changes, such as moving databases to managed services.
- **Refactor**: redesign for containers, serverless or managed services.
- **Retain or retire**: some systems stay on-premises (latency, licensing, special hardware) or are switched off.
- **VMware-compatible clouds** (Azure VMware Solution, Google Cloud VMware Engine, VMware Cloud on AWS) let organisations move vSphere workloads without conversion.

## Common mistakes

- **Running cloud VMs 24/7** that are only needed part-time.
- **Oversized instances** copied from on-premises specifications.
- **Forgetting egress, storage and backup costs.**
- **Assuming the provider backs up your VMs.** (Shared responsibility: you manage your data and guests.)
- **Using burstable instances for steady CPU-heavy workloads.**

## Try it

A team wants to move a nightly batch job that needs 64 vCPUs for 3 hours from an on-premises VM into the cloud. What instance strategy would you suggest?

Possible answer: don't run a 64-vCPU VM all day: start compute-optimised instances (or a managed batch service) on a schedule, run the job, and stop them, paying only for about 3 hours a night; consider spot or preemptible instances with checkpointing for a large discount if the job can be retried; keep input and output data in object storage in the same region to avoid egress costs; monitor runtime and cost per run.

## Summary

- Clouds are huge virtualization platforms with custom hypervisors, hardware offload, instance families and software-defined storage and networks.
- Small fleets often cost less in the cloud; large, steady, well-utilised fleets can be cheaper on-premises; variable workloads favour the cloud; commitments and scheduling change the numbers.
- Migration options range from rehosting to refactoring; shared responsibility means you still secure and back up your VMs.

## Key terms

- **Instance type:** A cloud VM size with fixed vCPUs, memory and capabilities.
- **Nitro:** AWS's hypervisor and offload card system.
- **Burstable instance:** A VM that earns and spends CPU credits.
- **Spot instance:** Spare capacity sold at a discount, reclaimable by the provider.
- **Rehost:** Moving VMs to the cloud without changing them.
