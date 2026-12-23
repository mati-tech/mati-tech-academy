---
title: ITIL 4 essentials
module: 1
position: 2
minutes: 30
objectives:
  - Explain services, value and the service value system
  - Name the key ITIL practices for support
  - Apply the guiding principles
skills: [itsm-processes]
sources:
  - title: "PeopleCert (owner of ITIL)"
    url: https://www.peoplecert.org/
  - title: "Wikipedia: ITIL"
    url: https://en.wikipedia.org/wiki/ITIL
  - title: "ISO/IEC 20000-1: Service management system requirements"
    url: https://www.iso.org/standard/70636.html
---

## Why this matters

IT service management (ITSM) is how organisations plan, deliver and support IT as **services** that create value, rather than as a collection of servers and apps. **ITIL** (originally the IT Infrastructure Library, now owned by PeopleCert) is the most widely used ITSM framework; job adverts for service desk and IT operations roles often ask for ITIL 4 Foundation. Knowing its vocabulary helps you work with any ITSM team and tool.

## Services and value

- A **service** enables value co-creation by facilitating outcomes customers want, without them managing specific costs and risks. Users don't want "a mail server"; they want to send and receive email reliably.
- **Value** is co-created by the provider and the consumer: a perfect service nobody can use creates no value.
- **Utility** (fit for purpose: does it do what's needed?) and **warranty** (fit for use: is it available, secure, fast enough, with enough capacity?) are both needed.

## The service value system

ITIL 4 describes how everything fits together:

- **Guiding principles** (below);
- **Governance**;
- the **service value chain**: six activities (plan, improve, engage, design and transition, obtain/build, deliver and support) combined into value streams such as "restore a service" or "onboard an employee";
- **practices**: 34 sets of organisational resources (general management, service management and technical management practices);
- **continual improvement**.

## Practices a service desk uses daily

| Practice | Purpose |
|---|---|
| Service desk | Capture demand and be the point of contact |
| Incident management | Minimise the impact of incidents by restoring service quickly |
| Service request management | Handle standard requests efficiently |
| Problem management | Reduce incidents by finding and addressing causes |
| Knowledge management | Maintain and share information effectively |
| Service level management | Set and monitor targets (SLAs) |
| Change enablement | Maximise successful changes by assessing risk and authorising them |
| Monitoring and event management | Detect and respond to events |
| IT asset management / service configuration management | Know what you have and how it's connected (CMDB) |
| Relationship management, continual improvement | Work with stakeholders, keep getting better |

## Guiding principles

1. **Focus on value**: everything should link to value for someone.
2. **Start where you are**: measure and reuse what exists before replacing it.
3. **Progress iteratively with feedback**: small steps, learn, adjust.
4. **Collaborate and promote visibility**: work across teams, make work visible.
5. **Think and work holistically**: services involve people, processes, technology and partners together.
6. **Keep it simple and practical**: remove steps that add no value.
7. **Optimise and automate**: improve first, then automate.

## ITIL in context

ITIL is guidance, not a rulebook: organisations adopt what helps. **ISO/IEC 20000-1** is the certifiable international standard for service management systems. ITIL works alongside agile and DevOps (for example, change enablement with automated low-risk changes rather than weekly approval boards), and alongside frameworks like COBIT (governance) and VeriSM.

## Common mistakes

- **Treating ITIL as bureaucracy** to follow literally rather than adapting it.
- **Processes for their own sake**, forgetting value.
- **Automating a bad process** instead of fixing it first.
- **Ignoring warranty**: features delivered without availability, security or capacity.
- **Working in silos** between the desk, operations and development.

## Try it

Your company's password reset process requires a phone call, a manager's email and a 2-day wait. Apply three guiding principles.

Possible answer: focus on value (users need to work again quickly; a 2-day wait destroys value); keep it simple and practical (remove the manager email for routine resets; verify identity with MFA instead); optimise and automate (after simplifying, add self-service password reset with MFA in the portal), and start where you are (use the existing identity system's built-in self-service feature rather than buying a new tool).

## Summary

- ITSM manages IT as services that co-create value; services need both utility and warranty.
- ITIL 4's service value system combines guiding principles, governance, the value chain, 34 practices and continual improvement.
- The service desk relies on incident, request, problem, knowledge, service level and change practices; adapt ITIL rather than follow it blindly.

## Key terms

- **ITSM:** IT service management.
- **ITIL 4:** A widely used framework of ITSM guidance.
- **Utility / warranty:** Fit for purpose / fit for use.
- **Service value chain:** The activities that create value from demand.
- **Practice:** A set of resources for performing work or achieving an objective.
- **ISO/IEC 20000-1:** The international standard for service management systems.
