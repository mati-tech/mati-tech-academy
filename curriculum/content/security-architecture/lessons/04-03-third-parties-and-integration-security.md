---
title: Third parties and integration security
module: 4
position: 3
minutes: 30
objectives:
  - Architect secure integrations with partners and SaaS
  - Reduce software supply chain risk
  - Limit third-party blast radius
skills: [security-architecture-design]
sources:
  - title: "NIST SP 800-161 Rev. 1: Cybersecurity supply chain risk management"
    url: https://csrc.nist.gov/pubs/sp/800/161/r1/final
  - title: "SLSA: Supply-chain Levels for Software Artifacts"
    url: https://slsa.dev/
  - title: "CISA: Defending against software supply chain attacks"
    url: https://www.cisa.gov/resources-tools/resources/defending-against-software-supply-chain-attacks
---

## Why this matters

Some of the most damaging attacks came through trusted third parties: SolarWinds' compromised update reached thousands of organisations; the Kaseya attack used an IT management tool to push ransomware to customers of managed service providers; the MOVEit vulnerability exposed data at hundreds of companies through one file-transfer product; the xz Utils backdoor almost reached major Linux distributions. Every integration, supplier and dependency extends your attack surface. Architecture decides how much a compromised third party can do.

## Kinds of third-party trust

- **Suppliers with access to your systems**: MSPs, support vendors, contractors.
- **SaaS holding your data**: CRM, HR, email, file sharing.
- **Integrations**: APIs to and from partners, webhooks, OAuth apps granted access to your tenant.
- **Software you run**: commercial products, open-source dependencies, container images, agents with high privileges (monitoring, backup, EDR, RMM tools).

## Design to limit blast radius

- **Least-privilege access** for suppliers: specific systems, time-limited, through bastions or ZTNA, with MFA and session recording; no standing domain admin for MSPs.
- **Scoped integrations**: per-partner credentials, narrow OAuth scopes, IP or mTLS restrictions, rate limits; review OAuth consent to third-party apps in your SaaS tenants (consent phishing grants attackers mailbox access).
- **Validate everything** a partner sends as untrusted input; sign webhooks and check signatures.
- **Data minimisation**: send partners only the data they need; tokenise or pseudonymise where possible.
- **Isolation of high-privilege tools**: RMM, backup, monitoring and deployment systems are effectively tier 0; protect and monitor them accordingly.
- **Exit plans**: you can revoke access and get your data back.

## Software supply chain

- **Inventory** with SBOMs (software bills of materials) to know which components you run and find affected systems quickly when a vulnerability appears.
- **Dependency hygiene**: pinned versions, private mirrors/proxies, scanning (SCA), review of new dependencies, watching for typosquatting.
- **Build integrity**: SLSA levels (hardened, isolated builds; provenance attestations), signed artefacts (Sigstore/cosign), verification at deploy time with admission control.
- **Vendor updates**: staged rollouts, monitoring of new behaviour after updates, egress restrictions for servers so a backdoored product can't freely call out.

## Assessing suppliers

Combine questionnaires and certifications (ISO 27001, SOC 2 reports) with architecture questions: how do they authenticate to us, what data do they hold, how is it encrypted, what happens if they're breached, how quickly will they notify us? Contract terms (security requirements, breach notification, audit rights, data return) belong with the GRC function (GRC course lesson 5.2), but architects provide the technical requirements.

## Common mistakes

- **Supplier VPN accounts with broad, permanent access.**
- **OAuth apps with mailbox-wide permissions** approved by individual users.
- **Unknown dependencies**, so a new vulnerability takes weeks to locate.
- **Monitoring and backup agents ignored** as privileged attack paths.
- **No way to quickly revoke** a compromised partner's access.

## Try it

An MSP manages a company's 200 servers through a remote monitoring and management (RMM) tool with SYSTEM rights everywhere. Propose controls to limit the risk.

Possible answer: treat the RMM platform as tier 0: MFA for MSP technicians (phishing-resistant), named individual accounts, access only from the MSP's managed devices or through a bastion; restrict which servers and actions are allowed per technician, require approval for script execution at scale, log all actions to your own SIEM with alerts for mass deployments; segment the RMM server and restrict its outbound connections; contract terms for security requirements and breach notification; test how fast you can disable the RMM and revoke access; keep backups out of the MSP's reach.

## Summary

- Third parties (suppliers, SaaS, integrations, software) extend the attack surface; major incidents came through trusted ones.
- Limit blast radius with least-privilege, time-limited supplier access, scoped integrations, untrusted-input handling, data minimisation, tier-0 treatment of privileged tools and exit plans.
- Manage software supply chain risk with SBOMs, dependency hygiene, build integrity and careful vendor updates, alongside supplier assessments.

## Key terms

- **Supply chain attack:** Compromising a target through a supplier or software it trusts.
- **SBOM:** Software bill of materials.
- **SLSA:** A framework of levels for build and artefact integrity.
- **RMM:** Remote monitoring and management tool.
- **Consent phishing:** Tricking users into granting a malicious app OAuth permissions.
- **Blast radius:** How much damage a compromise can cause.
